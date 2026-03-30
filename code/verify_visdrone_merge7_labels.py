"""
检查 VisDrone 7 类合并标签：类别 id 必须全部在 [0, 6]。
若出现 >=7，训练会在 TaskAlignedAssigner 里 CUDA index out of bounds（与 pd_scores 类别维不一致）。

常见原因：VisDrone_merge7/labels 未运行 remap，或误把该目录指向原版 labels（仍为 0–9）。

用法（在 code 目录）:
  python verify_visdrone_merge7_labels.py
  python verify_visdrone_merge7_labels.py --nc 7 --root datasets/datasets/VisDrone_merge7
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

_CODE_ROOT = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--nc", type=int, default=7, help="类别数，合法 id 为 0..nc-1")
    p.add_argument(
        "--root",
        type=Path,
        default=_CODE_ROOT / "datasets" / "datasets" / "VisDrone_merge7",
        help="合并数据集根目录（含 labels/train|val|test）",
    )
    args = p.parse_args()
    root = args.root
    if not root.is_absolute():
        root = (_CODE_ROOT / root).resolve()

    labels_root = root / "labels"
    if not labels_root.is_dir():
        print(f"错误: 不存在 {labels_root}")
        print("请先运行: python remap_visdrone_labels_merge7.py")
        return 1

    bad_files: list[tuple[Path, int, int]] = []  # path, cls, line_no
    cls_counter: Counter[int] = Counter()
    total_lines = 0

    for split in ("train", "val", "test"):
        d = labels_root / split
        if not d.is_dir():
            continue
        for txt in sorted(d.glob("*.txt")):
            for li, line in enumerate(txt.read_text(encoding="utf-8").splitlines(), 1):
                s = line.strip()
                if not s:
                    continue
                parts = s.split()
                try:
                    c = int(float(parts[0]))
                except ValueError:
                    bad_files.append((txt, -999, li))
                    continue
                cls_counter[c] += 1
                total_lines += 1
                if c < 0 or c >= args.nc:
                    bad_files.append((txt, c, li))

    print(f"扫描根目录: {root}")
    print(f"标注总行数: {total_lines}")
    if cls_counter:
        print("类别 id 计数（应为 0~{}）:".format(args.nc - 1))
        for k in sorted(cls_counter.keys()):
            print(f"  {k}: {cls_counter[k]}")

    if bad_files:
        print(f"\n错误: 发现 {len(bad_files)} 处非法类别 id（有效范围 0..{args.nc - 1}）")
        for fp, c, li in bad_files[:30]:
            print(f"  {fp} 第{li}行: cls={c}")
        if len(bad_files) > 30:
            print(f"  ... 另有 {len(bad_files) - 30} 处")
        print("\n处理: 重新执行 python remap_visdrone_labels_merge7.py")
        print("切勿将 VisDrone_merge7/labels 软链到 VisDrone/labels（原版为 10 类）。")
        return 1

    print("\n通过: 所有标签类别 id 均在 [0, {}]。".format(args.nc - 1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
