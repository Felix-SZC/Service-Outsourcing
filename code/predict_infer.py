"""
使用训练得到的 best.pt 对图片 / 文件夹 / 视频做推理，保存带框结果。

默认从 config.py 的 PREDICT_CONFIG 读取 source、weights 等；命令行传入则覆盖配置。

用法示例:
  python predict_infer.py
  python predict_infer.py --source path/to/img.jpg
  python predict_infer.py --weights runs/detect/.../best.pt --source path/to/video.mp4

与 train.py / test_sliding.py 一致：优先使用本目录下 ultralytics 源码。
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# 与 train.py / test_sliding.py 一致：优先使用本地 ultralytics 源码
_CODE_ROOT = Path(__file__).resolve().parent
_LOCAL_ULTRA = str(_CODE_ROOT / "ultralytics")
if os.environ.get("PYTHONPATH"):
    if _LOCAL_ULTRA not in os.environ["PYTHONPATH"]:
        os.environ["PYTHONPATH"] = f"{_LOCAL_ULTRA}{os.pathsep}{os.environ['PYTHONPATH']}"
else:
    os.environ["PYTHONPATH"] = _LOCAL_ULTRA
sys.path.insert(0, _LOCAL_ULTRA)

from ultralytics import YOLO

from config import PREDICT_CONFIG


def _resolve_path(p: str) -> Path:
    """相对路径按 code 根目录解析。"""
    path = Path(p)
    if path.is_absolute():
        return path
    return (_CODE_ROOT / path).resolve()


def parse_args():
    c = PREDICT_CONFIG
    p = argparse.ArgumentParser(description="YOLO 推理：图片 / 文件夹 / 视频（默认读 config.PREDICT_CONFIG）")
    p.add_argument(
        "--weights",
        type=str,
        default=str(c.get("weights") or "D:\学习\比赛\大二\大二下\服务外包\代码和赛事文件\code\runs\detect\yolo26!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\yolo26n_p2_mseaf_640sz_noNwD!!!0.447_0.469\weights\best.pt"),
        help="权重路径；默认 config.PREDICT_CONFIG['weights']",
    )
    p.add_argument(
        "--source",
        type=str,
        default=str(c.get("source") or ""),
        help="输入：图片、目录、视频或摄像头 0；默认 config.PREDICT_CONFIG['source']",
    )
    p.add_argument("--imgsz", type=int, default=int(c.get("imgsz", 640)), help="推理尺寸")
    p.add_argument("--conf", type=float, default=float(c.get("conf", 0.25)), help="置信度阈值")
    p.add_argument("--iou", type=float, default=float(c.get("iou", 0.7)), help="NMS IoU 阈值")
    p.add_argument("--device", type=str, default=str(c.get("device", "0")), help="GPU 如 0 或 cpu")
    p.add_argument(
        "--project",
        type=str,
        default=str(c.get("project", "runs/predict_infer")),
        help="结果根目录；相对路径相对 code 目录",
    )
    p.add_argument("--name", type=str, default=str(c.get("name", "exp")), help="本次运行子目录名")
    p.add_argument(
        "--exist-ok",
        action=argparse.BooleanOptionalAction,
        default=bool(c.get("exist_ok", False)),
        help="允许覆盖已存在的 name 目录",
    )
    p.add_argument(
        "--no-save",
        action=argparse.BooleanOptionalAction,
        default=bool(c.get("no_save", False)),
        help="不保存可视化",
    )
    p.add_argument(
        "--show",
        action=argparse.BooleanOptionalAction,
        default=bool(c.get("show", False)),
        help="弹窗显示（需图形界面）",
    )
    p.add_argument(
        "--stream",
        action=argparse.BooleanOptionalAction,
        default=bool(c.get("stream", False)),
        help="视频流式处理",
    )
    return p.parse_args()


def main():
    args = parse_args()
    src_raw = str(args.source).strip()
    if not src_raw:
        print("错误: 未指定推理输入。请在 config.py 的 PREDICT_CONFIG['source'] 填写路径，或命令行使用 --source")
        sys.exit(1)

    if not str(args.weights).strip():
        print("错误: 未指定权重。请在 config.py 的 PREDICT_CONFIG['weights'] 填写路径，或使用 --weights")
        sys.exit(1)

    weights = _resolve_path(str(args.weights).strip())
    if not weights.is_file():
        print(f"错误: 找不到权重文件: {weights}")
        sys.exit(1)

    project = _resolve_path(args.project)

    # source 为纯数字时作为摄像头索引
    source: str | int = int(src_raw) if src_raw.isdigit() and len(src_raw) <= 2 else src_raw

    model = YOLO(str(weights))

    results = model.predict(
        source=source,
        imgsz=args.imgsz,
        conf=args.conf,
        iou=args.iou,
        device=args.device,
        save=not args.no_save,
        project=str(project),
        name=args.name,
        exist_ok=args.exist_ok,
        show=args.show,
        stream=args.stream,
        verbose=True,
    )

    # 简要汇总（stream=True 时为生成器，不统计长度）
    if results is None:
        print("\n完成。")
    elif hasattr(results, "__len__"):
        print(f"\n完成。共 {len(results)} 个结果文件/帧批次。")
    else:
        print("\n完成（流式模式：结果已逐帧写入保存目录）。")
    if not args.no_save:
        out_dir = project / args.name
        print(f"保存目录: {out_dir}")


if __name__ == "__main__":
    main()
