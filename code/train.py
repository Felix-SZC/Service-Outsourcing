import sys
from pathlib import Path

# 优先使用本地修改后的 ultralytics 源码
sys.path.insert(0, str(Path(__file__).resolve().parent / "ultralytics"))

from ultralytics import YOLO
from config import TRAIN_CONFIG
import yaml


def main():
    # 使用带有 SE 注意力机制的新架构配置
    model = YOLO("yolov11_p2_se.yaml")

    # 在训练开始前就把本次使用的 TRAIN_CONFIG 保存到将要输出的目录
    project = TRAIN_CONFIG.get("project") or "runs/detect"
    name = TRAIN_CONFIG.get("name") or "exp"
    save_dir = Path(project) / name
    save_dir.mkdir(parents=True, exist_ok=True)

    config_path = save_dir / "train_config_used.yaml"
    with open(config_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(
            TRAIN_CONFIG,
            f,
            allow_unicode=True,
            sort_keys=False,
        )

    # 开始训练
    results = model.train(**TRAIN_CONFIG)
    return results


if __name__ == "__main__":
    main()