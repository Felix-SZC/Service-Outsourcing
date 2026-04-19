"""
滑窗推理评估脚本：按窗口切图推理，再映射回原图并做全图 NMS。
用法:
  python test_sliding.py
  python test_sliding.py --weights path/to/best.pt --data VisDrone.yaml --split test
  python test_sliding.py --tile 1024 --overlap 0.25 --tile-conf 0.001 --merge-iou 0.6
"""
import sys
from pathlib import Path
import os
import argparse
from typing import Iterator, Tuple, List
import json

import cv2
import numpy as np
import torch
from torchvision.ops import nms
import yaml

# 与 train.py/test.py 一致：优先使用本地 ultralytics 源码
code_root = Path(__file__).resolve().parent
local_repo_path = str(code_root / "ultralytics")
if os.environ.get("PYTHONPATH"):
    if local_repo_path not in os.environ["PYTHONPATH"]:
        os.environ["PYTHONPATH"] = f"{local_repo_path}:{os.environ['PYTHONPATH']}"
else:
    os.environ["PYTHONPATH"] = local_repo_path
sys.path.insert(0, local_repo_path)

from ultralytics import YOLO
from ultralytics.utils.metrics import DetMetrics, ConfusionMatrix
from ultralytics.utils.plotting import plot_images
from ultralytics.utils import ops


def submission_category(cls_id: float, nc: int) -> int:
    """YOLO 类别 -> 提交 txt 第 6 列（按当前数据集类别空间，1-based）。"""
    c = int(round(float(cls_id)))
    if c < 0 or c >= nc:
        raise ValueError(f"类别 id 越界: {c}，nc={nc}")
    return c + 1


def parse_args():
    p = argparse.ArgumentParser(description="在测试集上做滑窗推理并评估 YOLO 模型")
    # 与 test.py 保持一致的参数
    p.add_argument(
        "--weights",
        type=str,
        default="runs/detect/yolo26s-p2-mseaf_1280sz_reg_merge7_PRO12/weights/best.pt",
        help="权重路径，如 best.pt 或 last.pt",
    )
    p.add_argument(
        "--data",
        type=str,
        default="VisDrone_merge7.yaml",
        help="数据集配置（与训练一致）",
    )
    p.add_argument(
        "--split",
        type=str,
        default="test",
        choices=("val", "test"),
        help="用哪个集合评估：val 或 test",
    )
    p.add_argument(
        "--batch",
        type=int,
        default=16,
        help="保留该参数以与 test.py 对齐（滑窗评估按单图处理）",
    )
    p.add_argument(
        "--imgsz",
        type=int,
        default=1280,
        help="每个滑窗块送入模型时的输入尺寸",
    )
    p.add_argument(
        "--device",
        type=str,
        default="0",
        help="GPU 编号，如 0 或 0,1；CPU 用 cpu",
    )
    p.add_argument(
        "--iou",
        type=float,
        default=0.5,
        help="保留该参数以与 test.py 对齐（滑窗合并使用 --merge-iou）",
    )
    p.add_argument(
        "--conf",
        type=float,
        default=0.6,
        help="最终输出置信度阈值（合并后再过滤）",
    )

    # 新增滑窗相关参数
    p.add_argument("--tile", type=int, default=1024, help="滑窗大小")
    p.add_argument("--overlap", type=float, default=0.5, help="滑窗重叠率，范围 [0, 0.9)")
    p.add_argument("--tile-conf", type=float, default=0.001, help="每个窗口推理时的 conf（建议低一些）")
    p.add_argument("--tile-iou", type=float, default=0.5, help="每个窗口内部 NMS 的 IoU")
    p.add_argument("--merge-iou", type=float, default=0.5, help="所有窗口结果合并时的按类 NMS IoU")
    p.add_argument("--max-det", type=int, default=1000, help="每图最终最大检测数")
    p.add_argument("--project", type=str, default="runs/detect", help="结果输出根目录")
    p.add_argument("--name", type=str, default=None, help="结果输出子目录名，默认按 split 自动命名")
    p.add_argument("--exist-ok", action="store_true", help="结果目录已存在时允许复用")
    p.add_argument("--plots", action="store_true", default=True, help="保存 PR/F1/P/R 曲线图（默认开启）")
    p.add_argument("--no-plots", dest="plots", action="store_false", help="关闭曲线图保存")
    p.add_argument("--save-txt", action="store_true", help="保存 VisDrone 格式的提交结果，不进行评估")
    return p.parse_args()


def _increment_path(path: Path, exist_ok: bool = False) -> Path:
    if exist_ok or not path.exists():
        return path
    for i in range(2, 9999):
        p = Path(f"{path}{i}")
        if not p.exists():
            return p
    return path


def _to_builtin(obj):
    """递归将 numpy/torch 标量转换为 Python 原生类型，便于 json 序列化。"""
    if isinstance(obj, dict):
        return {k: _to_builtin(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_to_builtin(v) for v in obj]
    if isinstance(obj, tuple):
        return tuple(_to_builtin(v) for v in obj)
    if hasattr(obj, "item"):  # np scalar / torch scalar
        try:
            return obj.item()
        except Exception:
            pass
    return obj


def iter_windows(h: int, w: int, tile: int, overlap: float) -> Iterator[Tuple[int, int, int, int]]:
    step = max(1, int(tile * (1.0 - overlap)))
    xs = list(range(0, max(1, w - tile + 1), step))
    ys = list(range(0, max(1, h - tile + 1), step))
    if not xs or xs[-1] != max(0, w - tile):
        xs.append(max(0, w - tile))
    if not ys or ys[-1] != max(0, h - tile):
        ys.append(max(0, h - tile))
    for y1 in ys:
        for x1 in xs:
            x2 = min(x1 + tile, w)
            y2 = min(y1 + tile, h)
            yield x1, y1, x2, y2


def nms_per_class(boxes: np.ndarray, scores: np.ndarray, cls_ids: np.ndarray, iou_thr: float, max_det: int):
    if len(boxes) == 0:
        return boxes, scores, cls_ids

    keep_all: List[int] = []
    unique_cls = np.unique(cls_ids.astype(np.int32))
    for c in unique_cls:
        idx = np.where(cls_ids == c)[0]
        b = torch.tensor(boxes[idx], dtype=torch.float32)
        s = torch.tensor(scores[idx], dtype=torch.float32)
        keep = nms(b, s, iou_thr).cpu().numpy()
        keep_all.extend(idx[keep].tolist())

    if not keep_all:
        return np.zeros((0, 4), dtype=np.float32), np.zeros((0,), dtype=np.float32), np.zeros((0,), dtype=np.float32)

    keep_all = np.array(keep_all, dtype=np.int64)
    boxes, scores, cls_ids = boxes[keep_all], scores[keep_all], cls_ids[keep_all]

    # 限制最终检测数
    order = np.argsort(-scores)
    order = order[:max_det]
    return boxes[order], scores[order], cls_ids[order]


def infer_one_image_tiled(model: YOLO, image_bgr: np.ndarray, args):
    h, w = image_bgr.shape[:2]
    all_boxes, all_scores, all_cls = [], [], []

    for x1, y1, x2, y2 in iter_windows(h, w, args.tile, args.overlap):
        patch = image_bgr[y1:y2, x1:x2]
        result = model.predict(
            source=patch,
            imgsz=args.imgsz,
            conf=args.tile_conf,
            iou=args.tile_iou,
            device=args.device,
            verbose=False,
        )[0]

        if result.boxes is None or len(result.boxes) == 0:
            continue

        b = result.boxes.xyxy.cpu().numpy().astype(np.float32)
        s = result.boxes.conf.cpu().numpy().astype(np.float32)
        c = result.boxes.cls.cpu().numpy().astype(np.float32)

        # 坐标映射回原图
        b[:, [0, 2]] += x1
        b[:, [1, 3]] += y1

        all_boxes.append(b)
        all_scores.append(s)
        all_cls.append(c)

    if not all_boxes:
        return np.zeros((0, 4), dtype=np.float32), np.zeros((0,), dtype=np.float32), np.zeros((0,), dtype=np.float32)

    boxes = np.concatenate(all_boxes, axis=0)
    scores = np.concatenate(all_scores, axis=0)
    cls_ids = np.concatenate(all_cls, axis=0)

    boxes, scores, cls_ids = nms_per_class(boxes, scores, cls_ids, args.merge_iou, args.max_det)
    conf_mask = scores >= args.conf
    return boxes[conf_mask], scores[conf_mask], cls_ids[conf_mask]


def _xyxy_to_xywh_np(xyxy: np.ndarray) -> np.ndarray:
    if xyxy.size == 0:
        return np.zeros((0, 4), dtype=np.float32)
    xywh = np.zeros_like(xyxy, dtype=np.float32)
    xywh[:, 0] = (xyxy[:, 0] + xyxy[:, 2]) / 2
    xywh[:, 1] = (xyxy[:, 1] + xyxy[:, 3]) / 2
    xywh[:, 2] = xyxy[:, 2] - xyxy[:, 0]
    xywh[:, 3] = xyxy[:, 3] - xyxy[:, 1]
    return xywh


def _load_data_yaml(path: str):
    p = Path(path)
    if not p.is_absolute():
        p = code_root / p
    if not p.exists():
        raise FileNotFoundError(f"数据集配置不存在: {p}")
    with open(p, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    yaml_dir = p.parent
    return data, yaml_dir


def _resolve_split_dir(data: dict, yaml_dir: Path, split: str) -> Path:
    key = split
    split_path = data.get(key)
    if split_path is None:
        raise ValueError(f"data yaml 中不存在 split='{split}' 的路径")
    split_path = Path(split_path)

    # 先解析 data.yaml 里的 dataset root
    dataset_root = Path(data.get("path", ""))
    if not dataset_root.is_absolute():
        dataset_root = (yaml_dir / dataset_root).resolve()

    # 再拼接 split 路径（通常是 images/train|val|test）
    if not split_path.is_absolute():
        split_path = (dataset_root / split_path).resolve()
    return split_path


def main():
    args = parse_args()
    if not (0 <= args.overlap < 0.9):
        print("错误: --overlap 需在 [0, 0.9) 范围内")
        sys.exit(1)

    weights_path = Path(args.weights)
    if not weights_path.is_absolute():
        weights_path = code_root / weights_path
    if not weights_path.exists():
        print(f"错误: 权重文件不存在: {weights_path}")
        sys.exit(1)

    print(f"加载模型: {weights_path}")
    model = YOLO(str(weights_path))

    # 结果目录（风格对齐 runs/detect/val*）
    run_name = args.name or f"{args.split}_sliding"
    if args.save_txt and not args.name:
        run_name = "challenge_submission"
    save_dir = _increment_path(Path(args.project) / run_name, exist_ok=args.exist_ok)
    save_dir.mkdir(parents=True, exist_ok=True)
    with open(save_dir / "args.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(vars(args), f, allow_unicode=True, sort_keys=False)

    # 读取数据集路径
    data_yaml, yaml_dir = _load_data_yaml(args.data)
    img_dir = _resolve_split_dir(data_yaml, yaml_dir, args.split)
    dataset_root = Path(data_yaml.get("path", ""))
    if not dataset_root.is_absolute():
        dataset_root = (yaml_dir / dataset_root).resolve()
    if not img_dir.exists():
        print(f"错误: {args.split} 图片目录不存在: {img_dir}")
        sys.exit(1)

    exts = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
    image_files = sorted([p for p in img_dir.rglob("*") if p.suffix.lower() in exts])
    if not image_files:
        print(f"错误: 在 {img_dir} 未找到图片")
        sys.exit(1)

    print(
        f"滑窗推理: split={args.split}, images={len(image_files)}, "
        f"tile={args.tile}, overlap={args.overlap}, imgsz={args.imgsz}, merge_iou={args.merge_iou}"
    )
    print(f"结果目录: {save_dir}")

    # 如果是生成提交文件模式
    if args.save_txt:
        results_dir = save_dir / "results"
        results_dir.mkdir(exist_ok=True)
        nc_submit = int(data_yaml.get("nc") or len(data_yaml.get("names", {})) or 10)
        print(
            f"将为提交保存 txt 结果到: {results_dir}（按当前类别空间输出，第 6 列：YOLO 类号 0~{nc_submit - 1} -> 1~{nc_submit}）"
        )
        for i, img_path in enumerate(image_files, 1):
            im = cv2.imread(str(img_path))
            if im is None:
                continue
            boxes, scores, cls_ids = infer_one_image_tiled(model, im, args)

            save_path = results_dir / f"{img_path.stem}.txt"
            with open(save_path, "w", encoding="utf-8") as f:
                if len(boxes) > 0:
                    # VisDrone 格式: <bbox_left>,<bbox_top>,<bbox_width>,<bbox_height>,<score>,<object_category>,<truncation>,<occlusion>
                    box_widths = boxes[:, 2] - boxes[:, 0]
                    box_heights = boxes[:, 3] - boxes[:, 1]
                    for j in range(len(boxes)):
                        line = (
                            f"{int(round(boxes[j, 0]))},"
                            f"{int(round(boxes[j, 1]))},"
                            f"{int(round(box_widths[j]))},"
                            f"{int(round(box_heights[j]))},"
                            f"{scores[j]:.5f},"
                            f"{submission_category(cls_ids[j], nc_submit)},"
                            "0,"  # truncation
                            "0"  # occlusion
                        )
                        f.write(line + "\n")
            if i % 100 == 0 or i == len(image_files):
                print(f"  已保存 {i}/{len(image_files)}")
        print(f"\n所有提交文件已生成完毕，保存在: {results_dir}")
        return

    # --- 以下为原始的评估模式 ---
    # 使用 DetMetrics 聚合指标（类别名来自 data.yaml）
    names = data_yaml.get("names", None)
    if isinstance(names, list):
        names = {i: n for i, n in enumerate(names)}
    metrics = DetMetrics(names=names)
    confusion_matrix = ConfusionMatrix(names=names, task="detect")

    # 按图推理并更新统计
    total_gt = 0
    labeled_images = 0
    vis_saved = 0
    for i, img_path in enumerate(image_files, 1):
        im = cv2.imread(str(img_path))
        if im is None:
            continue
        boxes, scores, cls_ids = infer_one_image_tiled(model, im, args)

        # 组织成 validator 期望的简化格式
        predn = torch.zeros((len(boxes), 6), dtype=torch.float32)
        if len(boxes):
            predn[:, :4] = torch.tensor(boxes, dtype=torch.float32)
            predn[:, 4] = torch.tensor(scores, dtype=torch.float32)
            predn[:, 5] = torch.tensor(cls_ids, dtype=torch.float32)

        # 读取对应标签（YOLO txt）
        rel = img_path.relative_to(img_dir)
        label_path = dataset_root / "labels" / args.split / rel.with_suffix(".txt")
        if not label_path.exists():
            # 无标签视为空 GT
            gt_cls = torch.zeros((0,), dtype=torch.int64)
            gt_bboxes = torch.zeros((0, 4), dtype=torch.float32)
        else:
            rows = []
            with open(label_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    vals = [float(x) for x in line.split()]
                    if len(vals) >= 5:
                        rows.append(vals[:5])
            if rows:
                arr = np.array(rows, dtype=np.float32)
                gt_cls = torch.tensor(arr[:, 0], dtype=torch.int64)
                # xywh(norm) -> xyxy(pixel)
                xywh = arr[:, 1:5].copy()
                h, w = im.shape[:2]
                xywh[:, [0, 2]] *= w
                xywh[:, [1, 3]] *= h
                xyxy = np.zeros_like(xywh)
                xyxy[:, 0] = xywh[:, 0] - xywh[:, 2] / 2
                xyxy[:, 1] = xywh[:, 1] - xywh[:, 3] / 2
                xyxy[:, 2] = xywh[:, 0] + xywh[:, 2] / 2
                xyxy[:, 3] = xywh[:, 1] + xywh[:, 3] / 2
                gt_bboxes = torch.tensor(xyxy, dtype=torch.float32)
                total_gt += len(gt_cls)
                labeled_images += 1
            else:
                gt_cls = torch.zeros((0,), dtype=torch.int64)
                gt_bboxes = torch.zeros((0, 4), dtype=torch.float32)

        # 与 Ultralytics 指标计算对齐：predn + gt
        # stats 结构: (tp, conf, pred_cls, target_cls)
        if len(predn):
            iouv = torch.linspace(0.5, 0.95, 10)
            tp = torch.zeros((len(predn), iouv.numel()), dtype=torch.bool)
            if len(gt_bboxes):
                from ultralytics.utils.metrics import box_iou

                iou_mat = box_iou(gt_bboxes, predn[:, :4])
                correct_class = gt_cls[:, None] == predn[:, 5].long()[None]
                for j, iou_thr in enumerate(iouv):
                    x = torch.where((iou_mat >= iou_thr) & correct_class)
                    if x[0].numel():
                        matches = torch.cat((torch.stack(x, 1), iou_mat[x[0], x[1]][:, None]), 1).cpu().numpy()
                        if x[0].numel() > 1:
                            matches = matches[matches[:, 2].argsort()[::-1]]
                            matches = matches[np.unique(matches[:, 1], return_index=True)[1]]
                            matches = matches[np.unique(matches[:, 0], return_index=True)[1]]
                        tp[matches[:, 1].astype(int), j] = True
            stat = {
                "tp": tp.cpu().numpy(),
                "conf": predn[:, 4].cpu().numpy(),
                "pred_cls": predn[:, 5].cpu().numpy(),
                "target_cls": gt_cls.cpu().numpy(),
                "target_img": np.unique(gt_cls.cpu().numpy()) if len(gt_cls) else np.array([], dtype=np.float32),
            }
        else:
            stat = {
                "tp": np.zeros((0, 10), dtype=bool),
                "conf": np.zeros((0,), dtype=np.float32),
                "pred_cls": np.zeros((0,), dtype=np.float32),
                "target_cls": gt_cls.cpu().numpy(),
                "target_img": np.unique(gt_cls.cpu().numpy()) if len(gt_cls) else np.array([], dtype=np.float32),
            }
        metrics.update_stats(stat)

        # 更新混淆矩阵（用于输出 confusion_matrix*.png）
        pred_dict = {
            "bboxes": predn[:, :4],
            "conf": predn[:, 4],
            "cls": predn[:, 5],
        }
        gt_dict = {
            "bboxes": gt_bboxes,
            "cls": gt_cls.float(),
        }
        confusion_matrix.process_batch(pred_dict, gt_dict, conf=args.conf, iou_thres=args.merge_iou)

        # 保存前3张可视化（文件名风格对齐 val_batch*.jpg）
        if vis_saved < 3:
            # 图像转为 CHW float tensor (0~1)
            img_rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
            img_chw = torch.from_numpy(img_rgb).permute(2, 0, 1).float() / 255.0
            img_batch = img_chw.unsqueeze(0)

            # GT可视化
            gt_xywh = _xyxy_to_xywh_np(gt_bboxes.cpu().numpy())
            gt_labels = {
                "img": img_batch,
                "batch_idx": torch.zeros((len(gt_xywh),), dtype=torch.int64),
                "cls": gt_cls.clone(),
                "bboxes": torch.tensor(gt_xywh, dtype=torch.float32),
            }
            plot_images(
                gt_labels,
                images=img_batch,
                paths=[str(img_path.name)],
                fname=save_dir / f"val_batch{vis_saved}_labels.jpg",
                names=names,
                max_subplots=1,
            )

            # 预测可视化
            pred_xywh = _xyxy_to_xywh_np(predn[:, :4].cpu().numpy())
            pred_labels = {
                "img": img_batch,
                "batch_idx": torch.zeros((len(pred_xywh),), dtype=torch.int64),
                "cls": predn[:, 5].long().clone(),
                "bboxes": torch.tensor(pred_xywh, dtype=torch.float32),
                "conf": predn[:, 4].clone(),
            }
            plot_images(
                pred_labels,
                images=img_batch,
                paths=[str(img_path.name)],
                fname=save_dir / f"val_batch{vis_saved}_pred.jpg",
                names=names,
                max_subplots=1,
                conf_thres=args.conf,
            )
            vis_saved += 1

        if i % 100 == 0 or i == len(image_files):
            print(f"  已处理 {i}/{len(image_files)}")

    # 汇总
    if total_gt == 0:
        print("\n未发现可用标注，无法计算 mAP。")
        print(f"当前 split={args.split}，若是 VisDrone test-dev，通常没有公开标签。")
        print("请改用 --split val 评估真实指标，或在 test 上仅导出预测结果用于提交。")
        with open(save_dir / "metrics_summary.txt", "w", encoding="utf-8") as f:
            f.write("未发现可用标注，无法计算 mAP。\n")
            f.write(f"split={args.split}\n")
            f.write(f"images={len(image_files)}\n")
        return

    has_pred = sum(len(x) for x in metrics.stats["conf"]) > 0
    if has_pred:
        metrics.process(save_dir=save_dir, plot=args.plots)
        box = metrics.box
        print("\n========== 滑窗评估结果 ==========")
        print(f"  mAP50:      {getattr(box, 'map50', 'N/A')}")
        print(f"  mAP50-95:   {getattr(box, 'map', 'N/A')}")
        print(f"  Precision:  {getattr(box, 'mp', 'N/A')}")
        print(f"  Recall:     {getattr(box, 'mr', 'N/A')}")
        print(f"  有标注图片: {labeled_images}/{len(image_files)}")
        print(f"  GT目标总数: {total_gt}")
        summary_text = [
            "========== 滑窗评估结果 ==========",
            f"mAP50:      {getattr(box, 'map50', 'N/A')}",
            f"mAP50-95:   {getattr(box, 'map', 'N/A')}",
            f"Precision:  {getattr(box, 'mp', 'N/A')}",
            f"Recall:     {getattr(box, 'mr', 'N/A')}",
            f"有标注图片: {labeled_images}/{len(image_files)}",
            f"GT目标总数: {total_gt}",
            "",
        ]
        with open(save_dir / "metrics_summary.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(summary_text))

        metrics_json = {
            "map50": float(getattr(box, "map50", 0.0)),
            "map50_95": float(getattr(box, "map", 0.0)),
            "precision": float(getattr(box, "mp", 0.0)),
            "recall": float(getattr(box, "mr", 0.0)),
            "labeled_images": int(labeled_images),
            "num_images": int(len(image_files)),
            "gt_total": int(total_gt),
        }
        if hasattr(metrics, "summary"):
            try:
                metrics_json["per_class"] = _to_builtin(metrics.summary())
            except Exception:
                pass
        with open(save_dir / "metrics.json", "w", encoding="utf-8") as f:
            json.dump(_to_builtin(metrics_json), f, ensure_ascii=False, indent=2)

        # 保存混淆矩阵（归一化与非归一化）
        confusion_matrix.plot(normalize=True, save_dir=save_dir)
        confusion_matrix.plot(normalize=False, save_dir=save_dir)
        print(f"详细结果已保存到: {save_dir}")
    else:
        print("未得到有效预测，无法计算 mAP。")


if __name__ == "__main__":
    main()
