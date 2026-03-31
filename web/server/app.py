# -*- coding: utf-8 -*-
"""
凌云智感 · Flask 模拟后端
提供文件上传与模拟 YOLOv26 检测结果（可替换为真实模型推理）。
"""
import os
import random
import uuid
from datetime import datetime

from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

BASE = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

CATEGORIES = ["行人", "车辆", "建筑物", "动物", "其他"]


def _random_box():
    w = random.uniform(0.08, 0.25)
    h = random.uniform(0.08, 0.22)
    x = random.uniform(0.05, 0.95 - w)
    y = random.uniform(0.05, 0.9 - h)
    return [round(x, 4), round(y, 4), round(w, 4), round(h, 4)]


def _normal_conf(mean=0.85, sigma=0.06):
    # Box-Muller 近似正态
    u = random.random() or 0.1
    v = random.random() or 0.1
    import math

    z = math.sqrt(-2.0 * math.log(u)) * math.cos(2.0 * math.pi * v)
    x = mean + sigma * z
    return round(min(0.99, max(0.6, x)), 3)


def mock_detections(n=12):
    out = []
    for _ in range(n):
        label = random.choice(CATEGORIES)
        out.append(
            {
                "id": str(uuid.uuid4()),
                "label": label,
                "confidence": _normal_conf(),
                "box": _random_box(),
            }
        )
    return out


def count_by_category(dets):
    m = {c: 0 for c in CATEGORIES}
    for d in dets:
        lab = d.get("label")
        if lab in m:
            m[lab] += 1
    return m


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"ok": True, "time": datetime.utcnow().isoformat() + "Z"})


@app.route("/api/detect", methods=["POST"])
def detect():
    """接收 multipart 文件，保存到 uploads 并返回模拟检测结果。"""
    if "file" not in request.files:
        return jsonify({"error": "缺少 file 字段"}), 400
    f = request.files["file"]
    if not f.filename:
        return jsonify({"error": "文件名为空"}), 400

    ext = os.path.splitext(f.filename)[1].lower()
    safe_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}{ext}"
    save_path = os.path.join(UPLOAD_DIR, safe_name)
    f.save(save_path)

    dets = mock_detections(random.randint(8, 16))
    cat = count_by_category(dets)

    return jsonify(
        {
            "ok": True,
            "saved_path": save_path,
            "detections": dets,
            "categoryCount": cat,
        }
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
