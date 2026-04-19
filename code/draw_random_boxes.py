"""
随机抽若干张图，读取同名 txt 中的框并画到图上保存。

默认 txt 为 VisDrone 提交格式（8 列）:
  left,top,width,height,score,category,truncation,occlusion
第 6 列按当前项目类别空间（1~nc）解析，图上显示对应英文类名（如 person、car）。

用法（在 code 目录）:
  python draw_random_boxes.py \\
    --images datasets/datasets/VisDrone2019-DET-test-challenge/images \\
    --txt runs/detect/challenge_submission_v2/results \\
    --num 8 --out runs/vis_draw_samples

  python draw_random_boxes.py --images ... --txt ... --num 5 --seed 42
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path

import cv2


def parse_args():
    p = argparse.ArgumentParser(description="随机抽图 + 读同名 txt 画框")
    p.add_argument("--images", type=Path, required=True, help="图片目录（递归搜索 jpg/png 等）")
    p.add_argument("--txt", type=Path, required=True, help="与图片同名的 txt 所在目录")
    p.add_argument("--num", type=int, default=8, help="随机抽取张数")
    p.add_argument("--out", type=Path, default=Path("runs/vis_draw_samples"), help="输出目录")
    p.add_argument("--seed", type=int, default=None, help="随机种子，便于复现")
    p.add_argument(
        "--thick",
        type=int,
        default=2,
        help="线宽（像素）",
    )
    return p.parse_args()


EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}

# 当前项目（数据合并后）类别：提交 txt 第 6 列使用 1~7
PROJECT_CAT_NAMES: dict[int, str] = {
    1: "person",
    2: "bicycle",
    3: "car",
    4: "freight_vehicle",
    5: "tricycle",
    6: "bus",
    7: "motor",
}


def category_to_name(cat: int) -> str:
    return PROJECT_CAT_NAMES.get(cat, f"cls{cat}")


def collect_images(root: Path) -> list[Path]:
    files = [p for p in root.rglob("*") if p.suffix.lower() in EXTS]
    return sorted(files)


def parse_visdrone_lines(path: Path) -> list[tuple[int, int, int, int, float, int]]:
    """返回 [(left, top, w, h, score, cat), ...]"""
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(",")
        if len(parts) < 6:
            continue
        left, top, w, h = int(float(parts[0])), int(float(parts[1])), int(float(parts[2])), int(float(parts[3]))
        score = float(parts[4])
        cat = int(float(parts[5]))
        rows.append((left, top, w, h, score, cat))
    return rows


def main():
    args = parse_args()
    if args.seed is not None:
        random.seed(args.seed)

    imgs = collect_images(args.images)
    if not imgs:
        raise SystemExit(f"未在目录找到图片: {args.images}")

    n = min(args.num, len(imgs))
    picked = random.sample(imgs, n)
    args.out.mkdir(parents=True, exist_ok=True)

    for img_path in picked:
        stem = img_path.stem
        txt_path = args.txt / f"{stem}.txt"
        dets = parse_visdrone_lines(txt_path)

        im = cv2.imread(str(img_path))
        if im is None:
            print(f"跳过（读图失败）: {img_path}")
            continue

        h, w = im.shape[:2]
        for left, top, bw, bh, score, cat in dets:
            x2, y2 = left + bw, top + bh
            left = max(0, min(left, w - 1))
            top = max(0, min(top, h - 1))
            x2 = max(0, min(x2, w))
            y2 = max(0, min(y2, h))
            cv2.rectangle(im, (left, top), (x2, y2), (0, 255, 0), args.thick)
            name = category_to_name(cat)
            label = f"{name} {score:.2f}"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            ty = max(th + 4, top - 4)
            cv2.rectangle(im, (left, ty - th - 4), (left + tw + 4, ty + 2), (0, 0, 0), -1)
            cv2.putText(
                im,
                label,
                (left + 2, ty),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 255),
                1,
                cv2.LINE_AA,
            )

        out_path = args.out / f"{stem}_draw.jpg"
        cv2.imwrite(str(out_path), im)
        print(f"已保存 {out_path}  （框数={len(dets)}，txt={txt_path}）")

    print(f"完成，共输出 {n} 张到 {args.out.resolve()}")


if __name__ == "__main__":
    main()
