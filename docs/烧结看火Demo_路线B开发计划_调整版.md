---
title: 烧结看火Demo_路线B开发计划_调整版
---
# 烧结看火系统 · Demo路线B开发计划（调整版）

> **平台环境**：Ubuntu 24.04 LTS
> **开发周期**：2周（10个工作日）
> **调整说明**：用户视频素材待到位，采用"框架优先"策略——先完成全部工程代码并用 Mock 推理跑通演示链路，视频到位后无缝切换真实模型，工程与数据准备并行推进。

---

## 一、整体技术栈

| 层次 | 技术选型 | 说明 |
|------|---------|------|
| 操作系统 | Ubuntu 24.04 LTS | 开发与演示环境统一 |
| 后端推理服务 | Python 3.12 + FastAPI | 轻量、异步、自带 Swagger |
| 视频处理 | OpenCV 4.x | 读取 MP4 视频帧，图像预处理 |
| 推理框架 | ONNX Runtime（CPU 模式） | 无需 GPU，轻量部署 |
| Mock 推理 | HSV 颜色阈值规则 | 视频未到位时占位，接口与真实模型完全兼容 |
| 模型基座 | EfficientNet-B0（预训练） | 5 分类，迁移学习微调，视频到位后训练 |
| 实时推送 | WebSocket（FastAPI 原生） | 后端推理结果实时推到前端 |
| 前端框架 | Vue 3 + Vite | 开发快，热更新友好 |
| 图表组件 | ECharts 5 | 历史趋势图、仪表盘 |
| 进程管理 | tmux | 演示环境稳定运行 |
| 容器化（可选） | Docker + Docker Compose | 如需客户现场演示打包 |

---

## 二、调整后的工期总览

```
         Week 1                              Week 2
Mon      Tue      Wed      Thu      Fri  |  Mon      Tue      Wed      Thu      Fri
Day1     Day2     Day3     Day4     Day5 |  Day6     Day7     Day8     Day9     Day10
─────────────────────────────────────── | ──────────────────────────────────────────
[后端]   [后端]   [前端]   [前端]   [联] |  [模型]   [模型]   [模型]   [替换]   [打磨]
[骨架]   [完善]   [框架]   [组件]   [调] |  [数据]   [训练]   [导出]   [验证]   [演练]
                                         |
◄──── 阶段一：工程框架（Day1~5）────────► ◄──── 阶段二：模型接入（Day6~10）────────►
      视频未到位期间，Mock 推理全程可用         视频到位后并行，完成后一行切换
```

### 关键设计：Mock ↔ 真实模型一键切换

`backend/config.py` 中维护一个开关：

```python
# backend/config.py

# ── 推理模式 ──────────────────────────────────────────
# "mock"  : 使用 HSV 颜色阈值规则，无需视频素材和模型文件
# "onnx"  : 使用训练好的 ONNX 模型，需要 models/ 目录下有文件
INFERENCE_MODE = "mock"

# ── 模型路径（INFERENCE_MODE = "onnx" 时生效）──────────
ONNX_MODEL_PATH = "models/ignition_efficientnet.onnx"

# ── 分析帧率 ──────────────────────────────────────────
ANALYSIS_FPS = 2.0          # 每秒推理帧数
CONFIRM_FRAMES = 3          # 连续几帧异常才触发告警
JPEG_QUALITY = 80           # WebSocket 传输帧压缩质量

# ── 端口 ─────────────────────────────────────────────
BACKEND_PORT = 8000
FRONTEND_PORT = 5173
```

> 视频和模型就绪后，只需将 `INFERENCE_MODE = "mock"` 改为 `"onnx"`，重启后端即可，前端和其余后端代码**零改动**。

---

## 三、项目目录结构

```
sintering-demo/
├── CLAUDE.md                    ← AI 协作规范
├── start_demo.sh                ← 一键启动脚本
├── docker-compose.yml           ← 可选：容器化部署
├── .gitignore
│
├── backend/
│   ├── config.py                ← 全局配置（含 Mock/ONNX 切换开关）
│   ├── main.py                  ← FastAPI 主入口 + WebSocket 端点
│   ├── video_processor.py       ← OpenCV 视频循环读取（支持纯色占位帧）
│   ├── model_inference.py       ← 推理封装（Mock 与 ONNX 统一接口）
│   ├── alert_engine.py          ← 连续 N 帧确认告警引擎
│   ├── data_recorder.py         ← SQLite 结果记录
│   ├── models/                  ← .onnx 模型文件（视频到位后生成，不提交 Git）
│   ├── videos/                  ← 演示 MP4 素材（视频到位后放入，不提交 Git）
│   ├── dataset/                 ← 训练数据集（不提交 Git）
│   ├── training/
│   │   ├── prepare_dataset.py   ← 从视频抽帧构建数据集
│   │   ├── train_efficientnet.py← EfficientNet 迁移学习训练
│   │   └── export_onnx.py       ← 导出 ONNX + 推理速度验证
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── App.vue
    │   ├── main.js
    │   ├── components/
    │   │   ├── VideoPanel.vue        ← 摄像头画面区
    │   │   ├── DetectionResult.vue   ← 识别结果卡片
    │   │   ├── AlertLog.vue          ← 告警日志
    │   │   └── TrendChart.vue        ← 历史趋势图（ECharts）
    │   ├── stores/
    │   │   └── detection.js          ← Pinia 状态管理
    │   └── utils/
    │       └── websocket.js          ← WebSocket 连接封装
    ├── package.json
    └── vite.config.js
```

---

## 四、环境准备（Day 0，提前完成）

### 4.1 系统基础依赖

```bash
sudo apt update && sudo apt upgrade -y

sudo apt install -y \
  git curl wget vim tmux \
  build-essential pkg-config \
  python3.12 python3.12-venv python3.12-dev python3-pip \
  libopencv-dev ffmpeg \
  nodejs npm

# 验证版本
python3.12 --version    # 3.12.x
node --version          # v20.x+
ffmpeg -version         # 用于后续视频处理
```

### 4.2 Python 虚拟环境

```bash
mkdir -p ~/sintering-demo && cd ~/sintering-demo

python3.12 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install \
  fastapi==0.111.0 \
  uvicorn[standard]==0.30.1 \
  websockets==12.0 \
  opencv-python-headless==4.10.0.82 \
  onnxruntime==1.18.0 \
  numpy==1.26.4 \
  Pillow==10.3.0 \
  torch==2.3.1 \
  torchvision==0.18.1 \
  timm==1.0.3 \
  scikit-learn==1.5.0 \
  matplotlib==3.9.0 \
  python-multipart \
  pydantic==2.7.0

pip freeze > backend/requirements.txt
```

### 4.3 Node.js 前端环境

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
source ~/.bashrc
nvm install 20 && nvm use 20
npm install -g pnpm
```

---

## 五、阶段一：工程框架开发（Day 1~5）

> **目标**：视频和模型均未到位的情况下，跑通完整演示链路。
> Mock 推理模块用 HSV 颜色规则模拟各等级输出，接口与真实 ONNX 完全一致。

---

### Day 1 — 后端骨架

**目标**：后端五个核心模块全部到位，后端服务可启动，Swagger 可访问。

#### 1.1 config.py

```python
# backend/config.py
"""全局配置。修改此文件中的 INFERENCE_MODE 即可切换 Mock / 真实推理。"""

# ── 推理模式 ──────────────────────────────────────────────────────
# "mock" : HSV 颜色阈值规则，无需视频和模型文件，框架阶段使用
# "onnx" : 训练好的 ONNX 模型，需 models/ 目录下有 .onnx 文件
INFERENCE_MODE = "mock"

ONNX_MODEL_PATH  = "models/ignition_efficientnet.onnx"
NUM_CLASSES      = 4
ANALYSIS_FPS     = 2.0
CONFIRM_FRAMES   = 3
JPEG_QUALITY     = 80
BACKEND_PORT     = 8000
FRONTEND_PORT    = 5173
DB_PATH          = "demo.db"
LOG_PATH         = "demo.log"
VIDEO_DIR        = "videos"
```

#### 1.2 model_inference.py（含 Mock 与 ONNX 双实现）

```python
# backend/model_inference.py
"""推理封装模块。MockClassifier 与 OnnxClassifier 对外接口完全相同。
通过 config.INFERENCE_MODE 决定加载哪一个。"""

import logging
import time
from dataclasses import dataclass

import cv2
import numpy as np

import config

log = logging.getLogger(__name__)

# ── 等级元数据 ────────────────────────────────────────────────────
LABELS = {
    0: {"code": "L1", "name": "正常点火", "color": "#22c55e", "alarm": False},
    1: {"code": "L2", "name": "点火偏弱", "color": "#f59e0b", "alarm": False},
    2: {"code": "L3", "name": "欠点火",   "color": "#ef4444", "alarm": True},
    3: {"code": "L4", "name": "偏点火",   "color": "#dc2626", "alarm": True},
}

MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD  = np.array([0.229, 0.224, 0.225], dtype=np.float32)


@dataclass
class InferenceResult:
    level_code: str
    level_name: str
    confidence: float
    color:      str
    alarm:      bool
    timestamp:  float
    raw_probs:  list[float]


def _make_result(idx: int, probs: list[float]) -> InferenceResult:
    meta = LABELS[idx]
    return InferenceResult(
        level_code = meta["code"],
        level_name = meta["name"],
        confidence = float(probs[idx]),
        color      = meta["color"],
        alarm      = meta["alarm"],
        timestamp  = time.time(),
        raw_probs  = [round(float(p), 4) for p in probs],
    )


# ── Mock 推理（HSV 颜色阈值） ─────────────────────────────────────
class MockClassifier:
    """基于 HSV 颜色阈值的规则推理，用于框架验证阶段。
    接口与 OnnxClassifier 完全相同，可无缝替换。"""

    def __init__(self) -> None:
        log.info("[推理] 已加载 MockClassifier（HSV 规则模式）")

    def predict(self, frame: np.ndarray) -> InferenceResult:
        if frame is None:
            return _make_result(0, [0.95, 0.03, 0.01, 0.01])

        hsv   = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        # 橙红色火焰区域：H 0~30，S/V 较高
        mask  = cv2.inRange(hsv, (0, 80, 80), (30, 255, 255))
        ratio = float(mask.sum()) / float(mask.size * 255)

        if ratio > 0.30:
            idx, probs = 0, [0.92, 0.05, 0.02, 0.01]   # L1 正常
        elif ratio > 0.15:
            idx, probs = 1, [0.08, 0.82, 0.07, 0.03]   # L2 偏弱
        elif ratio > 0.05:
            idx, probs = 2, [0.02, 0.06, 0.85, 0.07]   # L3 欠点火
        else:
            idx, probs = 3, [0.01, 0.03, 0.09, 0.87]   # L4 偏点火

        return _make_result(idx, probs)


# ── ONNX 真实推理 ─────────────────────────────────────────────────
class OnnxClassifier:
    """使用训练好的 ONNX 模型进行推理。视频和模型就绪后启用。"""

    def __init__(self, model_path: str) -> None:
        import onnxruntime as ort
        self.sess       = ort.InferenceSession(
            model_path, providers=["CPUExecutionProvider"]
        )
        self.input_name = self.sess.get_inputs()[0].name
        log.info("[推理] 已加载 OnnxClassifier: %s", model_path)

    def predict(self, frame: np.ndarray) -> InferenceResult:
        if frame is None:
            return _make_result(0, [0.95, 0.03, 0.01, 0.01])
        inp    = self._preprocess(frame)
        logits = self.sess.run(None, {self.input_name: inp})[0][0]
        probs  = self._softmax(logits).tolist()
        idx    = int(np.argmax(probs))
        return _make_result(idx, probs)

    def _preprocess(self, frame: np.ndarray) -> np.ndarray:
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, (224, 224))
        img = img.astype(np.float32) / 255.0
        img = (img - MEAN) / STD
        return img.transpose(2, 0, 1)[np.newaxis]

    @staticmethod
    def _softmax(x: np.ndarray) -> np.ndarray:
        e = np.exp(x - x.max())
        return e / e.sum()


# ── 工厂函数（根据 config 选择实现） ─────────────────────────────
def load_classifier():
    """根据 config.INFERENCE_MODE 返回对应的分类器实例。"""
    if config.INFERENCE_MODE == "onnx":
        return OnnxClassifier(config.ONNX_MODEL_PATH)
    log.warning("[推理] 使用 Mock 模式，仅用于框架验证，不代表真实识别效果")
    return MockClassifier()
```

#### 1.3 video_processor.py

```python
# backend/video_processor.py
"""视频循环读取模块。
- 视频未到位时：生成纯色占位帧（灰色），让 WebSocket 链路可正常运行
- 视频到位后：循环播放对应 MP4，无需修改本模块
"""

import logging
import threading
import time
from pathlib import Path

import cv2
import numpy as np

import config

log = logging.getLogger(__name__)

# 占位帧：深灰色背景 + 中央白色提示文字
def _make_placeholder_frame(text: str = "等待视频素材") -> np.ndarray:
    frame = np.full((480, 640, 3), 60, dtype=np.uint8)
    cv2.putText(
        frame, text,
        (int(640 * 0.18), 240),
        cv2.FONT_HERSHEY_SIMPLEX, 1.0,
        (200, 200, 200), 2, cv2.LINE_AA,
    )
    return frame


class VideoLoopProcessor:
    """循环播放演示视频，模拟摄像头实时输入。"""

    VALID_SCENARIOS = ("normal", "weak", "under", "uneven")

    def __init__(self) -> None:
        self._video_dir      = Path(config.VIDEO_DIR)
        self._interval       = 1.0 / config.ANALYSIS_FPS
        self._scenario       = "normal"
        self._cap: cv2.VideoCapture | None = None
        self._frame: np.ndarray | None     = None
        self._lock           = threading.Lock()
        self._running        = False

    # ── 公开接口 ──────────────────────────────────────────────────

    def set_scenario(self, scenario: str) -> bool:
        """切换演示场景，返回是否切换成功。"""
        if scenario not in self.VALID_SCENARIOS:
            log.warning("[视频] 未知场景: %s", scenario)
            return False
        video_path = self._video_dir / f"{scenario}.mp4"
        with self._lock:
            self._scenario = scenario
            if self._cap:
                self._cap.release()
                self._cap = None
            if video_path.exists():
                self._cap = cv2.VideoCapture(str(video_path))
                log.info("[视频] 切换到: %s", video_path)
            else:
                log.warning("[视频] 文件不存在，使用占位帧: %s", video_path)
        return True

    def get_frame(self) -> np.ndarray | None:
        with self._lock:
            return self._frame.copy() if self._frame is not None else None

    def start(self) -> None:
        self._running = True
        t = threading.Thread(target=self._read_loop, daemon=True, name="video-loop")
        t.start()
        log.info("[视频] 读帧线程已启动")

    def stop(self) -> None:
        self._running = False

    # ── 内部循环 ──────────────────────────────────────────────────

    def _read_loop(self) -> None:
        while self._running:
            with self._lock:
                frame = self._read_one_frame()
            if frame is not None:
                self._frame = frame
            time.sleep(self._interval)

    def _read_one_frame(self) -> np.ndarray | None:
        """读取一帧；视频文件不存在时返回占位帧。"""
        video_path = self._video_dir / f"{self._scenario}.mp4"

        # 视频文件不存在 → 返回占位帧
        if not video_path.exists():
            return _make_placeholder_frame(f"等待 {self._scenario}.mp4")

        # 初始化或重新打开 cap
        if self._cap is None:
            self._cap = cv2.VideoCapture(str(video_path))

        ret, frame = self._cap.read()
        if not ret:
            # 播完一遍，循环
            self._cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self._cap.read()

        return frame if ret else _make_placeholder_frame("视频读取失败")
```

#### 1.4 alert_engine.py

```python
# backend/alert_engine.py
"""告警规则引擎：连续 N 帧检测到异常才触发，防止单帧误报。"""

import logging
from collections import deque

import config

log = logging.getLogger(__name__)


class AlertEngine:
    def __init__(self) -> None:
        self._confirm = config.CONFIRM_FRAMES
        self._history: deque[bool] = deque(maxlen=self._confirm)

    def update(self, is_alarm: bool) -> bool:
        """更新一帧状态，返回本帧是否触发告警。"""
        self._history.append(is_alarm)
        triggered = (
            len(self._history) == self._confirm
            and all(self._history)
        )
        if triggered:
            log.warning("[告警] 连续 %d 帧异常，告警触发", self._confirm)
        return triggered
```

#### 1.5 data_recorder.py

```python
# backend/data_recorder.py
"""推理结果记录模块，使用 SQLite 存储，零运维，Demo 够用。"""

import logging
import sqlite3
from typing import Any

import config
from model_inference import InferenceResult

log = logging.getLogger(__name__)


class DataRecorder:
    def __init__(self) -> None:
        self._db = config.DB_PATH

    def init_db(self) -> None:
        with sqlite3.connect(self._db) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS detections (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts         REAL    NOT NULL,
                    level_code TEXT    NOT NULL,
                    level_name TEXT    NOT NULL,
                    confidence REAL    NOT NULL,
                    alarm      INTEGER NOT NULL DEFAULT 0,
                    mode       TEXT    NOT NULL DEFAULT 'mock'
                )
            """)
        log.info("[数据库] 初始化完成: %s", self._db)

    def insert(self, result: InferenceResult, alarm: bool) -> None:
        with sqlite3.connect(self._db) as conn:
            conn.execute(
                "INSERT INTO detections"
                "(ts, level_code, level_name, confidence, alarm, mode) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (result.timestamp, result.level_code, result.level_name,
                 result.confidence, int(alarm), config.INFERENCE_MODE),
            )

    def query_recent(self, limit: int = 60) -> list[dict[str, Any]]:
        with sqlite3.connect(self._db) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM detections ORDER BY ts DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    def stats_today(self) -> dict[str, Any]:
        with sqlite3.connect(self._db) as conn:
            row = conn.execute("""
                SELECT
                    COUNT(*)                          AS total,
                    SUM(alarm)                        AS alarms,
                    MIN(ts)                           AS first_ts,
                    MAX(ts)                           AS last_ts
                FROM detections
                WHERE ts > strftime('%s', 'now', 'start of day')
            """).fetchone()
        return dict(row) if row else {}
```

#### 1.6 main.py

```python
# backend/main.py
"""FastAPI 主入口。提供 WebSocket 推理推送 + REST 场景切换接口。"""

import asyncio
import base64
import json
import logging
import logging.config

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
video_proc  = VideoLoopProcessor()
classifier  = load_classifier()
alert_eng   = AlertEngine()
recorder    = DataRecorder()


@app.on_event("startup")
async def startup() -> None:
    recorder.init_db()
    video_proc.start()
    log.info("[启动] 推理模式: %s | 分析帧率: %.1f fps", config.INFERENCE_MODE, config.ANALYSIS_FPS)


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
            frame = video_proc.get_frame()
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
                "frame":       frame_b64,
                "level_code":  result.level_code,
                "level_name":  result.level_name,
                "confidence":  round(result.confidence * 100, 1),
                "color":       result.color,
                "alarm":       alarm,
                "probs": {
                    "L1": result.raw_probs[0],
                    "L2": result.raw_probs[1],
                    "L3": result.raw_probs[2],
                    "L4": result.raw_probs[3],
                },
                "timestamp":   result.timestamp,
                "mode":        config.INFERENCE_MODE,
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
```

**Day 1 交付物与验证**：

```bash
cd ~/sintering-demo/backend
source ../.venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 验证：浏览器打开 http://localhost:8000/docs
# 验证：健康检查
curl http://localhost:8000/api/health
# 期望输出: {"status":"ok","mode":"mock"}
```

---

### Day 2 — 后端完善与测试

**目标**：WebSocket 推理链路端到端跑通，所有 REST 接口可用，补全 `.gitignore`。

#### 2.1 端到端链路验证

```bash
# 安装 wscat（WebSocket 命令行客户端）
npm install -g wscat

# 连接 WebSocket，观察是否持续收到 JSON
wscat -c ws://localhost:8000/ws/detection

# 期望：每 500ms 收到一条，level_code 在 L1~L4 之间
# Mock 模式下对占位帧的识别结果固定偏向 L1（灰色帧无橙红区域）

# 切换场景（测试 REST 接口）
curl -X POST http://localhost:8000/api/scenario \
  -H "Content-Type: application/json" \
  -d '{"scenario": "under"}'

# 查询历史
curl "http://localhost:8000/api/history?limit=10"
```

#### 2.2 .gitignore

```gitignore
# Python
.venv/
__pycache__/
*.pyc
*.pyo

# 大文件（不入库）
backend/models/
backend/videos/
backend/dataset/
backend/demo.db
backend/demo.log

# 前端构建
frontend/dist/
frontend/node_modules/

# 系统
.DS_Store
*.swp
```

#### 2.3 Mock 模式下的场景模拟增强

视频未到位时，可通过场景名在占位帧上叠加不同的 HSV 偏置，让 Mock 推理结果更有区分度。在 `video_processor.py` 的 `_make_placeholder_frame` 中针对不同场景生成不同颜色的占位帧：

```python
SCENARIO_COLORS = {
    "normal": (30,  140, 60),   # 偏橙，Mock 推理倾向 L1
    "weak":   (20,  100, 50),   # 淡橙，Mock 推理倾向 L2
    "under":  (100, 100, 50),   # 蓝灰，Mock 推理倾向 L3
    "uneven": (80,  60,  40),   # 深灰，Mock 推理倾向 L4
}
```

这样在视频到位之前，切换场景按钮就已经能触发不同等级的识别结果和告警，前端演示链路完全可用。

**Day 2 交付物**：
- [ ] WebSocket 持续推送，`mode: "mock"` 字段可见
- [ ] 切换场景 REST 接口响应正确
- [ ] `.gitignore` 已提交
- [ ] 首次 `git commit`：`feat(backend): 完成后端骨架，Mock 推理可用`

---

### Day 3 — 前端框架搭建

**目标**：Vue 3 项目初始化，三栏布局完成，WebSocket store 接入。

```bash
cd ~/sintering-demo
pnpm create vue@latest frontend
# 选项：TypeScript → No，Router → No，Pinia → Yes，Vitest → No

cd frontend
pnpm add echarts axios
pnpm dev
```

#### 3.1 vite.config.js（配置代理，解决跨域）

```javascript
// frontend/vite.config.js
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': { target: 'http://localhost:8000', changeOrigin: true },
    },
  },
})
```

#### 3.2 stores/detection.js

```javascript
// frontend/src/stores/detection.js
import { defineStore } from 'pinia'
import { ref, reactive } from 'vue'

export const useDetectionStore = defineStore('detection', () => {
  const connected  = ref(false)
  const frameB64   = ref('')
  const levelCode  = ref('--')
  const levelName  = ref('等待中')
  const confidence = ref(0)
  const color      = ref('#6b7280')
  const alarm      = ref(false)
  const mode       = ref('mock')         // "mock" | "onnx"
  const probs      = reactive({ L1: 0, L2: 0, L3: 0, L4: 0 })
  const alarmLog   = ref([])
  const trendData  = ref([])

  function setConnected(v) { connected.value = v }

  function updateDetection(data) {
    frameB64.value   = data.frame
    levelCode.value  = data.level_code
    levelName.value  = data.level_name
    confidence.value = data.confidence
    color.value      = data.color
    alarm.value      = data.alarm
    mode.value       = data.mode
    Object.assign(probs, data.probs)

    // 趋势数据（保留最近 60 条）
    trendData.value.push({
      time:  new Date(data.timestamp * 1000).toLocaleTimeString(),
      level: ['L1', 'L2', 'L3', 'L4'].indexOf(data.level_code) + 1,
      conf:  data.confidence,
    })
    if (trendData.value.length > 60) trendData.value.shift()

    // 告警日志
    if (data.alarm) {
      alarmLog.value.unshift({
        time:  new Date(data.timestamp * 1000).toLocaleTimeString(),
        level: data.level_code,
        name:  data.level_name,
        conf:  data.confidence,
      })
      if (alarmLog.value.length > 50) alarmLog.value.pop()
    }
  }

  return {
    connected, frameB64, levelCode, levelName,
    confidence, color, alarm, mode, probs,
    alarmLog, trendData,
    setConnected, updateDetection,
  }
})
```

#### 3.3 utils/websocket.js

```javascript
// frontend/src/utils/websocket.js
import { useDetectionStore } from '@/stores/detection'

let ws = null
let reconnectTimer = null

export function connectWS() {
  const store = useDetectionStore()
  const url   = `ws://${location.hostname}:8000/ws/detection`

  ws = new WebSocket(url)

  ws.onopen = () => {
    store.setConnected(true)
    if (reconnectTimer) { clearTimeout(reconnectTimer); reconnectTimer = null }
    console.log('[WS] 已连接')
  }
  ws.onmessage = (evt) => {
    store.updateDetection(JSON.parse(evt.data))
  }
  ws.onclose = () => {
    store.setConnected(false)
    console.warn('[WS] 断开，5s 后重连')
    reconnectTimer = setTimeout(connectWS, 5000)
  }
  ws.onerror = (err) => console.error('[WS] 错误:', err)
}

export async function switchScenario(scenario) {
  await fetch(`/api/scenario`, {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify({ scenario }),
  })
}
```

**Day 3 交付物**：
- [ ] `pnpm dev` 页面可访问，三栏布局骨架呈现
- [ ] WebSocket 建立后状态指示灯变绿
- [ ] store 中 `levelCode` 随后端推送实时更新

---

### Day 4 — 前端组件开发

**目标**：四个子组件全部实现，Mock 数据下视觉效果完整。

#### 组件开发优先级

1. `VideoPanel.vue` — 画面显示 + 场景切换按钮
2. `DetectionResult.vue` — 等级卡片 + 置信度 + 各级概率条
3. `AlertLog.vue` — 告警日志列表 + 告警横幅
4. `TrendChart.vue` — ECharts 历史趋势折线图

#### App.vue 布局结构

```vue
<!-- frontend/src/App.vue -->
<template>
  <div class="app" :class="{ alarming: store.alarm }">

    <!-- 顶部：告警横幅（alarm 时出现） -->
    <div v-if="store.alarm" class="alarm-banner">
      ⚠ 告警：{{ store.levelName }} — 请立即检查点火状态
    </div>

    <!-- 顶部：导航栏 -->
    <header class="header">
      <span class="logo">河北天柱 · 烧结看火智能监控</span>
      <span class="status-dot" :class="store.connected ? 'online' : 'offline'">
        {{ store.connected ? '在线 · 推理中' : '连接中...' }}
      </span>
      <!-- Mock 模式提示 -->
      <span v-if="store.mode === 'mock'" class="mock-badge">Mock 模式</span>
    </header>

    <!-- 主区：三栏 -->
    <main class="main-grid">
      <VideoPanel />
      <DetectionResult />
      <AlertLog />
    </main>

    <!-- 场景切换 -->
    <div class="scenario-bar">
      <span>场景切换：</span>
      <button v-for="s in scenarios" :key="s.key"
              :class="{ active: currentScenario === s.key }"
              @click="onSwitch(s.key)">
        {{ s.label }}
      </button>
    </div>

    <!-- 趋势图 -->
    <TrendChart />

  </div>
</template>
```

#### 告警 CSS 动画（全局）

```css
/* 告警横幅闪烁 */
@keyframes alarm-flash {
  0%, 100% { background: #ef4444; }
  50%       { background: #dc2626; }
}
.alarm-banner {
  animation: alarm-flash 1s ease-in-out infinite;
  color: #fff;
  text-align: center;
  padding: 10px;
  font-weight: 600;
  letter-spacing: 0.05em;
}

/* 识别结果卡片告警边框 */
.alarming .detection-card {
  border: 2px solid #ef4444;
  box-shadow: 0 0 12px rgba(239, 68, 68, 0.3);
}
```

**Day 4 交付物**：
- [ ] 四个组件全部渲染正常
- [ ] 切换场景按钮触发 REST 调用，画面标注变化
- [ ] 告警横幅在 L3/L4 场景下（连续 3 帧后）出现

---

### Day 5 — 全链路联调 + 第一阶段封板

**目标**：Mock 模式下完整演示链路稳定运行，作为阶段一的交付封板点。

#### 联调检查清单

- [ ] WebSocket 连接建立，指示灯显示"在线 · 推理中"
- [ ] 每 500ms 刷新一帧，`Mock 模式` 标签可见
- [ ] 切换到"欠点火"场景，连续 3 帧后告警横幅出现
- [ ] 切换回"正常"，告警消除
- [ ] 历史趋势图随时间动态增长
- [ ] `/api/history` 返回数据与前端趋势图一致
- [ ] 浏览器刷新后 WebSocket 自动重连

#### 封板操作

```bash
# 构建前端产物
cd frontend && pnpm build

# 打标签
git add -A
git commit -m "feat: 阶段一封板 — Mock 推理完整链路可用"
git tag v0.1.0-mock
git push && git push --tags
```

---

## 六、阶段二：模型训练与接入（Day 6~10）

> **触发条件**：用户视频素材已到位，放入 `backend/videos/` 目录。
> 此阶段与客户沟通可并行，视频到位后立即启动，不影响阶段一的演示。

---

### Day 6 — 数据集构建

**目标**：从视频抽帧，构建训练集，每类 ≥ 30 张。

```bash
# 检查视频素材
ls -lh backend/videos/
# 期望：normal.mp4  weak.mp4  under.mp4  uneven.mp4（各 ≥ 30 秒）

# 若只有图片，先用 ffmpeg 合成视频
ffmpeg -framerate 2 -pattern_type glob -i 'images/normal/*.jpg' \
  -c:v libx264 -pix_fmt yuv420p backend/videos/normal.mp4
```

```python
# backend/training/prepare_dataset.py
import cv2, os, random

def extract_frames(video_path, label, output_dir, max_frames=60):
    """从视频均匀抽帧，构建训练样本。"""
    os.makedirs(f"{output_dir}/{label}", exist_ok=True)
    cap   = cv2.VideoCapture(video_path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total == 0:
        print(f"[警告] 视频无有效帧: {video_path}")
        return

    indices  = sorted(random.sample(range(total), min(max_frames, total)))
    saved    = 0
    frame_idx = 0

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        if frame_idx in indices:
            h, w = frame.shape[:2]
            # 裁剪中心 ROI（根据实际摄像头位置调整边距）
            roi = frame[int(h*0.1):int(h*0.9), int(w*0.1):int(w*0.9)]
            cv2.imwrite(f"{output_dir}/{label}/frame_{saved:04d}.jpg", roi)
            saved += 1
        frame_idx += 1

    cap.release()
    print(f"[{label}] 抽取 {saved} 帧 → {output_dir}/{label}/")

if __name__ == "__main__":
    scenarios = {
        "L1_normal": "backend/videos/normal.mp4",
        "L2_weak":   "backend/videos/weak.mp4",
        "L3_under":  "backend/videos/under.mp4",
        "L4_uneven": "backend/videos/uneven.mp4",
    }
    for label, video in scenarios.items():
        extract_frames(video, label, "backend/dataset/train")

    print("\n── 数据集统计 ──")
    for d in sorted(os.listdir("backend/dataset/train")):
        n = len(os.listdir(f"backend/dataset/train/{d}"))
        status = "✓" if n >= 30 else f"✗ 不足30张（当前{n}张）"
        print(f"  {d}: {n} 张  {status}")
```

**Day 6 交付物**：
- [ ] 每类 ≥ 30 张图片，数据集统计输出无警告
- [ ] 数据集目录结构符合 `ImageFolder` 格式（`dataset/train/<label>/`）

---

### Day 7 — 模型训练

**目标**：完成 EfficientNet-B0 迁移学习，验证集准确率 ≥ 75%。

```python
# backend/training/train_efficientnet.py
import torch
import torchvision.transforms as T
from torchvision.datasets import ImageFolder
from torch.utils.data import DataLoader, random_split
import timm, os

DATA_DIR    = "backend/dataset/train"
MODEL_NAME  = "efficientnet_b0"
NUM_CLASSES = 4
EPOCHS      = 30
BATCH_SIZE  = 16
LR          = 1e-4
SAVE_PATH   = "backend/models/ignition_best.pth"

os.makedirs("backend/models", exist_ok=True)

train_tf = T.Compose([
    T.Resize((224, 224)),
    T.RandomHorizontalFlip(),
    T.ColorJitter(brightness=0.35, contrast=0.35, saturation=0.25),
    T.RandomRotation(10),
    T.GaussianBlur(3, sigma=(0.1, 1.5)),   # 模拟烟尘遮挡
    T.ToTensor(),
    T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])
val_tf = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

full_ds = ImageFolder(DATA_DIR)
n_val   = max(int(len(full_ds) * 0.2), NUM_CLASSES)
n_train = len(full_ds) - n_val
train_ds, val_ds = random_split(full_ds, [n_train, n_val])
train_ds.dataset.transform = train_tf
val_ds.dataset.transform   = val_tf

train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True,  num_workers=4)
val_loader   = DataLoader(val_ds,   batch_size=BATCH_SIZE, shuffle=False, num_workers=4)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"设备: {device} | 训练集: {n_train} | 验证集: {n_val}")

model = timm.create_model(MODEL_NAME, pretrained=True, num_classes=NUM_CLASSES)
# 冻结前 3/4 参数，只微调后段和分类头
params = list(model.parameters())
for p in params[:int(len(params) * 0.75)]:
    p.requires_grad = False

model     = model.to(device)
optimizer = torch.optim.Adam(
    filter(lambda p: p.requires_grad, model.parameters()), lr=LR
)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)
criterion = torch.nn.CrossEntropyLoss()

best_val_acc = 0.0
for epoch in range(EPOCHS):
    model.train()
    loss_sum, correct, total = 0.0, 0, 0
    for imgs, labels in train_loader:
        imgs, labels = imgs.to(device), labels.to(device)
        optimizer.zero_grad()
        out  = model(imgs)
        loss = criterion(out, labels)
        loss.backward()
        optimizer.step()
        loss_sum += loss.item()
        correct  += (out.argmax(1) == labels).sum().item()
        total    += labels.size(0)

    model.eval()
    val_correct, val_total = 0, 0
    with torch.no_grad():
        for imgs, labels in val_loader:
            imgs, labels = imgs.to(device), labels.to(device)
            val_correct += (model(imgs).argmax(1) == labels).sum().item()
            val_total   += labels.size(0)

    val_acc = val_correct / val_total
    print(f"Epoch {epoch+1:02d}/{EPOCHS} | "
          f"Loss {loss_sum/len(train_loader):.4f} | "
          f"Train {correct/total:.3f} | Val {val_acc:.3f}")

    if val_acc > best_val_acc:
        best_val_acc = val_acc
        torch.save(model.state_dict(), SAVE_PATH)
        print(f"  → 保存最优模型 (val={val_acc:.3f})")

    scheduler.step()

print(f"\n训练完成，最优验证准确率: {best_val_acc:.3f}")
if best_val_acc < 0.75:
    print("⚠ 准确率不达标，建议：1) 补充样本 2) 启用 HSV 规则兜底")
```

**Day 7 交付物**：
- [ ] `backend/models/ignition_best.pth` 生成
- [ ] 终端输出最优验证准确率 ≥ 75%（L3/L4 召回率 ≥ 80%）
- [ ] 训练曲线截图存档

---

### Day 8 — 导出 ONNX + 推理验证

**目标**：导出 ONNX 模型，验证推理速度，准备切换。

```python
# backend/training/export_onnx.py
import torch, timm, time, os
import numpy as np
import onnxruntime as ort

NUM_CLASSES = 4
PTH_PATH    = "backend/models/ignition_best.pth"
ONNX_PATH   = "backend/models/ignition_efficientnet.onnx"

model = timm.create_model("efficientnet_b0", pretrained=False, num_classes=NUM_CLASSES)
model.load_state_dict(torch.load(PTH_PATH, map_location="cpu"))
model.eval()

dummy = torch.randn(1, 3, 224, 224)
torch.onnx.export(
    model, dummy, ONNX_PATH,
    input_names=["input"], output_names=["output"],
    dynamic_axes={"input": {0: "batch"}},
    opset_version=17,
)
print(f"ONNX 导出完成: {ONNX_PATH}  ({os.path.getsize(ONNX_PATH)/1024/1024:.1f} MB)")

# 推理速度验证
sess = ort.InferenceSession(ONNX_PATH, providers=["CPUExecutionProvider"])
inp  = np.random.randn(1, 3, 224, 224).astype(np.float32)
for _ in range(5):    # 预热
    sess.run(None, {"input": inp})

N  = 50
t0 = time.perf_counter()
for _ in range(N):
    sess.run(None, {"input": inp})
avg_ms = (time.perf_counter() - t0) / N * 1000
print(f"CPU 推理延迟（均值/{N}次）: {avg_ms:.1f} ms")
print(f"状态: {'✓ 达标' if avg_ms < 500 else '✗ 超过500ms，建议换 MobileNetV3'}")
```

**Day 8 交付物**：
- [ ] `backend/models/ignition_efficientnet.onnx` 生成
- [ ] CPU 推理延迟 < 500ms
- [ ] ONNX 推理结果与 PyTorch 结果一致性验证通过

---

### Day 9 — 切换真实模型 + 验证

**目标**：一行配置切换到真实推理，全链路回归验证。

```bash
# 编辑 backend/config.py，修改这一行：
# INFERENCE_MODE = "mock"
# 改为：
# INFERENCE_MODE = "onnx"

# 重启后端
cd backend && uvicorn main:app --host 0.0.0.0 --port 8000

# 验证推理模式已切换
curl http://localhost:8000/api/health
# 期望: {"status":"ok","mode":"onnx"}

# 观察 WebSocket 消息，mode 字段应变为 "onnx"
wscat -c ws://localhost:8000/ws/detection
```

**回归检查清单**：
- [ ] `mode` 字段为 `"onnx"`，前端 Mock 标签消失
- [ ] 切换到"欠点火"场景，L3/L4 识别率符合预期
- [ ] 告警触发时间 ≤ 30 秒（连续 3 帧 × 0.5s 间隔 = 1.5s，考虑视频切换延迟）
- [ ] 推理日志无 ERROR，延迟 < 500ms

---

### Day 10 — 整体打磨 + 演示演练

**目标**：Demo 可在客户现场稳定运行 15 分钟无中断。

#### 一键启动脚本

```bash
#!/bin/bash
# start_demo.sh

set -e
echo "=============================="
echo " 烧结看火 Demo 启动"
echo "=============================="

cd "$(dirname "$0")"

# 检查虚拟环境
if [ ! -d ".venv" ]; then
  echo "[错误] 未找到 .venv，请先执行环境准备步骤"
  exit 1
fi

# 检查模型（onnx 模式下必须存在）
MODE=$(grep 'INFERENCE_MODE' backend/config.py | grep -o '"[^"]*"' | tr -d '"')
echo "推理模式: $MODE"
if [ "$MODE" = "onnx" ] && [ ! -f "backend/models/ignition_efficientnet.onnx" ]; then
  echo "[警告] ONNX 模型文件不存在，自动回退到 Mock 模式"
  sed -i 's/INFERENCE_MODE = "onnx"/INFERENCE_MODE = "mock"/' backend/config.py
fi

# 启动后端
tmux new-session -d -s sintering 2>/dev/null || true
tmux send-keys -t sintering \
  "source .venv/bin/activate && cd backend && uvicorn main:app --host 0.0.0.0 --port 8000" Enter

sleep 3

# 启动前端预览
tmux split-window -t sintering -h
tmux send-keys -t sintering \
  "cd frontend && pnpm preview --host --port 5173" Enter

IP=$(hostname -I | awk '{print $1}')
echo ""
echo "后端 Swagger : http://${IP}:8000/docs"
echo "演示地址     : http://${IP}:5173"
echo ""
echo "日志查看: tmux attach -t sintering"
echo "停止演示: tmux kill-session -t sintering"
```

#### 演示脚本（给演示人员）

| 时间 | 操作 | 要点 |
|-----|------|------|
| 0:00 | 打开演示页面 | "系统正在实时识别点火画面，当前 L1 正常" |
| 1:00 | 点击"点火偏弱" | "点火强度下降，系统识别到 L2 偏弱" |
| 2:30 | 点击"欠点火" | "大面积欠点火，系统连续检测后自动告警" |
| 3:30 | 指向告警横幅 | "告警同步记录，可推送到工业互联网平台" |
| 4:30 | 展示趋势图 | "所有识别结果持续留存，支持历史追溯" |
| 5:30 | 点击"正常点火" | "异常处理后，系统恢复正常监控状态" |

---

## 七、关键里程碑

| 里程碑 | 计划日期 | 交付内容 | 视频依赖 |
|--------|---------|---------|---------|
| M1 后端骨架 | Day 1 末 | 后端可启动，Swagger 可访问 | 无 |
| M2 Mock 链路 | Day 2 末 | WebSocket 推理推送可用 | 无 |
| M3 前端完成 | Day 4 末 | Dashboard 完整，告警可触发 | 无 |
| **M4 阶段一封板** | **Day 5 末** | **Mock 模式完整演示可用** | **无** |
| M5 数据集就绪 | Day 6 末 | 每类 ≥ 30 张，格式正确 | **需要** |
| M6 模型训练完成 | Day 7 末 | 验证集准确率 ≥ 75% | **需要** |
| M7 ONNX 导出 | Day 8 末 | 推理延迟 < 500ms | **需要** |
| M8 真实模型接入 | Day 9 末 | 一行切换，全链路回归通过 | **需要** |
| **M9 Demo 验收** | **Day 10** | **完整演示 15 分钟稳定** | **需要** |

> **关键缓冲**：若视频素材在 Day 3 前到位，M5~M9 可与阶段一并行推进，总工期不变。
> 若 Day 5 后仍未到位，M4（Mock 模式）已可完整演示，不影响客户沟通节奏。

---

## 八、风险与应对

| 风险 | 概率 | 影响 | 应对 |
|-----|------|------|------|
| 视频素材迟迟未到位 | 中 | 低 | Mock 模式已可完整演示，不阻塞客户沟通 |
| 样本量不足，准确率 < 75% | 中 | 中 | 启用 HSV 规则兜底；演示视频选取典型场景中心帧 |
| CPU 推理 > 500ms | 低 | 低 | 降级为 MobileNetV3；2fps 分析帧率有充足余量 |
| 客户现场网络隔离 | 低 | 中 | Docker Compose 打包为离线镜像，或 localhost 本地访问 |
| 视频切换后画面闪烁 | 低 | 低 | 切换新视频前保留旧视频最后一帧作过渡 |

---

## 九、验收标准

### 阶段一（Day 5，Mock 模式）

- [ ] 后端服务稳定运行，WebSocket 持续推送，无崩溃
- [ ] 前端页面布局完整，所有组件正常渲染
- [ ] 场景切换功能正常，切换后识别结果随之变化
- [ ] 告警在 L3/L4 场景连续 3 帧后触发，横幅正常显示
- [ ] 历史趋势图动态更新，告警日志正常追加

### 阶段二（Day 10，真实模型）

- [ ] `mode` 字段显示 `"onnx"`，前端 Mock 标签不可见
- [ ] 综合识别准确率 ≥ 90%（在演示视频集上）
- [ ] L3/L4 漏报率 ≤ 5%
- [ ] 异常告警响应时间 ≤ 30 秒
- [ ] 系统连续运行 15 分钟无中断

---

*开发人员：算法工程师 × 1 + 前端工程师 × 1*
*视频素材到位后请立即通知算法工程师启动 Day 6，争取与阶段一并行推进*
*最后更新：2026-03-20*
