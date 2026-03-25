"""
在测试集上评估训练好的模型，输出 mAP、precision、recall 等指标。
用法:
  python test.py
  python test.py --weights runs/detect/train_2x5090_se_12803/weights/best.pt
  python test.py --weights path/to/best.pt --data VisDrone.yaml --split test
"""
import sys
from pathlib import Path
import os
import argparse

# 与 train.py 一致：优先使用本地 ultralytics 源码
code_root = Path(__file__).resolve().parent
local_repo_path = str(code_root / "ultralytics")
if os.environ.get("PYTHONPATH"):
    if local_repo_path not in os.environ["PYTHONPATH"]:
        os.environ["PYTHONPATH"] = f"{local_repo_path}:{os.environ['PYTHONPATH']}"
else:
    os.environ["PYTHONPATH"] = local_repo_path
sys.path.insert(0, local_repo_path)

from ultralytics import YOLO


def parse_args():
    p = argparse.ArgumentParser(description="在测试集上评估 YOLO 模型")
    p.add_argument(
        "--weights",
        type=str,
        default="runs/detect/yolo26!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!/yolo26n_640sz_noNwD!!!0.442/weights/last.pt",
        help="权重路径，如 best.pt 或 last.pt",
    )
    p.add_argument(
        "--data",
        type=str,
        default="VisDrone.yaml",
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
        help="验证时的 batch size",
    )
    p.add_argument(
        "--imgsz",
        type=int,
        default=640,
        help="输入尺寸，建议与训练时一致",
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
        help="NMS 的 IoU 阈值，越小重复框越少（默认 0.7，可改为 0.5）",
    )
    p.add_argument(
        "--conf",
        type=float,
        default=0.6,
        help="置信度阈值，低于此的检测不参与评估；看图时可改为 0.5",
    )
    return p.parse_args()


def main():
    args = parse_args()
    weights_path = Path(args.weights)
    if not weights_path.is_absolute():
        weights_path = code_root / weights_path
    if not weights_path.exists():
        print(f"错误: 权重文件不存在: {weights_path}")
        sys.exit(1)

    print(f"加载模型: {weights_path}")
    model = YOLO(str(weights_path))
    print(f"在 {args.split} 集上评估 (data={args.data}, batch={args.batch}, imgsz={args.imgsz})")
    metrics = model.val(
        data=args.data,
        split=args.split,
        batch=args.batch,
        imgsz=args.imgsz,
        device=args.device,
        iou=args.iou,
        conf=args.conf,
    )

    # 打印常用指标（属性名以 Ultralytics DetectionValidator 为准）
    if hasattr(metrics, "box"):
        box = metrics.box
        print("\n========== 评估结果 ==========")
        print(f"  mAP50:      {getattr(box, 'map50', 'N/A')}")
        print(f"  mAP50-95:   {getattr(box, 'map', 'N/A')}")
        print(f"  Precision:  {getattr(box, 'mp', 'N/A')}")
        print(f"  Recall:     {getattr(box, 'mr', 'N/A')}")
    else:
        print(metrics)
    return metrics


if __name__ == "__main__":
    main()
