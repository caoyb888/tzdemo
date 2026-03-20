# backend/main.py
"""FastAPI 主入口。提供 WebSocket 推理推送 + REST 场景切换接口。"""

import asyncio
import base64
import json
import logging

import cv2
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import config
from alert_engine    import AlertEngine
from data_recorder   import DataRecorder
from model_inference import load_classifier
from video_processor import VideoLoopProcessor

# ── 日志配置 ───────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(config.LOG_PATH, encoding="utf-8"),
    ],
)
log = logging.getLogger(__name__)

# ── FastAPI 应用 ───────────────────────────────────────────────────
app = FastAPI(title="烧结看火 Demo 后端", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

# ── 全局单例 ───────────────────────────────────────────────────────
video_proc = VideoLoopProcessor()
classifier = load_classifier()
alert_eng  = AlertEngine()
recorder   = DataRecorder()


@app.on_event("startup")
async def startup() -> None:
    recorder.init_db()
    video_proc.start()
    log.info(
        "[启动] 推理模式: %s | 分析帧率: %.1f fps",
        config.INFERENCE_MODE, config.ANALYSIS_FPS,
    )


@app.on_event("shutdown")
async def shutdown() -> None:
    video_proc.stop()


# ── WebSocket：推理结果实时推送 ────────────────────────────────────
@app.websocket("/ws/detection")
async def detection_ws(ws: WebSocket) -> None:
    await ws.accept()
    log.info("[WS] 客户端已连接: %s", ws.client)
    try:
        while True:
            frame  = video_proc.get_frame()
            result = classifier.predict(frame)
            alarm  = alert_eng.update(result.alarm)
            recorder.insert(result, alarm)

            # 帧编码为 JPEG base64
            if frame is not None:
                _, buf = cv2.imencode(
                    ".jpg", frame,
                    [cv2.IMWRITE_JPEG_QUALITY, config.JPEG_QUALITY],
                )
                frame_b64 = base64.b64encode(buf).decode()
            else:
                frame_b64 = ""

            payload = {
                "frame":      frame_b64,
                "level_code": result.level_code,
                "level_name": result.level_name,
                "confidence": round(result.confidence * 100, 1),
                "color":      result.color,
                "alarm":      alarm,
                "probs": {
                    "L1": result.raw_probs[0],
                    "L2": result.raw_probs[1],
                    "L3": result.raw_probs[2],
                    "L4": result.raw_probs[3],
                },
                "timestamp":  result.timestamp,
                "mode":       config.INFERENCE_MODE,
            }
            await ws.send_text(json.dumps(payload))
            await asyncio.sleep(1.0 / config.ANALYSIS_FPS)

    except WebSocketDisconnect:
        log.info("[WS] 客户端断开: %s", ws.client)


# ── REST：切换演示场景 ─────────────────────────────────────────────
class ScenarioReq(BaseModel):
    scenario: str   # normal / weak / under / uneven


@app.post("/api/scenario")
async def switch_scenario(req: ScenarioReq):
    ok = video_proc.set_scenario(req.scenario)
    return {"ok": ok, "scenario": req.scenario}


# ── REST：历史数据查询 ─────────────────────────────────────────────
@app.get("/api/history")
async def get_history(limit: int = 60):
    return recorder.query_recent(limit)


# ── REST：今日统计 ─────────────────────────────────────────────────
@app.get("/api/stats")
async def get_stats():
    return recorder.stats_today()


# ── REST：健康检查 ─────────────────────────────────────────────────
@app.get("/api/health")
async def health():
    return {"status": "ok", "mode": config.INFERENCE_MODE}
