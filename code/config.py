"""
训练配置文件

只需要改这里的参数，就可以控制 demo.py 里的训练过程。
没在这里出现的参数，都会使用 Ultralytics YOLO 的默认值。
"""

TRAIN_CONFIG = {
    # ===== 基本必需参数 =====
    "data": "VisDrone_merge7.yaml",  # 数据集配置文件路径
    "epochs": 200,  # 训练轮数（配合 patience 提前停止）
    "batch": 8,  # batch size
    "imgsz": 1024,  # 输入图片尺寸（32 的倍数，减少 stride 对齐告警）

    # ===== 速度 / 资源相关 =====
    "cache": True,  # 是否缓存数据到内存/硬盘，加速训练
    "workers": 8,  # dataloader 线程数
    "device": '0',  # 使用的 GPU 编号，'0,1' 表示使用 0 号和 1 号两张卡
    "amp": True,  # 自动混合精度训练，一般显存更省、速度更快

    # ===== 日志 / 输出目录 =====
    "project": None,  # 指定保存工程根目录；None 用默认 runs/detect
    "name": "yolo26s-p2-mseaf_1024sz_reg_merge7_PRO3",  # 本次实验子目录名
    "exist_ok": False,  # 目录已存在时是否覆盖；False 会自动加后缀
    "verbose": True,  # 是否打印详细日志

    # ===== 训练策略 / 优化器 =====
    "pretrained": True,  # 是否加载预训练权重（如果 model 支持）
    "optimizer": "MuSGD",  # 优化器类型，"auto" 让框架自动选择

    # ===== 随机数 / 复现性 =====
    "seed": 0,  # 随机种子，方便复现实验
    "deterministic": False,  # 是否开启确定性模式（更可复现，可能稍慢）

    # ===== 高级：可按需打开，没写的都走默认 =====
    # "cos_lr": False,          # 是否使用余弦退火学习率
    # "multi_scale": 0.0,       # 多尺度训练，>0 时启用
    "resume": False,          # 是否从某个权重/断点继续训练
    "patience": 25,           # 早停轮数，验证集长期不提升则停止
    "cos_lr": True,           # 余弦退火学习率
    "lr0": 0.005,             # 初始学习率
    "lrf": 0.01,              # 最终学习率比例（默认 0.01）
    "weight_decay": 0.001,   # 增大权重衰减，抑制过拟合
    "dropout": 0.1,           # 轻量 dropout 正则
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
    "mosaic": 1.0,            # mosaic 增强强度
    "close_mosaic": 30,       # 在最后 n 个 epoch 关闭 Mosaic
    # ===== 额外推荐的数据增强（从轻量开始）=====
    "mixup": 0.0,            # MixUp 概率
    # "cutmix": 0.1,           # CutMix 概率
    # RandomPerspective 相关增强（由 degrees/translate/scale/shear/perspective 共同生效）
    # "shear": 1.0,            # 剪切角（deg），建议 0.0~2.0
    # "perspective": 0.0005,  # 透视变换强度（默认通常很小）
    
    # ===== 自定义损失函数参数 =====
    "iou_ratio": 1,         # CIoU 和 NWD 损失的权重比例 (L_iou = iou_ratio * L_CIoU + (1 - iou_ratio) * NWDLoss)
}

# # A/B/C 小步网格实验（在 TRAIN_CONFIG 基础上覆盖）
# AB_TEST_CONFIGS = {
#     "A_stable": {
#         "name": "yolo26s_p2_mseaf_visdrone_A_stable",
#         "lr0": 0.005,
#         "weight_decay": 0.0015,
#         "mixup": 0.10,
#     },
#     "B_precision": {
#         "name": "yolo26s_p2_mseaf_visdrone_B_precision",
#         "lr0": 0.006,
#         "weight_decay": 0.0012,
#         "mixup": 0.05,
#     },
#     "C_generalization": {
#         "name": "yolo26s_p2_mseaf_visdrone_C_generalization",
#         "lr0": 0.004,
#         "weight_decay": 0.0020,
#         "mixup": 0.15,
#     },
# }

# # mAP50 优先评估标准：先看 mAP50，再看过拟合程度，最后看训练耗时
# EVAL_CRITERIA = {
#     "primary_metric": "metrics/mAP50(B)",
#     "secondary_metric": "train_val_gap",
#     "tertiary_metric": "elapsed_hours",
#     "record_fields": [
#         "best_epoch",
#         "best_mAP50",
#         "train_box_loss_last",
#         "val_box_loss_last",
#         "train_val_gap",
#         "elapsed_hours",
#     ],
#     "selection_rule": "highest_mAP50_then_lowest_gap_then_lowest_time",
# }

# # 备选分支：阶段2效果不足时再启用（不默认启用）
# FALLBACK_RECIPES = {
#     "two_stage_finetune": {
#         "stage1": {
#             "description": "冻结 backbone 前段，只训 neck/head",
#             "epochs": 30,
#             "freeze": 10,
#             "lr0": 0.0035,
#         },
#         "stage2": {
#             "description": "全量解冻，小学习率精调",
#             "epochs": 90,
#             "freeze": 0,
#             "lr0": 0.0025,
#         },
#     },
#     "light_pruning_finetune": {
#         "description": "10-20% 结构化剪枝后小学习率恢复",
#         "prune_ratio_candidates": [0.10, 0.15, 0.20],
#         "finetune_epochs": 50,
#         "finetune_lr0": 0.002,
#     },
# }

# predict_infer.py 使用：改这里即可指定推理输入与权重；命令行参数会覆盖同名字段。
# Windows 绝对路径示例: r"D:\data\a.jpg" 或 "D:/data/a.jpg"（不要写 "D:\..." 普通字符串，\ 会被当成转义）
PREDICT_CONFIG = {
    # ===== 待推理：相对 code 目录推荐正斜杠；绝对路径用 r"..." 或 D:/... =====
    "source": "datasets/datasets/VisDrone/images/train/0000072_05827_d_0000009.jpg",
    # 权重：相对 code 目录或绝对路径
    "weights": "runs/detect/yolo26!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!/yolo26n_p2_mseaf_640sz_noNwD!!!0.447_0.469/weights/best.pt",
    "imgsz": 640,
    "conf": 0.25,
    "iou": 0.7,
    "device": "0",
    "project": "runs/predict_infer",  # 相对 code 目录；也可写绝对路径
    "name": "exp",
    "exist_ok": False,
    "no_save": False,
    "show": False,
    "stream": False,
}
