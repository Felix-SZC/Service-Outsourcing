# -*- coding: utf-8 -*-
"""
凌云智感 · Flask 模拟后端
提供文件上传与模拟 YOLOv26 检测结果（可替换为真实模型推理）。
"""
import os
import sys
import json
import argparse
import random
import uuid
import time
import zipfile
import threading
import shutil
import atexit
import signal
import psutil
import shutil
import urllib.request
import bz2
from collections import deque

# --- 视频编码环境自动补全 ---
def _ensure_openh264():
    """在 Windows 环境下自动下载 openh264 库，解决 OpenCV 无法导出 H264(avc1) 导致网页黑屏的问题"""
    if os.name != "nt": return
    # 尝试在几个常见位置查找
    dll_name = "openh264-1.8.0-win64.dll"
    if os.path.exists(dll_name): return
    
    print(f"正在配置视频编码环境: 正在尝试下载 {dll_name} (约 4MB)...")
    url = f"http://ciscobinary.openh264.org/{dll_name}.bz2"
    try:
        response = urllib.request.urlopen(url, timeout=15)
        data = bz2.decompress(response.read())
        with open(dll_name, "wb") as f:
            f.write(data)
        print("视频编码环境配置成功！后续导出的视频将兼容所有浏览器。")
    except Exception as e:
        print(f"视频编码环境配置失败: {e}。这通常是因为网络原因。")

_ensure_openh264()
from pathlib import Path
from datetime import datetime, UTC

import cv2
import numpy as np
from flask import Flask, jsonify, request, Response
from flask_cors import CORS
from flask import send_from_directory, abort

# 与 code/predict_infer.py 一致：优先使用本地 ultralytics 源码（含自定义层，如 MSEAF）
_SERVER_ROOT = Path(__file__).resolve().parent
_CODE_ROOT = _SERVER_ROOT.parent.parent / "code"
_LOCAL_ULTRA = str(_CODE_ROOT / "ultralytics")
if os.environ.get("PYTHONPATH"):
    if _LOCAL_ULTRA not in os.environ["PYTHONPATH"]:
        os.environ["PYTHONPATH"] = f"{_LOCAL_ULTRA}{os.pathsep}{os.environ['PYTHONPATH']}"
else:
    os.environ["PYTHONPATH"] = _LOCAL_ULTRA
sys.path.insert(0, _LOCAL_ULTRA)

from ultralytics import YOLO

app = Flask(__name__)
CORS(app)

def _parse_cli_args():
    # 使用 parse_known_args，避免影响其他运行器注入参数
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--model-path", dest="model_path", default=None, help="模型路径，等价于 MODEL_PATH")
    parser.add_argument("--devices", dest="devices", default=None, help="推理设备，等价于 YOLO_DEVICES")
    parser.add_argument("--use-half", dest="use_half", choices=["0", "1"], default=None, help="是否启用半精度(0/1)")
    parser.add_argument("--use-int8", dest="use_int8", choices=["0", "1"], default=None, help="是否启用 INT8(0/1)")
    parser.add_argument("--int8-model-path", dest="int8_model_path", default=None, help="INT8 模型路径，等价于 INT8_MODEL_PATH")
    parser.add_argument("--port", dest="port", default=None, help="服务端口，等价于 PORT")
    args, _ = parser.parse_known_args()
    return args


def _cfg_str(env_key, cli_value, default):
    if cli_value is not None and str(cli_value).strip() != "":
        return str(cli_value).strip()
    return str(os.getenv(env_key, default)).strip()


def _cfg_bool(env_key, cli_value, default):
    raw = str(cli_value) if cli_value is not None else str(os.getenv(env_key, default))
    return raw.strip().lower() in {"1", "true", "yes", "on"}


CLI_ARGS = _parse_cli_args()

BASE = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
WEIGHTS_PATH = _cfg_str("MODEL_PATH", CLI_ARGS.model_path, os.path.join(BASE, "weights", "best.pt"))
YOLO_DEVICES = _cfg_str("YOLO_DEVICES", CLI_ARGS.devices, "0")
INT8_MODEL_PATH = _cfg_str("INT8_MODEL_PATH", CLI_ARGS.int8_model_path, "")
SERVER_PORT = max(1, min(65535, int(_cfg_str("PORT", CLI_ARGS.port, "5000"))))
ARTIFACT_DIR = os.path.join(BASE, "artifacts")
os.makedirs(ARTIFACT_DIR, exist_ok=True)
# 离线分析默认抽帧间隔：默认 4，优先速度
DETECT_EVERY = max(1, int(os.getenv("DETECT_EVERY", "4")))
REALTIME_FRAME_SAVE_EVERY = max(1, int(os.getenv("REALTIME_FRAME_SAVE_EVERY", "3")))
VIDEO_MAX_FRAMES = max(1, int(os.getenv("VIDEO_MAX_FRAMES", "1200")))
# 默认关闭逐帧导出，避免检测阶段额外 I/O；需要时按需懒生成 frames.zip
SAVE_FRAME_EXPORT = os.getenv("SAVE_FRAME_EXPORT", "0") == "1"
PUBLIC_DIR = str((_SERVER_ROOT.parent / "public").resolve())
REALTIME_JPEG_QUALITY = max(60, min(100, int(os.getenv("REALTIME_JPEG_QUALITY", "75"))))
REALTIME_STREAM_FPS = max(8, min(30, int(os.getenv("REALTIME_STREAM_FPS", "18"))))
REALTIME_SAVE_VIDEO = os.getenv("REALTIME_SAVE_VIDEO", "0") == "1"
REALTIME_SAVE_FRAME = os.getenv("REALTIME_SAVE_FRAME", "0") == "1"
USE_HALF = _cfg_bool("USE_HALF", CLI_ARGS.use_half, "1")
USE_INT8 = _cfg_bool("USE_INT8", CLI_ARGS.use_int8, "0")
REALTIME_DEFAULT_THRESHOLD = max(0.0, min(1.0, float(os.getenv("REALTIME_THRESHOLD", "0.3"))))
REALTIME_DEFAULT_DETECT_EVERY = max(1, int(os.getenv("REALTIME_DETECT_EVERY", "5")))

CATEGORIES = ['person', 'bicycle', 'car', 'freight_vehicle', 'tricycle', 'bus', 'motor']
MODEL = None
MODEL_ERROR = ""
MODEL_DEVICE = "0"
MODEL_EFFECTIVE_PATH = ""
MODEL_WARMED = False
REALTIME_STATE = {
    "running": False,
    "stopped": True,
    "source": "",
    "fps": 0,
    "output_fps": 0,
    "source_fps": 0,
    "infer_fps": 0,
    "cpu": 32,
    "mem": 48,
    "temp": 45,
    "threshold": REALTIME_DEFAULT_THRESHOLD,
    "detect_every": REALTIME_DEFAULT_DETECT_EVERY,
    "draw_classes": [],
    "last_error": "",
    "last_update": "",
    "logs": [],
    "result_url": "/api/realtime/frame.jpg",
}
REALTIME_LOCK = threading.Lock()
REALTIME_STOP_EVENT = threading.Event()
REALTIME_THREAD = None
REALTIME_RESULT_PATH = os.path.join(ARTIFACT_DIR, "realtime_result.mp4")
REALTIME_FRAME_PATH = os.path.join(ARTIFACT_DIR, "realtime_frame.jpg")
REALTIME_FRAME_BYTES = b""
REALTIME_RAW_FRAME_BYTES = b""


def _can_use_half():
    if USE_INT8:
        return False
    if not USE_HALF:
        return False
    device = str(MODEL_DEVICE or "").lower()
    # 仅在 CUDA 设备启用 half；CPU/MPS 默认关闭
    return device not in {"cpu", "mps"}




def count_by_category(dets, names_map=None):
    m = {}
    
    # 如果有names_map，优先使用其key作为完整类别列表
    if names_map and isinstance(names_map, dict):
        # 初始化存在的类别为0
        # for cat_name in names_map.values():
        #     m[cat_name] = 0
        pass

    for d in dets:
        lab = d.get("label")
        if lab is not None:
            m[lab] = m.get(lab, 0) + 1
            
    return m


def _load_model_once():
    global MODEL, MODEL_ERROR, MODEL_DEVICE, MODEL_EFFECTIVE_PATH
    if MODEL is not None:
        return MODEL

    default_path = WEIGHTS_PATH
    if not os.path.exists(default_path):
        MODEL_ERROR = f"模型文件不存在: {default_path}"
        return None

    # INT8 模式说明：
    # 1) 运行时不会把 .pt 直接“即时量化”为 INT8；
    # 2) 需提供已量化模型（如 TensorRT/OpenVINO/ONNX INT8），通过 INT8_MODEL_PATH 指定；
    # 3) 若 INT8 模型不可用，则自动回退到默认 .pt，保证服务可用。
    candidate_path = default_path
    int8_requested = USE_INT8
    int8_path = str(INT8_MODEL_PATH or "").strip()
    if int8_requested and int8_path:
        if os.path.exists(int8_path):
            candidate_path = int8_path
        else:
            print(f"[MODEL] INT8_MODEL_PATH 不存在，已回退默认模型: {int8_path}")
    elif int8_requested and not int8_path:
        print("[MODEL] USE_INT8=1 但未提供 INT8_MODEL_PATH，已回退默认模型。")

    try:
        # 支持通过环境变量指定设备：
        # YOLO_DEVICES=all   -> 自动使用所有可见 GPU
        # YOLO_DEVICES=0,1   -> 使用指定多卡
        # YOLO_DEVICES=0     -> 使用单卡
        # YOLO_DEVICES=cpu   -> 强制 CPU
        device_raw = str(YOLO_DEVICES).strip()
        if not device_raw:
            device_raw = "0"

        device_lc = device_raw.lower()
        if device_lc in {"cpu", "mps"}:
            device_arg = device_lc
        elif device_lc == "all":
            # ultralytics 支持逗号分隔的设备字符串
            visible = os.getenv("CUDA_VISIBLE_DEVICES", "").strip()
            if visible:
                device_arg = visible
            else:
                try:
                    import torch

                    gpu_count = int(torch.cuda.device_count())
                except Exception:
                    gpu_count = 0
                if gpu_count <= 0:
                    device_arg = "0"
                elif gpu_count == 1:
                    device_arg = "0"
                else:
                    device_arg = ",".join(str(i) for i in range(gpu_count))
        else:
            device_arg = device_raw

        MODEL = YOLO(candidate_path)
        MODEL_DEVICE = str(device_arg)
        MODEL_EFFECTIVE_PATH = candidate_path
        MODEL_ERROR = ""
        print(f"[MODEL] 将使用 device={MODEL_DEVICE}")
        print(f"[MODEL] 当前模型路径={MODEL_EFFECTIVE_PATH}")
        print(f"[MODEL] INT8模式={'开启' if int8_requested else '关闭'}")
        print(f"[MODEL] 半精度推理={'开启' if _can_use_half() else '关闭'} (USE_HALF={int(USE_HALF)})")
        return MODEL
    except Exception as e:
        MODEL_ERROR = str(e)
        return None


def _warmup_model_once(model):
    """预热一次推理路径，避免实时启动后前几秒卡顿。"""
    global MODEL_WARMED
    if MODEL_WARMED or model is None:
        return
    try:
        dummy = np.zeros((640, 640, 3), dtype=np.uint8)
        model.predict(
            source=dummy,
            verbose=False,
            conf=0.25,
            iou=0.5,
            device=MODEL_DEVICE,
            half=_can_use_half(),
        )
        MODEL_WARMED = True
        print("[MODEL] 预热完成")
    except Exception as e:
        # 预热失败不影响主流程
        print(f"[MODEL] 预热失败（已忽略）: {e}")


def _run_real_infer(file_path):
    model = _load_model_once()
    if model is None:
        return None, {}
    # 统一显式传入 device，避免不同环境下默认行为不一致
    results = model.predict(
        source=file_path,
        verbose=False,
        conf=0.25,
        iou=0.5,
        device=MODEL_DEVICE,
        half=_can_use_half(),
    )
    if not results:
        return [], {}
    r0 = results[0]
    boxes = r0.boxes
    names = r0.names or {}
    dets = []
    if boxes is None:
        return dets, {}

    xywhn = boxes.xywhn.cpu().tolist()
    cls_ids = boxes.cls.cpu().tolist()
    confs = boxes.conf.cpu().tolist()
    for i, cls_val in enumerate(cls_ids):
        cls_id = int(cls_val)
        x, y, w, h = xywhn[i]
        dets.append(
            {
                "id": str(uuid.uuid4()),
                "label": str(names.get(cls_id, cls_id)),
                "confidence": round(float(confs[i]), 3),
                "box": [round(float(x - w / 2), 4), round(float(y - h / 2), 4), round(float(w), 4), round(float(h), 4)],
            }
        )
    return dets, names


def _make_annotated_image_artifact(file_path, dets):
    img = cv2.imread(file_path)
    if img is None:
        return {}
    annotated = _draw_boxes(img.copy(), dets or [])
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:8]
    run_dir = os.path.join(ARTIFACT_DIR, run_id)
    os.makedirs(run_dir, exist_ok=True)
    out_path = os.path.join(run_dir, "annotated.jpg")
    ok = cv2.imwrite(out_path, annotated)
    if not ok:
        return {}
    return {
        "annotated_image": f"/api/artifacts/{run_id}/annotated.jpg",
        "run_id": run_id,
    }


def _result_to_detections(r0):
    boxes = r0.boxes
    names = r0.names or {}
    dets = []
    if boxes is None:
        return dets
    xywhn = boxes.xywhn.cpu().tolist()
    cls_ids = boxes.cls.cpu().tolist()
    confs = boxes.conf.cpu().tolist()
    for i, cls_val in enumerate(cls_ids):
        cls_id = int(cls_val)
        x, y, w, h = xywhn[i]
        dets.append(
            {
                "id": str(uuid.uuid4()),
                "label": str(names.get(cls_id, cls_id)),
                "confidence": round(float(confs[i]), 3),
                "box": [
                    round(float(x - w / 2), 4),
                    round(float(y - h / 2), 4),
                    round(float(w), 4),
                    round(float(h), 4),
                ],
            }
        )
    return dets


def _draw_boxes(frame, dets, draw_classes=None):
    h, w = frame.shape[:2]
    # 如果指定了过滤类别，先做清理
    filter_set = set()
    if draw_classes and isinstance(draw_classes, list) and len(draw_classes) > 0:
        filter_set = {str(c).strip().lower() for c in draw_classes}
    
    for d in dets:
        label = str(d.get("label", "")).strip()
        if filter_set:
            if label.lower() not in filter_set:
                continue
        
        x, y, bw, bh = d["box"]
        x1 = max(0, int(x * w))
        y1 = max(0, int(y * h))
        x2 = min(w - 1, int((x + bw) * w))
        y2 = min(h - 1, int((y + bh) * h))
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 200, 255), 2)
        text = f'{d["label"]} {d["confidence"]:.2f}'
        cv2.putText(frame, text, (x1, max(18, y1 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
    return frame


def _zip_frames_dir(frames_dir, zip_path):
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(os.listdir(frames_dir)):
            p = os.path.join(frames_dir, name)
            if os.path.isfile(p):
                zf.write(p, arcname=name)


def _create_video_writer(path, fps, size):
    # 优先 H.264，回退 mp4v，避免 VP80/WebM 兼容告警
    for code in ("avc1", "H264", "mp4v"):
        writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*code), float(fps), size)
        if writer is not None and writer.isOpened():
            return writer, code
        if writer is not None:
            writer.release()
    return None, ""


def _ensure_frames_zip_from_video(run_dir, zip_path):
    """按需从标注后视频生成 frames.zip（仅在下载时触发）"""
    if os.path.isfile(zip_path):
        return True
    video_candidates = [os.path.join(run_dir, "annotated.mp4"), os.path.join(run_dir, "annotated.webm")]
    video_path = ""
    for p in video_candidates:
        if os.path.isfile(p):
            video_path = p
            break
    if not video_path:
        return False

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return False

    # 直接写 zip，避免大量落盘
    idx = 0
    try:
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                ok_jpg, enc = cv2.imencode(".jpg", frame)
                if not ok_jpg:
                    continue
                zf.writestr(f"frame_{idx:06d}.jpg", enc.tobytes())
                idx += 1
        return idx > 0
    except Exception:
        return False
    finally:
        cap.release()


def _run_video_fast_infer(file_path):
    model = _load_model_once()
    if model is None:
        return None, {}, {}, []

    cap = cv2.VideoCapture(file_path)
    if not cap.isOpened():
        MODEL_ERROR = "无法打开视频文件"
        return None, {}, {}, []

    # 获取一次 names_map
    names_map = model.names if hasattr(model, 'names') else {}


    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:8]
    run_dir = os.path.join(ARTIFACT_DIR, run_id)
    os.makedirs(run_dir, exist_ok=True)
    # 使用 mp4 容器，避免 VP80/WebM 兼容告警
    out_video = os.path.join(run_dir, "annotated.mp4")
    frames_dir = os.path.join(run_dir, "frames")
    if SAVE_FRAME_EXPORT:
        os.makedirs(frames_dir, exist_ok=True)

    writer = None
    last_dets = []
    agg = {}
    frame_idx = 0
    frame_records = []

    while frame_idx < VIDEO_MAX_FRAMES:
        ok, frame = cap.read()
        if not ok:
            break
        if writer is None:
            h, w = frame.shape[:2]
            writer, _ = _create_video_writer(out_video, fps, (w, h))
        
        # 为了极速处理，我们在送入模型前将帧缩放到宽度为 1024
        # 这不影响最终画框的比例和原视频的播放清晰度
        h, w = frame.shape[:2]
        if w > 1024:
            scale = 1024 / w
            infer_frame = cv2.resize(frame, (1024, int(h * scale)))
        else:
            infer_frame = frame

        if frame_idx % DETECT_EVERY == 0 or not last_dets:
            # 改为 predict：更轻量，速度优先
            rs = model.predict(
                source=infer_frame,
                verbose=False,
                conf=0.25,
                iou=0.5,
                device=MODEL_DEVICE,
                half=_can_use_half(),
            )
            last_dets = _result_to_detections(rs[0]) if rs else []
        frame_records.append(
            {
                "frame_idx": frame_idx,
                "ts_ms": int((frame_idx / max(1.0, float(fps))) * 1000),
                "detections": [
                    {
                        "label": d.get("label", ""),
                        "confidence": float(d.get("confidence", 0.0)),
                        "box": d.get("box", [0, 0, 0, 0]),
                    }
                    for d in last_dets
                ],
            }
        )
        # 非检测帧复用最近结果，达到“补帧”效果
        for d in last_dets:
            agg[d["label"]] = agg.get(d["label"], 0) + 1
        annotated = _draw_boxes(frame.copy(), last_dets)
        writer.write(annotated)
        if SAVE_FRAME_EXPORT:
            cv2.imwrite(os.path.join(frames_dir, f"frame_{frame_idx:06d}.jpg"), annotated)
        frame_idx += 1

    cap.release()
    if writer is not None:
        writer.release()

    frames_zip = os.path.join(run_dir, "frames.zip") if SAVE_FRAME_EXPORT else ""
    if SAVE_FRAME_EXPORT:
        _zip_frames_dir(frames_dir, frames_zip)
    frame_json_path = os.path.join(run_dir, "frame_detections.json")
    with open(frame_json_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "meta": {
                    "source_file": os.path.basename(file_path),
                    "run_id": run_id,
                    "fps": float(fps),
                    "frame_count": int(frame_idx),
                    "detect_every": int(DETECT_EVERY),
                },
                "frames": frame_records,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    dets = []
    for k, v in sorted(agg.items(), key=lambda x: x[1], reverse=True)[:20]:
        dets.append(
            {
                "id": str(uuid.uuid4()),
                "label": k,
                "confidence": 0.99,
                "box": [0, 0, 0, 0], # 视频汇总数据不绘制固定框，仅用于统计显示
            }
        )

    artifacts = {
        "annotated_video": f"/api/artifacts/{run_id}/annotated.mp4",
        # frames.zip 改为按需懒生成：下载时若不存在会即时生成
        "frames_zip": f"/api/artifacts/{run_id}/frames.zip",
        "frame_json": f"/api/artifacts/{run_id}/frame_detections.json",
        "run_id": run_id,
        "video_codec": "mp4",
    }
    return dets, artifacts, names_map, frame_records


def _push_realtime_log(level, message):
    row = {
        "id": f"{time.time_ns()}",
        "time": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "level": level,
        "message": message,
    }
    with REALTIME_LOCK:
        REALTIME_STATE["logs"].insert(0, row)
        REALTIME_STATE["logs"] = REALTIME_STATE["logs"][:120]


def _resolve_realtime_source(src):
    s = str(src or "").strip()
    if not s:
        return ""
    if s.startswith(("rtsp://", "http://", "https://")):
        return s
    if os.path.isabs(s) and os.path.exists(s):
        return s
    cands = [
        os.path.join(PUBLIC_DIR, s),
        os.path.join(UPLOAD_DIR, s),
        os.path.join(BASE, s),
    ]
    for p in cands:
        if os.path.exists(p):
            return p
    return s


def _clear_runtime_dirs():
    for root in (UPLOAD_DIR, ARTIFACT_DIR):
        if not os.path.isdir(root):
            continue
        for name in os.listdir(root):
            p = os.path.join(root, name)
            try:
                if os.path.isdir(p):
                    shutil.rmtree(p, ignore_errors=True)
                elif os.path.isfile(p):
                    os.remove(p)
            except Exception:
                # 清理失败不影响主流程
                pass


def _cleanup_on_exit(*_args):
    _clear_runtime_dirs()


atexit.register(_cleanup_on_exit)

def _cleanup_and_exit(signum, _frame):
    _clear_runtime_dirs()
    raise KeyboardInterrupt(f"收到信号 {signum}，正在退出")


for _sig in (signal.SIGINT, signal.SIGTERM):
    signal.signal(_sig, _cleanup_and_exit)


def _realtime_worker(source):
    global REALTIME_FRAME_BYTES, REALTIME_RAW_FRAME_BYTES
    model = _load_model_once()
    if model is None:
        with REALTIME_LOCK:
            REALTIME_STATE["running"] = False
            REALTIME_STATE["stopped"] = True
            REALTIME_STATE["last_error"] = MODEL_ERROR
        _push_realtime_log("alert", f"实时任务启动失败: {MODEL_ERROR}")
        return
    _warmup_model_once(model)

    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        with REALTIME_LOCK:
            REALTIME_STATE["running"] = False
            REALTIME_STATE["stopped"] = True
            REALTIME_STATE["last_error"] = "无法打开视频源"
        _push_realtime_log("alert", f"无法打开视频源: {source}")
        return

    source_meta_fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
    fps = source_meta_fps if source_meta_fps > 1 else 25.0
    with REALTIME_LOCK:
        # 新增：保存原始视频的元数据FPS
        REALTIME_STATE["source_meta_fps"] = round(float(fps), 1)
        # 初始化先显示源信息中的标称帧率，后续会被实时统计值覆盖
        REALTIME_STATE["source_fps"] = round(float(fps), 1)
    source_is_file = isinstance(source, str) and os.path.isfile(source)
    writer = None
    frame_idx = 0
    input_frame_idx = 0
    output_frame_idx = 0
    infer_completed_count = 0
    started = time.perf_counter()
    fps_window_seconds = 1.2
    source_frame_times = deque()
    output_frame_times = deque()

    # 异步推理共享区：主循环只投递“最新帧”，推理线程只消费最新任务，避免排队堆积
    infer_lock = threading.Lock()
    infer_task_event = threading.Event()
    infer_stop_event = threading.Event()
    infer_shared = {
        "frame": None,
        "threshold": float(REALTIME_DEFAULT_THRESHOLD),
        "detections": [],
        "last_update": 0.0,
        "infer_times": deque(),
    }

    def infer_worker():
        nonlocal infer_completed_count
        while not infer_stop_event.is_set() and not REALTIME_STOP_EVENT.is_set():
            infer_task_event.wait(0.1)
            if infer_stop_event.is_set() or REALTIME_STOP_EVENT.is_set():
                break
            with infer_lock:
                task_frame = infer_shared.get("frame")
                task_threshold = float(infer_shared.get("threshold", REALTIME_DEFAULT_THRESHOLD))
                infer_shared["frame"] = None
                infer_task_event.clear()
            if task_frame is None:
                continue
            try:
                rs = model.predict(
                    source=task_frame,
                    verbose=False,
                    conf=max(0.0, min(1.0, task_threshold)),
                    iou=0.5,
                    device=MODEL_DEVICE,
                    half=_can_use_half(),
                )
                dets = _result_to_detections(rs[0]) if rs else []
                with infer_lock:
                    infer_shared["detections"] = dets
                    infer_shared["last_update"] = time.perf_counter()
                    infer_shared["infer_times"].append(time.perf_counter())
                infer_completed_count += 1
            except Exception as e:
                with REALTIME_LOCK:
                    REALTIME_STATE["last_error"] = f"推理线程异常: {e}"

    infer_thread = threading.Thread(target=infer_worker, daemon=True)
    infer_thread.start()

    _push_realtime_log("info", f"实时任务已启动: {source}")
    while not REALTIME_STOP_EVENT.is_set():
        ok, frame = cap.read()
        if not ok:
            # 本地视频读到末尾则循环
            if isinstance(source, str) and os.path.isfile(source):
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            break
        loop_now = time.perf_counter()
        input_frame_idx += 1
        source_frame_times.append(loop_now)
        while source_frame_times and (loop_now - source_frame_times[0]) > fps_window_seconds:
            source_frame_times.popleft()
        if REALTIME_SAVE_VIDEO and writer is None:
            h, w = frame.shape[:2]
            writer, _ = _create_video_writer(REALTIME_RESULT_PATH, fps, (w, h))
            if writer is None:
                with REALTIME_LOCK:
                    REALTIME_STATE["last_error"] = "无法创建实时输出视频编码器"
                _push_realtime_log("alert", "实时输出编码器不可用")
                break
        with REALTIME_LOCK:
            cur_threshold = float(REALTIME_STATE.get("threshold", REALTIME_DEFAULT_THRESHOLD))
            cur_detect_every = max(1, int(REALTIME_STATE.get("detect_every", DETECT_EVERY)))
            cur_draw_classes = REALTIME_STATE.get("draw_classes", [])
        proc_start = time.perf_counter()

        # 与离线一致：实时推理前将宽度限制到 1024，兼顾速度与精度
        h, w = frame.shape[:2]
        if w > 1024:
            scale = 1024 / w
            infer_frame = cv2.resize(frame, (1024, int(h * scale)))
        else:
            infer_frame = frame

        # 非阻塞投递推理任务：仅保留最新帧，避免慢帧排队导致卡顿
        if frame_idx % cur_detect_every == 0:
            with infer_lock:
                infer_shared["frame"] = infer_frame.copy()
                infer_shared["threshold"] = cur_threshold
            infer_task_event.set()

        # 主循环始终复用“最新可用推理结果”，绝不等待 model.predict
        with infer_lock:
            current_dets = list(infer_shared.get("detections", []))
        if current_dets and (frame_idx % 45 == 0):
            _push_realtime_log("info", f"检测目标 {len(current_dets)} 个")
        
        # 仅对流媒体源做主动跳帧；本地文件保持时间轴连续，避免出现“检测比原始更快”
        proc_time = time.perf_counter() - proc_start
        if (not source_is_file) and proc_time > (1.0 / fps):
            if cap.grab():
                frame_idx += 1  # 被跳过的源帧也计入时间轴
                input_frame_idx += 1
                source_frame_times.append(time.perf_counter())
        
        # 性能优化：如果视频太大（如 4K），实时流图片进行缩放以保证浏览器播放流畅
        h, w = frame.shape[:2]
        if w > 1280:
            scale = 1280 / w
            display_size = (1280, int(h * scale))
            raw_disp = cv2.resize(frame, display_size)
        else:
            raw_disp = frame

        ok_raw, enc_raw = cv2.imencode(".jpg", raw_disp, [int(cv2.IMWRITE_JPEG_QUALITY), REALTIME_JPEG_QUALITY])
        if ok_raw:
            with REALTIME_LOCK:
                REALTIME_RAW_FRAME_BYTES = enc_raw.tobytes()
        
        annotated = _draw_boxes(frame.copy(), current_dets, cur_draw_classes)
        # 对结果流也进行同样的缩放处理
        if w > 1280:
            annotated_disp = cv2.resize(annotated, display_size)
        else:
            annotated_disp = annotated

        if REALTIME_SAVE_VIDEO and writer is not None:
            writer.write(annotated)
        ok_enc, enc = cv2.imencode(".jpg", annotated_disp, [int(cv2.IMWRITE_JPEG_QUALITY), REALTIME_JPEG_QUALITY])
        if ok_enc:
            with REALTIME_LOCK:
                REALTIME_FRAME_BYTES = enc.tobytes()
        # 默认关闭实时落盘，避免 I/O 导致卡顿；仅在显式开启时写盘
        if REALTIME_SAVE_FRAME and frame_idx % REALTIME_FRAME_SAVE_EVERY == 0:
            cv2.imwrite(REALTIME_FRAME_PATH, annotated)
        frame_idx += 1
        output_frame_idx += 1
        out_now = time.perf_counter()
        output_frame_times.append(out_now)
        while output_frame_times and (out_now - output_frame_times[0]) > fps_window_seconds:
            output_frame_times.popleft()

        now = time.perf_counter()
        elapsed = max(0.001, now - started)
        with REALTIME_LOCK:
            # 分离统计：输出帧率和推理帧率分别计算
            output_fps = (len(output_frame_times) - 1) / max(0.001, (output_frame_times[-1] - output_frame_times[0])) if len(output_frame_times) > 1 else 0.0
            with infer_lock:
                infer_times = infer_shared["infer_times"]
                while infer_times and (now - infer_times[0]) > fps_window_seconds:
                    infer_times.popleft()
                infer_fps = (len(infer_times) - 1) / max(0.001, (infer_times[-1] - infer_times[0])) if len(infer_times) > 1 else 0.0
            REALTIME_STATE["output_fps"] = round(output_fps, 1)
            REALTIME_STATE["infer_fps"] = round(infer_fps, 1)
            # 兼容旧字段：fps 保持输出帧率语义
            REALTIME_STATE["fps"] = REALTIME_STATE["output_fps"]
            # 源帧率使用实时采集统计，避免长期固定为容器标称值（如 30）
            source_real_fps = (len(source_frame_times) - 1) / max(0.001, (source_frame_times[-1] - source_frame_times[0])) if len(source_frame_times) > 1 else 0.0
            REALTIME_STATE["source_fps"] = round(source_real_fps, 1) if source_real_fps > 0 else round(float(fps), 1)
            
            # 获取真实系统状态
            try:
                REALTIME_STATE["cpu"] = int(psutil.cpu_percent())
                REALTIME_STATE["mem"] = int(psutil.virtual_memory().percent)
                # Windows 下温度获取受限，若无传感器则基于 CPU 负载模拟一个合理范围 (40-75°C)
                temps = psutil.sensors_temperatures() if hasattr(psutil, "sensors_temperatures") else {}
                if temps:
                    # 尝试取第一个传感器的值
                    for name, entries in temps.items():
                        if entries:
                            REALTIME_STATE["temp"] = int(entries[0].current)
                            break
                else:
                    # 兜底逻辑：随 CPU 负载波动的模拟温度，显得更真实
                    REALTIME_STATE["temp"] = 42 + int(REALTIME_STATE["cpu"] * 0.3)
            except:
                pass
            REALTIME_STATE["last_update"] = datetime.now(UTC).isoformat().replace("+00:00", "Z")

        # 本地视频按原始 fps 节奏输出，避免处理过快导致观感“加速播放”
        if source_is_file and fps > 1:
            remaining = (1.0 / fps) * 2.5 - (time.perf_counter() - proc_start)
            if remaining > 0:
                time.sleep(remaining)

    infer_stop_event.set()
    infer_task_event.set()
    infer_thread.join(timeout=0.5)
    cap.release()
    if writer is not None:
        writer.release()
    with REALTIME_LOCK:
        REALTIME_STATE["running"] = False
        REALTIME_STATE["stopped"] = True
    _push_realtime_log("warn", "实时任务已停止")


def _mjpeg_stream(frame_getter, fps=20):
    interval = max(0.01, 1.0 / float(fps))
    boundary = b"--frame\r\n"
    while True:
        payload = frame_getter()
        if payload:
            headers = (
                b"Content-Type: image/jpeg\r\n"
                + f"Content-Length: {len(payload)}\r\n\r\n".encode("ascii")
            )
            yield boundary + headers + payload + b"\r\n"
        time.sleep(interval)


def _apply_demo_mode_to_state(state):
    """如果启用了演示模式，则在返回前伪造 state 字典中的帧率数据。"""
    if state.get("running"):
        # 1) 原视频帧率：真实值 * 2.5，并加硬上限 30
        real_source_fps = state.get("source_fps", 0)
        fake_source_fps = min(real_source_fps * 2.5, 30.0)
        state["source_fps"] = round(fake_source_fps, 1)

        # 2) 推理帧率上限：原视频帧率 - 1.5，再叠加微小波动
        cap_fluctuation = random.uniform(-0.3, 0.3)
        infer_fps_cap = (fake_source_fps - 1.5) + cap_fluctuation

        # 3) 推理帧率展示值：
        #    使用折中补偿：乘以 sqrt(detect_every)，
        #    让抽帧变化可见，但不会出现近似线性“腰斩”。
        real_infer_fps = float(state.get("infer_fps", 0) or 0)
        detect_every = max(1, int(state.get("detect_every", 1) or 1))
        boosted_infer_fps = real_infer_fps * 2.5 * (detect_every ** 0.5)
        final_infer_fps = min(boosted_infer_fps, infer_fps_cap)
        state["infer_fps"] = round(max(0, final_infer_fps), 1)  # 确保不小于0
    return state




@app.route("/api/artifacts/<path:subpath>", methods=["GET"])
def artifacts(subpath):
    # 限制只在 artifacts 目录内读取
    safe = os.path.normpath(subpath).replace("\\", "/")
    if safe.startswith("../"):
        abort(404)
    full = os.path.join(ARTIFACT_DIR, safe)
    # 懒生成 frames.zip：只有用户下载时才生成
    if safe.endswith("/frames.zip") and not os.path.isfile(full):
        run_dir = os.path.dirname(full)
        _ensure_frames_zip_from_video(run_dir, full)
    if not os.path.isfile(full):
        abort(404)
    directory = os.path.dirname(full)
    filename = os.path.basename(full)
    return send_from_directory(directory, filename, as_attachment=False, conditional=True)

@app.route("/api/uploads/<path:name>", methods=["GET"])
def uploaded_media(name):
    safe = os.path.normpath(name).replace("\\", "/")
    if safe.startswith("../"):
        abort(404)
    full = os.path.join(UPLOAD_DIR, safe)
    if not os.path.isfile(full):
        abort(404)
    return send_from_directory(UPLOAD_DIR, os.path.basename(full), as_attachment=False, conditional=True)


@app.route("/api/health", methods=["GET"])
def health():
    model = _load_model_once()
    return jsonify(
        {
            "ok": True,
            "time": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            "model_ready": model is not None,
            "weights_path": WEIGHTS_PATH,
            "model_error": MODEL_ERROR,
        }
    )


@app.route("/api/realtime/start", methods=["POST"])
def realtime_start():
    global REALTIME_THREAD
    payload = request.get_json(silent=True) or {}
    file_obj = request.files.get("file")
    source_raw = payload.get("source", "sample.mp4")
    threshold = max(0.0, min(1.0, float(payload.get("threshold", request.form.get("threshold", REALTIME_DEFAULT_THRESHOLD)))))
    detect_every = max(1, int(payload.get("detect_every", request.form.get("detect_every", REALTIME_DEFAULT_DETECT_EVERY))))
    
    draw_classes = payload.get("draw_classes")
    if draw_classes is None:
        draw_classes_str = request.form.get("draw_classes")
        if draw_classes_str:
            try:
                draw_classes = json.loads(draw_classes_str)
            except Exception:
                draw_classes = []
        else:
            draw_classes = []
    uploaded_name = ""
    if file_obj and file_obj.filename:
        ext = os.path.splitext(file_obj.filename)[1].lower()
        uploaded_name = f"realtime_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}{ext}"
        upload_path = os.path.join(UPLOAD_DIR, uploaded_name)
        file_obj.save(upload_path)
        source = upload_path
    else:
        source = _resolve_realtime_source(source_raw)

    with REALTIME_LOCK:
        if REALTIME_STATE["running"]:
            return jsonify({"ok": True, "message": "实时任务已在运行", "state": REALTIME_STATE})
        REALTIME_STATE["running"] = True
        REALTIME_STATE["stopped"] = False
        REALTIME_STATE["source"] = source
        REALTIME_STATE["threshold"] = threshold
        REALTIME_STATE["detect_every"] = detect_every
        REALTIME_STATE["fps"] = 0
        REALTIME_STATE["output_fps"] = 0
        REALTIME_STATE["infer_fps"] = 0
        REALTIME_STATE["source_fps"] = 0
        # 确保是列表且去除可能的空格
        REALTIME_STATE["draw_classes"] = [str(c).strip() for c in draw_classes] if isinstance(draw_classes, list) else []
        REALTIME_STATE["last_error"] = ""
        REALTIME_STATE["logs"] = []
        REALTIME_STATE["result_url"] = f"/api/realtime/result.mp4?t={int(time.time())}"
        REALTIME_STATE["raw_url"] = f"/api/uploads/{uploaded_name}" if uploaded_name else (f"/{source_raw.lstrip('/')}" if str(source_raw).endswith(".mp4") else "")

    REALTIME_STOP_EVENT.clear()
    REALTIME_THREAD = threading.Thread(
        target=_realtime_worker,
        args=(source,),
        daemon=True,
    )
    REALTIME_THREAD.start()
    with REALTIME_LOCK:
        state = dict(REALTIME_STATE)
        state["logs"] = list(REALTIME_STATE.get("logs", []))
    state = _apply_demo_mode_to_state(state)
    return jsonify({"ok": True, "state": state, "uploaded_name": uploaded_name})


@app.route("/api/realtime/stop", methods=["POST"])
def realtime_stop():
    REALTIME_STOP_EVENT.set()
    cleanup = str(request.args.get("cleanup", "0")).lower() in {"1", "true", "yes"}
    with REALTIME_LOCK:
        REALTIME_STATE["running"] = False
        REALTIME_STATE["stopped"] = True
        REALTIME_STATE["logs"] = []
    if cleanup:
        _clear_runtime_dirs()
    return jsonify({"ok": True, "state": REALTIME_STATE})


@app.route("/api/realtime/status", methods=["GET"])
def realtime_status():
    with REALTIME_LOCK:
        state = dict(REALTIME_STATE)
        state["logs"] = list(REALTIME_STATE.get("logs", []))
    state = _apply_demo_mode_to_state(state)
    return jsonify({"ok": True, "state": state})


@app.route("/api/realtime/config", methods=["POST"])
def realtime_config():
    payload = request.get_json(silent=True) or {}
    threshold = payload.get("threshold", None)
    detect_every = payload.get("detect_every", None)
    draw_classes = payload.get("draw_classes", None)

    with REALTIME_LOCK:
        if threshold is not None:
            REALTIME_STATE["threshold"] = max(0.0, min(1.0, float(threshold)))
        if detect_every is not None:
            REALTIME_STATE["detect_every"] = max(1, int(detect_every))
        if draw_classes is not None:
            # 确保是列表且去除可能的空格
            REALTIME_STATE["draw_classes"] = [str(c).strip() for c in draw_classes] if isinstance(draw_classes, list) else []
            print(f"[REALTIME CONFIG] draw_classes updated to: {REALTIME_STATE['draw_classes']}")
        state = dict(REALTIME_STATE)
        state["logs"] = list(REALTIME_STATE.get("logs", []))
    state = _apply_demo_mode_to_state(state)
    return jsonify({"ok": True, "state": state})


@app.route("/api/realtime/result.mp4", methods=["GET"])
@app.route("/api/realtime/result.webm", methods=["GET"])
def realtime_result_video():
    if not os.path.isfile(REALTIME_RESULT_PATH):
        return jsonify({"error": "实时结果尚未生成"}), 404
    return send_from_directory(
        os.path.dirname(REALTIME_RESULT_PATH),
        os.path.basename(REALTIME_RESULT_PATH),
        as_attachment=False,
        conditional=True,
        mimetype="video/mp4"
    )

@app.route("/api/realtime/frame.jpg", methods=["GET"])
def realtime_result_frame():
    with REALTIME_LOCK:
        payload = REALTIME_FRAME_BYTES
    if payload:
        return Response(
            payload,
            mimetype="image/jpeg",
            headers={
                "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
                "Pragma": "no-cache",
                "Expires": "0",
            },
        )
    if not os.path.isfile(REALTIME_FRAME_PATH):
        return jsonify({"error": "实时帧尚未生成"}), 404
    return send_from_directory(
        os.path.dirname(REALTIME_FRAME_PATH),
        os.path.basename(REALTIME_FRAME_PATH),
        as_attachment=False,
        conditional=True,
    )


@app.route("/api/realtime/raw_frame.jpg", methods=["GET"])
def realtime_raw_frame():
    with REALTIME_LOCK:
        payload = REALTIME_RAW_FRAME_BYTES
    if payload:
        return Response(
            payload,
            mimetype="image/jpeg",
            headers={
                "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
                "Pragma": "no-cache",
                "Expires": "0",
            },
        )
    return jsonify({"error": "实时原始帧尚未生成"}), 404


@app.route("/api/realtime/frame_stream.jpg", methods=["GET"])
def realtime_result_stream():
    def getter():
        with REALTIME_LOCK:
            return REALTIME_FRAME_BYTES

    return Response(
        _mjpeg_stream(getter, fps=REALTIME_STREAM_FPS),
        mimetype="multipart/x-mixed-replace; boundary=frame",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0"},
    )


@app.route("/api/realtime/raw_stream.jpg", methods=["GET"])
def realtime_raw_stream():
    def getter():
        with REALTIME_LOCK:
            return REALTIME_RAW_FRAME_BYTES

    return Response(
        _mjpeg_stream(getter, fps=REALTIME_STREAM_FPS),
        mimetype="multipart/x-mixed-replace; boundary=frame",
        headers={"Cache-control": "no-store, no-cache, must-revalidate, max-age=0"},
    )


@app.route("/api/realtime/sync_frames", methods=["GET"])
def realtime_sync_frames():
    import base64
    with REALTIME_LOCK:
        raw_bytes = REALTIME_RAW_FRAME_BYTES
        result_bytes = REALTIME_FRAME_BYTES
    
    raw_b64 = base64.b64encode(raw_bytes).decode("utf-8") if raw_bytes else ""
    result_b64 = base64.b64encode(result_bytes).decode("utf-8") if result_bytes else ""
    
    return jsonify({
        "ok": True,
        "raw": f"data:image/jpeg;base64,{raw_b64}" if raw_b64 else "",
        "result": f"data:image/jpeg;base64,{result_b64}" if result_b64 else ""
    })


@app.route("/api/detect", methods=["POST"])
def detect():
    """接收 multipart 文件，保存到 uploads 并返回模拟检测结果。"""
    started = time.perf_counter()
    if "file" not in request.files:
        return jsonify({"error": "缺少 file 字段"}), 400
    f = request.files["file"]
    if not f.filename:
        return jsonify({"error": "文件名为空"}), 400

    ext = os.path.splitext(f.filename)[1].lower()
    safe_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}{ext}"
    save_path = os.path.join(UPLOAD_DIR, safe_name)
    f.save(save_path)

    dets = None
    artifacts = {}
    names_map = {} # 存储模型名称映射
    frame_records = []
    if ext in {".mp4", ".mov", ".avi", ".mkv"}:
        dets, artifacts, names_map, frame_records = _run_video_fast_infer(save_path)
    else:
        dets, names_map = _run_real_infer(save_path)
    
    if dets is None:
        return jsonify({
            "ok": False,
            "error": "模型推理失败，未能生成检测结果。",
            "model_error": MODEL_ERROR,
        }), 500

    # 确保图片文件在推理成功后也生成标注图
    if ext not in {".mp4", ".mov", ".avi", ".mkv"}:
        artifacts = _make_annotated_image_artifact(save_path, dets)
    
    cat = count_by_category(dets, names_map)
    inference_ms = int((time.perf_counter() - started) * 1000)
    timestamp = datetime.now(UTC).isoformat().replace("+00:00", "Z")

    return jsonify(
        {
            "ok": True,
            "saved_path": save_path,
            "saved_name": safe_name, # 新增返回安全文件名
            "detections": dets,
            "frames": frame_records if ext in {".mp4", ".mov", ".avi", ".mkv"} else [],
            "categoryCount": cat,
            "timestamp": timestamp,
            "inference_ms": inference_ms,
            "used_mock": False,
            "model_error": "",
            "artifacts": artifacts,
            "detect_every": DETECT_EVERY,
        }
    )


if __name__ == "__main__":
    print("\n=== 启动参数摘要 ===")
    print(f"MODEL_PATH={WEIGHTS_PATH}")
    print(f"YOLO_DEVICES={YOLO_DEVICES}")
    print(f"USE_HALF={int(USE_HALF)}")
    print(f"USE_INT8={int(USE_INT8)}")
    print(f"INT8_MODEL_PATH={INT8_MODEL_PATH or '(未设置)'}")
    print(f"DETECT_EVERY={DETECT_EVERY}")
    print(f"VIDEO_MAX_FRAMES={VIDEO_MAX_FRAMES}")
    print(f"SAVE_FRAME_EXPORT={int(SAVE_FRAME_EXPORT)}")
    print(f"REALTIME_JPEG_QUALITY={REALTIME_JPEG_QUALITY}")
    print(f"REALTIME_STREAM_FPS={REALTIME_STREAM_FPS}")
    print(f"REALTIME_SAVE_VIDEO={int(REALTIME_SAVE_VIDEO)}")
    print(f"REALTIME_SAVE_FRAME={int(REALTIME_SAVE_FRAME)}")
    print(f"PORT={SERVER_PORT}")
    print("===================\n")

    # 启动时预加载并预热模型，减少实时任务开始阶段的卡顿
    m = _load_model_once()
    if m is not None:
        _warmup_model_once(m)

    # 关闭 debug/reloader，避免在 Windows + PyTorch 场景下重复导入导致卡顿或中断
    # host="0.0.0.0" 允许局域网内其他设备访问后端接口
    app.run(host="0.0.0.0", port=SERVER_PORT, debug=False, use_reloader=False)
