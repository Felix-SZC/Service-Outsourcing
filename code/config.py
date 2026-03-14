"""
训练配置文件

只需要改这里的参数，就可以控制 demo.py 里的训练过程。
没在这里出现的参数，都会使用 Ultralytics YOLO 的默认值。
"""

TRAIN_CONFIG = {
    # ===== 基本必需参数 =====
    "data": "VisDrone.yaml",  # 数据集配置文件路径
    "epochs": 200,  # 训练轮数
    "batch": 16,  # batch size
    "imgsz": 1280,  # 输入图片尺寸

    # ===== 速度 / 资源相关 =====
    "cache": True,  # 是否缓存数据到内存/硬盘，加速训练
    "workers": 32,  # dataloader 线程数
    "device": 0,  # 使用的 GPU 编号
    "amp": True,  # 自动混合精度训练，一般显存更省、速度更快

    # ===== 日志 / 输出目录 =====
    "project": None,  # 指定保存工程根目录；None 用默认 runs/detect
    "name": "train_p2",  # 本次实验子目录名
    "exist_ok": False,  # 目录已存在时是否覆盖；False 会自动加后缀
    "verbose": True,  # 是否打印详细日志

    # ===== 训练策略 / 优化器 =====
    "pretrained": True,  # 是否加载预训练权重（如果 model 支持）
    "optimizer": "auto",  # 优化器类型，"auto" 让框架自动选择

    # ===== 随机数 / 复现性 =====
    "seed": 0,  # 随机种子，方便复现实验
    "deterministic": True,  # 是否开启确定性模式（更可复现，可能稍慢）

    # ===== 高级：可按需打开，没写的都走默认 =====
    # "cos_lr": False,          # 是否使用余弦退火学习率
    # "multi_scale": 0.0,       # 多尺度训练，>0 时启用
    # "resume": False,          # 是否从某个权重/断点继续训练
    # "lr0": 0.01,              # 初始学习率（默认 0.01）
    # "lrf": 0.01,              # 最终学习率比例（默认 0.01）
    # "warmup_epochs": 3.0,     # warmup 轮数
    # "weight_decay": 0.0005,   # 权重衰减
    # "momentum": 0.937,        # 动量
    "hsv_h": 0.015,           # 数据增强：色调
    "hsv_s": 0.7,             # 数据增强：饱和度
    "hsv_v": 0.4,             # 数据增强：亮度
    "degrees": 10.0,          # 旋转角度范围
    "translate": 0.1,         # 平移范围
    "scale": 0.5,             # 缩放范围
    "fliplr": 0.5,            # 左右翻转概率
    "mosaic": 1.0,            # mosaic 增强强度；0 关闭
    
    # ===== 自定义损失函数参数 =====
    "iou_ratio": 0.5,         # CIoU 和 NWD 损失的权重比例 (L_iou = iou_ratio * L_CIoU + (1 - iou_ratio) * NWDLoss)
}

