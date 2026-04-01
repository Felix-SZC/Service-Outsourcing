# YOLO26 / 论文 Enhanced YOLOv11n 复现 — 对话摘要

> 供新开对话续读。路径均相对本仓库：`代码和赛事文件/code/ultralytics/`。

---

## 1. 论文模块含义（A / B / C）

- **A**：Backbone 中用 **MSEAF** 替换原 C3K2（多尺度边缘/自适应分支等）。
- **B**：**重构 Neck** + **P2 检测头**；核心模块为 **ScalCat**（跨尺度融合）、**Scal3DC**（P3/P4/P5 三维序列化融合）；文中还有 **Step1 / Step2 + Add 残差** 等 staged 路径。
- **C**：**SRepD** 检测头（统一通道如 256、共享/重参数化卷积如 DEConv），侧重 **轻量化** 与头部分配，mAP 主增益通常不如 B。
- **P2**：仅在原 Neck 上 **增加 P2 头**，不重构 Neck。

论文实验记号（原文）：Baseline=YOLOv11n；A/B/C/P2 含义同上；B 相对「仅 P2」在 VisDrone 上提升约 **0.4% mAP50** 量级（小增量）。

---

## 2. ScalCat vs Scal3DC（概念）

| 模块 | 作用 |
|------|------|
| **Scal3DC** | 输入 **P3、P4、P5** 三路，对齐空间与通道后沿 **尺度维** stack，用 **Conv3d** 融合，输出多为 **P3 分辨率** 的增强特征。 |
| **ScalCat** | **跨尺度三路**（论文：大/中/小）：大尺度 max+avg 池化后相加，中尺度保持，小尺度上采样，对齐后 **concat** 再融合。 |

---

## 3. MuSGD 与 Scal3DC 的冲突（历史问题）

- **原因**：`nn.Conv3d` 权重为 **5D**；训练器曾把 `ndim >= 2` 的参数都丢进 Muon 组；而 Muon 的 `zeropower_via_newtonschulz5` 要求 **2D**（或对 4D 做 `view` 后再正交化）。**5D 未处理 → AssertionError**。
- **相关文件**：`ultralytics/optim/muon.py`、`ultralytics/engine/trainer.py`（参数分组）。
- **缓解思路**：**MuSGDCompat**（或对 5D 走纯 SGD 子路径）；或 **不用含 Scal3DC 的 YAML** 时原生 MuSGD 一般无此问题。

当前仓库中 **`muon_update` 已对 `ndim >= 4` 做 `view(out, -1)`**，5D 也会展成 2D 再走 Newton–Schulz，**原生 MuSGD 在含 Conv3d 时也可能可跑**；若仍报错再优先 **MuSGDCompat**。

---

## 4. 已落地的代码改动（按主题）

### 4.1 论文 C（两阶段计划）

- **C-Lite**：`yolo26-p2-mseaf-c-lite.yaml` + `SRepDLiteDetect`（统一通道 + 共享 Conv stem，保持 YOLO26 `Detect` 输出契约）。
- **C-Full**：`yolo26-p2-mseaf-c-full.yaml` + `SRepDDetect` + **DEConv**（训练多分支，`fuse()` 可合并）；另有 `yolo26-p2-mseaf-c.yaml` 等变体。
- **实现位置**：`ultralytics/nn/modules/head.py`（`DEConv`、`SRepDLiteDetect`、`SRepDDetect`）；`tasks.py` 注册；`modules/__init__.py` 导出。

**用户反馈**：`p2-mseaf-c` 相对 `p2-mseaf` 测试集未明显变好、训练慢数倍——与论文 C「偏轻量化、数据集依赖」一致，属常见现象。

### 4.2 论文 B 纠正（ScalCat / Scal3DC / Neck YAML）

- **ScalCat**：改为 **仅支持三输入** `[large, medium, small]`，**删除单输入近似**。
- **Scal3DC**：对齐 → stack → Conv3d（含 BN3d、ReLU）→ 尺度维聚合 → `out` 1×1 Conv。
- **Add**：`block.py` 中新增，供 YAML 里 **残差相加**。
- **Neck**：`yolo26-mseaf-b.yaml` 重写为 **Step1 Scal3DC + Add**、**P2 融合**、**Step2 Scal3DC + Add**、**P3/P4 多输入 ScalCat**、**P5 残差路径** 等。
- **解析**：`tasks.py` 中 **ScalCat 的 `from` 必须为长度 3 的列表**，否则 `ValueError`。

### 4.3 MuSGD / MuSGDCompat

- 仓库内已有 **`MuSGDCompat`** 及 `trainer` 中对 `MuSGDCompat` 的分组与构造。
- **建议**：含 **B（Scal3DC）** 时 **MuSGDCompat 通常更稳**；**纯 A+P2（无 Conv3d）** 可优先试原生 **MuSGD**。

---

## 5. 对「普通 YOLO26」的影响

- **`yolo26.yaml` 等标准配置**：**不受影响**（不用 ScalCat/Scal3DC）。
- **原生 MuSGD**：无 5D 卷积的模型 **行为与以前一致**。
- **破坏性注意**：**`yolo26-b.yaml`** 仍使用 **单输入** `ScalCat`（`[-1, …, ScalCat, …]`），与当前 **强制三输入** 解析 **不兼容，会报错**。论文 B 请以 **`yolo26-mseaf-b.yaml`** 为准；若需保留旧 `yolo26-b.yaml`，须改为三输入 ScalCat 或废弃该文件。

---

## 6. 用户实验结论（对话中）

- **B（mseaf-b）** 相对 **A+P2（p2-mseaf）**：验证集 mAP50 有时不错，**测试集**仍可能不如 p2-mseaf（**过拟合 / 分布差异 / B 增量小** 等）。
- **C（p2-mseaf-c）**：相对 p2-mseaf **测试集未明显变好**，**训练更慢**（头更重、训练期多分支）。

---

## 7. 关键文件路径速查

| 用途 | 路径 |
|------|------|
| A+P2 | `ultralytics/cfg/models/26/yolo26-p2-mseaf.yaml` |
| A+B（当前纠正版） | `ultralytics/cfg/models/26/yolo26-mseaf-b.yaml` |
| 旧 B 近似（与当前 ScalCat 冲突） | `ultralytics/cfg/models/26/yolo26-b.yaml` |
| C-Lite / C-Full | `yolo26-p2-mseaf-c-lite.yaml`、`yolo26-p2-mseaf-c-full.yaml`、`yolo26-p2-mseaf-c.yaml` |
| ScalCat / Scal3DC / Add | `ultralytics/nn/modules/block.py` |
| 解析 ScalCat / Scal3DC | `ultralytics/nn/tasks.py` |
| SRepD 头 | `ultralytics/nn/modules/head.py` |
| MuSGD / MuSGDCompat | `ultralytics/optim/muon.py`、`ultralytics/engine/trainer.py` |

---

## 8. 新开对话可继续的方向

1. 修复或标注废弃 **`yolo26-b.yaml`**，避免误用单输入 ScalCat。
2. 在赛题数据上 **固定 seed** 做 **MuSGD vs MuSGDCompat** 长训对照（看 mAP50-95、APs）。
3. B 的 **消融**（去 Step2 / 去 P5 残差 / 调通道）定位测试集掉点原因。
4. 论文 Fig.4/Fig.5 **逐节点** 与当前 YAML 对照表（若需写报告）。

---

*本文件由用户请求根据对话整理生成，日期以本地为准。*
