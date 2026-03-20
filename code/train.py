import sys
from pathlib import Path
import os

# --- 正确设置源码路径 ---
# 获取 train.py 所在的目录，即 '.../code'
code_root = Path(__file__).resolve().parent
# 拼接出我们本地 ultralytics 仓库的根目录
local_repo_path = str(code_root / "ultralytics")

# 当使用多GPU（DDP）训练时，框架会创建新的子进程。
# 子进程不会继承主进程的 sys.path 修改，因此需要通过设置 PYTHONPATH 环境变量
# 来确保它们也能正确找到我们本地修改过的 ultralytics 源码。
# 我们需要将本地代码库的路径放在最前面，让Python优先搜索。
if os.environ.get('PYTHONPATH'):
    if local_repo_path not in os.environ['PYTHONPATH']:
         os.environ['PYTHONPATH'] = f"{local_repo_path}:{os.environ['PYTHONPATH']}"
else:
    os.environ['PYTHONPATH'] = local_repo_path

# 同时为当前主进程也设置正确的路径
sys.path.insert(0, local_repo_path)

# --- 后续代码不变 ---
from ultralytics import YOLO
from config import TRAIN_CONFIG
import yaml


def main():
    # 使用带有 SE 注意力机制的新架构配置
    model = YOLO("yolo26n.pt")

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
