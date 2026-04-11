import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from datetime import datetime, timedelta

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 22

# ----------------- 1. 数据配置 (22项细化任务) -----------------
tasks_data = [
    ("赛题调研与需求分析", 4, 0),
    ("团队分工与资源配置", 2, 3),
    ("前后端架构技术选型", 2, 4),
    ("相关开源数据集获取", 3, 5),
    ("VisDrone类别重构与清洗", 4, 6),
    ("数据预处理脚本编写", 3, 8),
    ("YOLO26基线网络搭建", 3, 10),
    ("前端工程初始化与静态页", 5, 12),
    ("后端Flask基础接口开发", 4, 13),
    ("主干网引入MSEAF模块", 7, 15),
    ("颈部重构与P2检测头实现", 7, 18),
    ("验证基础数据增强策略", 4, 20),
    ("模型规模扩展(Scale S)调优", 6, 22),
    ("离线/实时处理逻辑开发", 8, 23),
    ("滑窗推理算法代码实现", 5, 25),
    ("异步流水线架构重构", 4, 27),
    ("边缘端INT8量化适配", 6, 28),
    ("前后端全链路联调对接", 5, 29),
    ("系统压力测试与稳定性验证", 4, 30),
    ("文档撰写与PPT制作", 12, 24),
    ("演示视频制作", 3, 35),
]

tasks_data.reverse()

num_tasks = len(tasks_data)
total_days = 37
fig_width = 15.2  # 进一步缩窄画布，减少留白
fig_height = 15
bar_height = 0.74

# ----------------- 2. 创建画布 -----------------
# 提高 DPI 以解决模糊问题
fig, ax = plt.subplots(figsize=(fig_width, fig_height), dpi=400)
ax.set_facecolor('#ffffff')

# 颜色定义
color_header_bg = '#5B9BD5'
color_grid = '#D9D9D9'
color_bar = '#7289DA'
color_text = '#333333'

# ----------------- 3. 绘制表格网格 -----------------
# X轴列宽定义：
# 任务名称列: -21 to -6.5 (宽度14.5)
# 持续时间列: -6.5 to 0 (宽度6.5)
# 进度区域: 0 to 37
x_min, x_max = -21, total_days + 0.3
y_min, y_max = -1, num_tasks + 2

ax.set_xlim(x_min, x_max)
ax.set_ylim(y_min, y_max)

# 绘制水平分隔线
for i in range(num_tasks + 3):
    ax.axhline(y=i - 0.5, color=color_grid, linewidth=1.0, zorder=1)

# 绘制垂直分隔线
v_lines = [-21, -6.5, 0] # 核心分隔线
for d in range(0, total_days + 1, 7): # 日期刻度线
    v_lines.append(d)
v_lines.append(total_days)

for vx in v_lines:
    ax.axvline(x=vx, color=color_grid, linewidth=1.0, zorder=1)

# ----------------- 4. 绘制表头 (字号进一步显著增大) -----------------
header_y = num_tasks + 1
sub_header_y = num_tasks

# 第一行表头背景
ax.add_patch(patches.Rectangle((x_min, header_y - 0.5), x_max - x_min, 1, facecolor=color_header_bg, zorder=2))

# 第一行表头文字 (居中，字号增大到 18)
ax.text(-13.75, header_y, "任务名称", color='white', ha='center', va='center', fontsize=26, fontweight='bold', zorder=3)
ax.text(-3.25, header_y, "持续时间", color='white', ha='center', va='center', fontsize=26, fontweight='bold', zorder=3)
ax.text(11, header_y, "3月", color='white', ha='center', va='center', fontsize=26, fontweight='bold', zorder=3)
ax.text(30, header_y, "4月", color='white', ha='center', va='center', fontsize=26, fontweight='bold', zorder=3)

# 第二行表头文字 (居中，字号 16)
ax.text(-13.75, sub_header_y, "总项目计划时间", color=color_text, ha='center', va='center', fontsize=22, fontweight='bold', zorder=3)
ax.text(-3.25, sub_header_y, "约5周", color=color_text, ha='center', va='center', fontsize=22, fontweight='bold', zorder=3)

# 日期文字 (12 -> 14)
start_dt = datetime(2026, 3, 10)
for i, d in enumerate(range(0, total_days + 1, 7)):
    curr_dt = start_dt + timedelta(days=d)
    date_str = f"{curr_dt.month}.{curr_dt.day}"
    ax.text(d, sub_header_y, date_str, color=color_text, ha='center', va='center', fontsize=21, fontweight='bold', zorder=3)

# ----------------- 5. 填充任务数据 (字号增大并全部居中) -----------------
for i, (name, duration, start_day) in enumerate(tasks_data):
    y_pos = i
    
    # 任务名称 (居中，x = -13.75，字号增大)
    ax.text(-13.75, y_pos, name, ha='center', va='center', fontsize=20, color=color_text, zorder=3)
    
    # 持续时间 (居中，x = -3.25，字号增大)
    ax.text(-3.25, y_pos, f"{duration}天", ha='center', va='center', fontsize=20, color=color_text, zorder=3)
    
    # 进度条
    rect_w = max(0, duration - 0.4)
    ax.add_patch(patches.Rectangle((start_day, y_pos - bar_height/2), rect_w, bar_height, facecolor=color_bar, zorder=4))
    
    triangle = np.array([
        [start_day + rect_w, y_pos - bar_height/2],
        [start_day + duration, y_pos],
        [start_day + rect_w, y_pos + bar_height/2]
    ])
    ax.add_patch(patches.Polygon(triangle, facecolor=color_bar, zorder=4))

# ----------------- 6. 最后修饰 -----------------
ax.set_xticks([])
ax.set_yticks([])
for spine in ax.spines.values():
    spine.set_visible(False)

plt.tight_layout(pad=0.04)
output_path = r"d:\学习\比赛\大二\大二下\服务外包\Service-Outsourcing\code\Gantt_Chart_Final.png"
# 使用更高质量保存
plt.savefig(output_path, dpi=400, bbox_inches='tight', pad_inches=0.008)
print(f"高清大字号居中版甘特图已成功生成: {output_path}")
