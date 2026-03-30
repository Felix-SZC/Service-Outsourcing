"""
从原始 VisDrone YOLO 标签生成 7 类合并标签（方案 A）。

- 只读：datasets/datasets/VisDrone/labels/{train,val,test}
- 写入：
  1) datasets/datasets/VisDrone/labels_merge7/{train,val,test}  （与原版 labels 并列，不覆盖原文件）
  2) datasets/datasets/VisDrone_merge7/labels/{train,val,test} （供 VisDrone_merge7.yaml 训练）

并尝试将 VisDrone_merge7/images 链接到 VisDrone/images（Windows 可用 junction / symlink）。

用法（在 code 目录下）:
  python remap_visdrone_labels_merge7.py
  python remap_visdrone_labels_merge7.py --dry-run
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import yaml

_CODE_ROOT = Path(__file__).resolve().parent
_DEFAULT_MAP = _CODE_ROOT / "class_merge_map.yaml"
_SPLITS = ("train", "val", "test")


def load_map(path: Path) -> dict[int, int]:
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    m = raw["old_id_to_new_id"]
    return {int(k): int(v) for k, v in m.items()}


def remap_line(line: str, id_map: dict[int, int]) -> str | None:
    line = line.strip()
    if not line:
        return None
    parts = line.split()
    old_cls = int(float(parts[0]))
    if old_cls not in id_map:
        raise ValueError(f"未知类别 id: {old_cls}")
    parts[0] = str(id_map[old_cls])
    return " ".join(parts) + "\n"


def process_txt(src: Path, dst: Path, id_map: dict[int, int], dry_run: bool) -> tuple[int, int]:
    """返回 (写出函数, 跳过空行数)"""
    text = src.read_text(encoding="utf-8")
    out_lines: list[str] = []
    skipped_empty = 0
    for line in text.splitlines():
        s = line.strip()
        if not s:
            skipped_empty += 1
            continue
        out_lines.append(remap_line(s, id_map) or "")
    body = "".join(out_lines)
    if not dry_run:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(body, encoding="utf-8")
    return len(out_lines), skipped_empty


def ensure_images_link(visdrone: Path, merge_root: Path, dry_run: bool) -> None:
    """VisDrone_merge7/images -> ../VisDrone/images"""
    target = (visdrone / "images").resolve()
    link = merge_root / "images"
    if link.exists() or link.is_symlink():
        if link.is_symlink() and link.resolve() == target:
            print(f"已存在正确链接: {link} -> {target}")
            return
        if link.is_dir() and not link.is_symlink():
            print(f"跳过链接: {link} 已存在且为实体目录（请手动检查）")
            return
    if dry_run:
        print(f"[dry-run] 将创建 images 链接: {link} -> {target}")
        return
    merge_root.mkdir(parents=True, exist_ok=True)
    try:
        link.symlink_to(target, target_is_directory=True)
        print(f"已创建 symlink: {link} -> {target}")
    except OSError as e:
        if sys.platform == "win32":
            # junction: mklink /J link target
            try:
                subprocess.run(
                    ["cmd", "/c", "mklink", "/J", str(link), str(target)],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                print(f"已创建目录联接(Junction): {link} -> {target}")
            except (subprocess.CalledProcessError, FileNotFoundError):
                print(
                    "无法自动创建 images 链接。请任选其一：\n"
                    "  1) Windows 开启「开发人员模式」后重试 symlink；或\n"
                    f"  2) 管理员 CMD 执行: mklink /J \"{link}\" \"{target}\"\n"
                    f"  3) 或将文件夹复制（占用空间大）: xcopy /E /I \"{target}\" \"{link}\""
                )
                sys.exit(1)
        else:
            raise e from None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true", help="只打印不写入")
    p.add_argument("--map", type=Path, default=_DEFAULT_MAP, help="class_merge_map.yaml 路径")
    args = p.parse_args()

    id_map = load_map(args.map)

    visdrone = (_CODE_ROOT / "datasets" / "datasets" / "VisDrone").resolve()
    merge_root = (_CODE_ROOT / "datasets" / "datasets" / "VisDrone_merge7").resolve()
    labels_out_parallel = visdrone / "labels_merge7"
    labels_out_train = merge_root / "labels"

    if not (visdrone / "labels").is_dir():
        print(f"错误: 找不到原始标签目录: {visdrone / 'labels'}")
        sys.exit(1)

    ensure_images_link(visdrone, merge_root, args.dry_run)

    total_files = 0
    for split in _SPLITS:
        src_dir = visdrone / "labels" / split
        if not src_dir.is_dir():
            print(f"跳过不存在的 split: {src_dir}")
            continue
        txts = sorted(src_dir.glob("*.txt"))
        if args.dry_run:
            print(f"{split}: 将处理 {len(txts)} 个 txt（每个写两处：labels_merge7 + VisDrone_merge7/labels）")
            total_files += len(txts)
            continue
        for src in txts:
            rel = src.relative_to(src_dir)
            for base in (labels_out_parallel / split, labels_out_train / split):
                dst = base / rel.name
                process_txt(src, dst, id_map, args.dry_run)
            total_files += 1
        print(f"{split}: 已写 {len(txts)} 个 txt")

    if args.dry_run:
        print(f"[dry-run] 共约 {total_files} 个源文件。去掉 --dry-run 后执行实际写入与链接。")
    else:
        print(f"完成。合并标签已写入:\n  {labels_out_parallel}\n  {labels_out_train}")
        print("训练示例: yolo train data=VisDrone_merge7.yaml model=yolo26-p2-mseaf.yaml ...")


if __name__ == "__main__":
    main()
