# 烧结看火系统 · Demo路线B开发计划

> **平台环境**：Ubuntu 24.04 LTS
> **开发周期**：2周（10个工作日）
> **目标**：轻量算法后端 + 可交互Web Dashboard，具备真实推理能力

---

## 一、整体技术栈

| 层次 | 技术选型 | 说明 |
|------|---------|------|
| 操作系统 | Ubuntu 24.04 LTS | 开发与演示环境统一 |
| 后端推理服务 | Python 3.12 + FastAPI | 轻量、异步、自带Swagger |
| 视频处理 | OpenCV 4.x | 读取MP4视频帧，图像预处理 |
| 推理框架 | ONNX Runtime（CPU模式） | 无需GPU，轻量部署 |
| 模型基座 | EfficientNet-B0（预训练） | 5分类，迁移学习微调 |
| 实时推送 | WebSocket（FastAPI原生） | 后端推理结果实时推到前端 |
| 前端框架 | Vue 3 + Vite | 开发快，热更新友好 |
| 图表组件 | ECharts 5 | 历史趋势图、仪表盘 |
| 进程管理 | Systemd / tmux | 演示环境稳定运行 |
| 容器化（可选） | Docker + Docker Compose | 如需客户现场演示打包 |

---

## 二、环境准备（Day 0，提前完成）

### 2.1 系统基础依赖

```bash
sudo apt update && sudo apt upgrade -y

# 基础工具
sudo apt install -y \
  git curl wget vim tmux \
  build-essential pkg-config \
  python3.12 python3.12-venv python3.12-dev python3-pip \
  libopencv-dev ffmpeg \
  nodejs npm

# 验证版本
python3.12 --version   # 3.12.x
node --version         # v20.x+
npm --version
```

### 2.2 Python虚拟环境

```bash
# 创建项目目录
mkdir -p ~/sintering-demo && cd ~/sintering-demo

# 创建虚拟环境
python3.12 -m venv .venv
source .venv/bin/activate

# 安装核心依赖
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

# 导出依赖锁文件
pip freeze > requirements.txt
```

### 2.3 Node.js前端环境

```bash
# 使用nvm管理Node版本（推荐）
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
source ~/.bashrc
nvm install 20
nvm use 20

# 全局工具
npm install -g pnpm
```

---

## 三、项目目录结构

```
sintering-demo/
├── backend/                    # Python后端
│   ├── main.py                 # FastAPI主入口，WebSocket端点
│   ├── video_processor.py      # OpenCV视频帧读取与预处理
│   ├── model_inference.py      # ONNX Runtime推理封装
│   ├── alert_engine.py         # 告警规则引擎（连续N帧确认）
│   ├── data_recorder.py        # 推理结果记录（SQLite）
│   ├── models/                 # 模型文件目录
│   │   └── ignition_efficientnet.onnx
│   ├── videos/                 # 演示视频素材
│   │   ├── normal.mp4          # L1正常点火
│   │   ├── weak.mp4            # L2偏弱
│   │   ├── under.mp4           # L3欠点火
│   │   └── uneven.mp4          # L4偏点火
│   ├── training/               # 模型训练脚本（离线执行）
│   │   ├── prepare_dataset.py
│   │   ├── train_efficientnet.py
│   │   └── export_onnx.py
│   └── requirements.txt
│
├── frontend/                   # Vue3前端
│   ├── src/
│   │   ├── App.vue
│   │   ├── main.js
│   │   ├── components/
│   │   │   ├── VideoPanel.vue       # 摄像头画面区
│   │   │   ├── DetectionResult.vue  # 识别结果卡片
│   │   │   ├── AlertLog.vue         # 告警日志
│   │   │   └── TrendChart.vue       # 历史趋势图
│   │   ├── stores/
│   │   │   └── detection.js         # Pinia状态管理
│   │   └── utils/
│   │       └── websocket.js         # WebSocket连接封装
│   ├── package.json
│   └── vite.config.js
│
├── docker-compose.yml          # 可选：容器化部署
└── README.md
```

---

## 四、工期计划（2周 · 10个工作日）

```
Week 1  Mon     Tue     Wed     Thu     Fri
        Day1    Day2    Day3    Day4    Day5
        [环境]  [数据]  [模型]  [模型]  [后端]
        [素材]  [标注]  [训练]  [导出]  [API]

Week 2  Mon     Tue     Wed     Thu     Fri
        Day6    Day7    Day8    Day9    Day10
        [前端]  [前端]  [联调]  [告警]  [打磨]
        [框架]  [组件]  [WebSocket][优化] [演练]
```

### Day 1 — 环境搭建 + 素材准备

**目标**：开发环境就绪，原始素材到位

```bash
# 完成2.1~2.3所有环境配置

# 视频素材处理：将现场图片/视频转为标准MP4
# 若只有图片，用ffmpeg合成视频
ffmpeg -framerate 2 -pattern_type glob -i 'images/normal/*.jpg' \
  -c:v libx264 -pix_fmt yuv420p videos/normal.mp4

# 检查视频可读
python3 -c "
import cv2
cap = cv2.VideoCapture('backend/videos/normal.mp4')
print('帧数:', cap.get(cv2.CAP_PROP_FRAME_COUNT))
print('分辨率:', cap.get(3), 'x', cap.get(4))
"
```

**交付物**：
- 环境验证截图
- 至少4个演示视频（对应L1/L2/L3/L4场景），每段30秒以上

---

### Day 2 — 数据标注 + 数据集构建

**目标**：构建可供训练的小样本数据集

每种场景至少准备 **30~50张标注图片**（从视频抽帧）：

```python
# training/prepare_dataset.py
import cv2, os, random

def extract_frames(video_path, label, output_dir, max_frames=50):
    """从视频抽取帧，构建训练样本"""
    os.makedirs(f"{output_dir}/{label}", exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    # 均匀抽帧
    indices = sorted(random.sample(range(total), min(max_frames, total)))
    saved = 0
    frame_idx = 0
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        if frame_idx in indices:
            # 裁剪ROI区域（根据实际摄像头位置调整）
            h, w = frame.shape[:2]
            roi = frame[int(h*0.1):int(h*0.9), int(w*0.1):int(w*0.9)]
            cv2.imwrite(f"{output_dir}/{label}/frame_{saved:04d}.jpg", roi)
            saved += 1
        frame_idx += 1
    
    cap.release()
    print(f"[{label}] 抽取 {saved} 帧完成")

if __name__ == "__main__":
    scenarios = {
        "L1_normal": "videos/normal.mp4",
        "L2_weak":   "videos/weak.mp4",
        "L3_under":  "videos/under.mp4",
        "L4_uneven": "videos/uneven.mp4",
    }
    for label, video in scenarios.items():
        extract_frames(video, label, "dataset/train")

    print("\n数据集统计:")
    for d in os.listdir("dataset/train"):
        count = len(os.listdir(f"dataset/train/{d}"))
        print(f"  {d}: {count} 张")
```

**数据增强策略**（在训练脚本中实现）：
- 随机亮度/对比度调整（模拟不同班次光照）
- 随机裁剪和翻转
- 高斯噪声（模拟烟尘遮挡）

**交付物**：
- 数据集目录，每类 ≥ 30 张
- 数据集统计报告

---

### Day 3~4 — 模型训练 + 导出ONNX

**Day 3 目标**：完成EfficientNet微调训练

```python
# training/train_efficientnet.py
import torch
import torchvision.transforms as T
from torchvision.datasets import ImageFolder
from torch.utils.data import DataLoader, random_split
import timm

# ---- 配置 ----
DATA_DIR   = "dataset/train"
MODEL_NAME = "efficientnet_b0"
NUM_CLASSES = 4          # L1/L2/L3/L4（L5熄火样本若不足可与L3合并）
EPOCHS     = 30
BATCH_SIZE = 16
LR         = 1e-4
SAVE_PATH  = "models/ignition_best.pth"

# ---- 数据增强 ----
train_tf = T.Compose([
    T.Resize((224, 224)),
    T.RandomHorizontalFlip(),
    T.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.2),
    T.RandomRotation(10),
    T.ToTensor(),
    T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])
val_tf = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

# ---- 数据集 ----
full_ds = ImageFolder(DATA_DIR)
n_val   = max(int(len(full_ds) * 0.2), NUM_CLASSES)
n_train = len(full_ds) - n_val
train_ds, val_ds = random_split(full_ds, [n_train, n_val])
train_ds.dataset.transform = train_tf
val_ds.dataset.transform   = val_tf

train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True, num_workers=4)
val_loader   = DataLoader(val_ds,   batch_size=BATCH_SIZE, shuffle=False, num_workers=4)

# ---- 模型（迁移学习：冻结backbone，只训练head）----
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"使用设备: {device}")

model = timm.create_model(MODEL_NAME, pretrained=True, num_classes=NUM_CLASSES)
# 冻结前3/4层，只微调后段
params = list(model.parameters())
for p in params[:int(len(params)*0.75)]:
    p.requires_grad = False

model = model.to(device)

optimizer = torch.optim.Adam(
    filter(lambda p: p.requires_grad, model.parameters()), lr=LR
)
scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)
criterion = torch.nn.CrossEntropyLoss()

# ---- 训练循环 ----
best_val_acc = 0.0
for epoch in range(EPOCHS):
    model.train()
    train_loss, correct, total = 0, 0, 0
    for imgs, labels in train_loader:
        imgs, labels = imgs.to(device), labels.to(device)
        optimizer.zero_grad()
        out = model(imgs)
        loss = criterion(out, labels)
        loss.backward()
        optimizer.step()
        train_loss += loss.item()
        correct += (out.argmax(1) == labels).sum().item()
        total   += labels.size(0)
    
    # 验证
    model.eval()
    val_correct, val_total = 0, 0
    with torch.no_grad():
        for imgs, labels in val_loader:
            imgs, labels = imgs.to(device), labels.to(device)
            out = model(imgs)
            val_correct += (out.argmax(1) == labels).sum().item()
            val_total   += labels.size(0)
    
    train_acc = correct / total
    val_acc   = val_correct / val_total
    print(f"Epoch {epoch+1:02d}/{EPOCHS} | "
          f"Loss: {train_loss/len(train_loader):.4f} | "
          f"Train Acc: {train_acc:.3f} | Val Acc: {val_acc:.3f}")
    
    if val_acc > best_val_acc:
        best_val_acc = val_acc
        torch.save(model.state_dict(), SAVE_PATH)
        print(f"  -> 保存最优模型 (val_acc={val_acc:.3f})")
    
    scheduler.step()

print(f"\n训练完成，最优验证准确率: {best_val_acc:.3f}")
```

**Day 4 目标**：导出ONNX，验证推理速度

```python
# training/export_onnx.py
import torch, timm, time
import numpy as np
import onnxruntime as ort

NUM_CLASSES = 4
PTH_PATH   = "models/ignition_best.pth"
ONNX_PATH  = "models/ignition_efficientnet.onnx"

# 加载PyTorch模型
model = timm.create_model("efficientnet_b0", pretrained=False, num_classes=NUM_CLASSES)
model.load_state_dict(torch.load(PTH_PATH, map_location="cpu"))
model.eval()

# 导出ONNX
dummy = torch.randn(1, 3, 224, 224)
torch.onnx.export(
    model, dummy, ONNX_PATH,
    input_names=["input"], output_names=["output"],
    dynamic_axes={"input": {0: "batch"}},
    opset_version=17,
)
print(f"ONNX模型已导出: {ONNX_PATH}")

# 验证推理速度
sess = ort.InferenceSession(ONNX_PATH, providers=["CPUExecutionProvider"])
inp  = np.random.randn(1, 3, 224, 224).astype(np.float32)

# 预热
for _ in range(5):
    sess.run(None, {"input": inp})

# 计时
N = 50
t0 = time.perf_counter()
for _ in range(N):
    sess.run(None, {"input": inp})
avg_ms = (time.perf_counter() - t0) / N * 1000
print(f"CPU推理延迟（均值）: {avg_ms:.1f} ms / 帧")
print("目标: < 500ms（2fps分析帧率下可接受）")
```

**交付物**：
- `models/ignition_efficientnet.onnx`
- 训练日志（精确率/召回率/混淆矩阵截图）
- 推理速度测试报告

---

### Day 5 — 后端API开发

**目标**：FastAPI服务上线，WebSocket推理结果实时推送

```python
# backend/model_inference.py
import cv2
import numpy as np
import onnxruntime as ort
from dataclasses import dataclass
from typing import Optional
import time

LABELS = {
    0: {"code": "L1", "name": "正常点火",  "color": "#22c55e", "alarm": False},
    1: {"code": "L2", "name": "点火偏弱",  "color": "#f59e0b", "alarm": False},
    2: {"code": "L3", "name": "欠点火",    "color": "#ef4444", "alarm": True},
    3: {"code": "L4", "name": "偏点火",    "color": "#dc2626", "alarm": True},
}

MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD  = np.array([0.229, 0.224, 0.225], dtype=np.float32)

@dataclass
class InferenceResult:
    level_code:  str
    level_name:  str
    confidence:  float
    color:       str
    alarm:       bool
    timestamp:   float
    raw_probs:   list

class IgnitionClassifier:
    def __init__(self, model_path: str):
        self.sess = ort.InferenceSession(
            model_path, providers=["CPUExecutionProvider"]
        )
        self.input_name = self.sess.get_inputs()[0].name
        print(f"[模型] 加载成功: {model_path}")

    def preprocess(self, frame: np.ndarray) -> np.ndarray:
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, (224, 224))
        img = img.astype(np.float32) / 255.0
        img = (img - MEAN) / STD
        return img.transpose(2, 0, 1)[np.newaxis]  # NCHW

    def predict(self, frame: np.ndarray) -> InferenceResult:
        inp   = self.preprocess(frame)
        logits = self.sess.run(None, {self.input_name: inp})[0][0]
        probs  = self._softmax(logits)
        idx    = int(np.argmax(probs))
        meta   = LABELS[idx]
        return InferenceResult(
            level_code = meta["code"],
            level_name = meta["name"],
            confidence = float(probs[idx]),
            color      = meta["color"],
            alarm      = meta["alarm"],
            timestamp  = time.time(),
            raw_probs  = [round(float(p), 4) for p in probs],
        )

    @staticmethod
    def _softmax(x: np.ndarray) -> np.ndarray:
        e = np.exp(x - x.max())
        return e / e.sum()
```

```python
# backend/video_processor.py
import cv2, time, threading, asyncio
from pathlib import Path

class VideoLoopProcessor:
    """循环播放演示视频，模拟摄像头实时输入"""

    def __init__(self, video_dir: str, fps: float = 2.0):
        self.video_dir   = Path(video_dir)
        self.fps         = fps
        self.interval    = 1.0 / fps
        self._current_video = "normal.mp4"
        self._cap        = None
        self._frame      = None
        self._lock       = threading.Lock()
        self._running    = False

    def set_scenario(self, scenario: str):
        """切换演示场景（normal / weak / under / uneven）"""
        video_file = self.video_dir / f"{scenario}.mp4"
        if video_file.exists():
            with self._lock:
                self._current_video = f"{scenario}.mp4"
                if self._cap:
                    self._cap.release()
                self._cap = cv2.VideoCapture(str(video_file))
            print(f"[视频] 切换到: {scenario}.mp4")

    def _read_loop(self):
        while self._running:
            with self._lock:
                if self._cap is None:
                    self._cap = cv2.VideoCapture(
                        str(self.video_dir / self._current_video)
                    )
                ret, frame = self._cap.read()
                if not ret:            # 视频播完，循环
                    self._cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    ret, frame = self._cap.read()
                if ret:
                    self._frame = frame
            time.sleep(self.interval)

    def start(self):
        self._running = True
        t = threading.Thread(target=self._read_loop, daemon=True)
        t.start()

    def stop(self):
        self._running = False

    def get_frame(self):
        return self._frame.copy() if self._frame is not None else None
```

```python
# backend/main.py
import asyncio, json, base64, time
import cv2
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from video_processor import VideoLoopProcessor
from model_inference  import IgnitionClassifier
from alert_engine     import AlertEngine
from data_recorder    import DataRecorder

app = FastAPI(title="烧结看火Demo后端", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

# ---- 全局单例 ----
video_proc  = VideoLoopProcessor("videos/", fps=2.0)
classifier  = IgnitionClassifier("models/ignition_efficientnet.onnx")
alert_eng   = AlertEngine(confirm_frames=3)   # 连续3帧异常才告警
recorder    = DataRecorder("demo.db")

@app.on_event("startup")
async def startup():
    video_proc.start()
    recorder.init_db()

@app.on_event("shutdown")
async def shutdown():
    video_proc.stop()

# ---- WebSocket：推理结果推送 ----
@app.websocket("/ws/detection")
async def detection_ws(ws: WebSocket):
    await ws.accept()
    print("[WS] 客户端已连接")
    try:
        while True:
            frame = video_proc.get_frame()
            if frame is None:
                await asyncio.sleep(0.1)
                continue

            # 推理
            result = classifier.predict(frame)
            alarm  = alert_eng.update(result)

            # 帧编码为JPEG base64（供前端<img>展示）
            _, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            frame_b64 = base64.b64encode(buf).decode()

            # 记录到SQLite
            recorder.insert(result, alarm)

            # 推送
            payload = {
                "frame":      frame_b64,
                "level_code": result.level_code,
                "level_name": result.level_name,
                "confidence": round(result.confidence * 100, 1),
                "color":      result.color,
                "alarm":      alarm,
                "probs":      {
                    "L1": result.raw_probs[0],
                    "L2": result.raw_probs[1],
                    "L3": result.raw_probs[2],
                    "L4": result.raw_probs[3],
                },
                "timestamp":  result.timestamp,
            }
            await ws.send_text(json.dumps(payload))
            await asyncio.sleep(0.5)   # 2fps

    except WebSocketDisconnect:
        print("[WS] 客户端断开")

# ---- REST：切换演示场景 ----
class ScenarioReq(BaseModel):
    scenario: str  # normal / weak / under / uneven

@app.post("/api/scenario")
async def switch_scenario(req: ScenarioReq):
    video_proc.set_scenario(req.scenario)
    return {"ok": True, "scenario": req.scenario}

# ---- REST：历史数据查询 ----
@app.get("/api/history")
async def get_history(limit: int = 60):
    return recorder.query_recent(limit)

# ---- 启动命令 ----
# uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

```python
# backend/alert_engine.py
from collections import deque

class AlertEngine:
    """连续N帧检测到异常才触发告警，避免误报"""

    def __init__(self, confirm_frames: int = 3):
        self.confirm_frames = confirm_frames
        self._history = deque(maxlen=confirm_frames)

    def update(self, result) -> bool:
        self._history.append(result.alarm)
        # 连续confirm_frames帧均为异常 → 触发
        return all(self._history) and len(self._history) == self.confirm_frames
```

```python
# backend/data_recorder.py
import sqlite3, time
from dataclasses import dataclass

class DataRecorder:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS detections (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts         REAL,
                    level_code TEXT,
                    level_name TEXT,
                    confidence REAL,
                    alarm      INTEGER
                )
            """)

    def insert(self, result, alarm: bool):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO detections(ts,level_code,level_name,confidence,alarm) "
                "VALUES(?,?,?,?,?)",
                (result.timestamp, result.level_code, result.level_name,
                 result.confidence, int(alarm))
            )

    def query_recent(self, limit: int) -> list:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM detections ORDER BY ts DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]
```

**交付物**：
- 后端服务可启动，Swagger UI可访问（`http://localhost:8000/docs`）
- WebSocket推理消息可验证（用wscat或浏览器控制台测试）

---

### Day 6~7 — 前端Dashboard开发

**Day 6 目标**：Vue3项目初始化，主框架与布局

```bash
cd ~/sintering-demo
pnpm create vue@latest frontend
cd frontend
pnpm install
pnpm add echarts pinia axios
pnpm dev
```

**前端核心页面布局**（三栏式）：

```
┌─────────────────────────────────────────────────────────┐
│  [LOGO] 河北天柱 · 烧结看火系统 · 点火料面智能监控 Demo  │
├──────────────────┬──────────────┬───────────────────────┤
│                  │  识别结果     │   系统状态             │
│  摄像头画面       │  等级：L1    │   在线 ● 推理中        │
│  （实时帧）       │  正常点火    │   FPS: 2.0            │
│                  │  置信度: 94% │                       │
│                  ├──────────────┤   各等级概率           │
│                  │  [告警区]    │   L1 ████░░ 94%       │
│                  │  当前无告警  │   L2 ██░░░░ 4%        │
│                  │              │   L3 █░░░░░ 2%        │
├──────────────────┴──────────────┴───────────────────────┤
│  [切换场景] 正常 | 偏弱 | 欠点火 | 偏点火              │
├─────────────────────────────────────────────────────────┤
│  历史趋势折线图（最近60条记录）                           │
├─────────────────────────────────────────────────────────┤
│  告警日志列表（时间 | 等级 | 描述）                       │
└─────────────────────────────────────────────────────────┘
```

**Day 7 目标**：完成所有子组件，接入WebSocket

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
    console.log('[WS] 已连接')
    if (reconnectTimer) clearInterval(reconnectTimer)
  }

  ws.onmessage = (evt) => {
    const data = JSON.parse(evt.data)
    store.updateDetection(data)
  }

  ws.onclose = () => {
    store.setConnected(false)
    console.warn('[WS] 断开，5秒后重连...')
    reconnectTimer = setTimeout(connectWS, 5000)
  }

  ws.onerror = (err) => console.error('[WS] 错误:', err)
}

export async function switchScenario(scenario) {
  await fetch(`http://${location.hostname}:8000/api/scenario`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ scenario }),
  })
}
```

```javascript
// frontend/src/stores/detection.js
import { defineStore } from 'pinia'
import { ref, reactive } from 'vue'

export const useDetectionStore = defineStore('detection', () => {
  const connected   = ref(false)
  const frameB64    = ref('')
  const levelCode   = ref('--')
  const levelName   = ref('等待中')
  const confidence  = ref(0)
  const color       = ref('#6b7280')
  const alarm       = ref(false)
  const probs       = reactive({ L1: 0, L2: 0, L3: 0, L4: 0 })
  const alarmLog    = ref([])         // 告警历史
  const trendData   = ref([])         // 趋势图数据（最近60点）

  function setConnected(v) { connected.value = v }

  function updateDetection(data) {
    frameB64.value   = data.frame
    levelCode.value  = data.level_code
    levelName.value  = data.level_name
    confidence.value = data.confidence
    color.value      = data.color
    alarm.value      = data.alarm
    Object.assign(probs, data.probs)

    // 趋势数据（保留最近60条）
    trendData.value.push({
      time:  new Date(data.timestamp * 1000).toLocaleTimeString(),
      level: ['L1','L2','L3','L4'].indexOf(data.level_code) + 1,
      conf:  data.confidence,
    })
    if (trendData.value.length > 60) trendData.value.shift()

    // 告警追加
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
    confidence, color, alarm, probs,
    alarmLog, trendData,
    setConnected, updateDetection,
  }
})
```

**交付物**：
- 前端Dev服务可访问，摄像头画面区正常显示
- 识别结果、概率条、场景切换按钮功能完整

---

### Day 8 — 前后端联调

**目标**：WebSocket端到端打通，所有数据流正确

```bash
# 终端1：启动后端
cd ~/sintering-demo/backend
source ../.venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 终端2：启动前端
cd ~/sintering-demo/frontend
pnpm dev --host

# 终端3：监控日志
tail -f ~/sintering-demo/backend/demo.log
```

**联调检查清单**：
- [ ] WebSocket连接建立，状态指示灯显示"在线"
- [ ] 每0.5秒收到一帧数据，画面正常更新
- [ ] 识别结果与后端日志一致
- [ ] 切换场景按钮触发后端视频切换，前端画面随之变化
- [ ] 历史趋势图随时间动态更新
- [ ] 告警日志在切换到L3/L4场景后出现（≥3帧后触发）

---

### Day 9 — 告警演示优化 + 数据看板完善

**目标**：演示关键时刻打磨，告警视觉冲击力强

告警触发时前端需要：
1. 顶部显示红色闪烁横幅（CSS animation）
2. 识别结果卡片边框变红
3. 告警日志第一条高亮
4. 可选：调用浏览器`Notification API`弹出桌面通知

```javascript
// 告警音效（可选，演示效果好）
function playAlertBeep() {
  const ctx = new AudioContext()
  const osc = ctx.createOscillator()
  const gain = ctx.createGain()
  osc.connect(gain); gain.connect(ctx.destination)
  osc.frequency.setValueAtTime(880, ctx.currentTime)
  gain.gain.setValueAtTime(0.3, ctx.currentTime)
  gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.5)
  osc.start(); osc.stop(ctx.currentTime + 0.5)
}
```

**数据看板补充内容**：
- 今日运行时长 / 今日告警次数 / 当前连续正常时长
- 各等级占比饼图（ECharts）
- 混淆矩阵截图（静态图片，说明模型性能）

---

### Day 10 — 整体打磨 + 演示演练

**目标**：演示流程稳定，可在客户现场无障碍运行

**启动脚本封装**：

```bash
#!/bin/bash
# start_demo.sh

echo "=============================="
echo " 烧结看火 Demo 启动中..."
echo "=============================="

# 启动后端（tmux session）
tmux new-session -d -s sintering-demo
tmux send-keys -t sintering-demo \
  "cd ~/sintering-demo/backend && source ../.venv/bin/activate && uvicorn main:app --host 0.0.0.0 --port 8000" Enter

# 等待后端就绪
sleep 3

# 启动前端（另一个pane）
tmux split-window -t sintering-demo -h
tmux send-keys -t sintering-demo \
  "cd ~/sintering-demo/frontend && pnpm preview --host --port 5173" Enter

echo ""
echo "后端API: http://localhost:8000/docs"
echo "演示地址: http://$(hostname -I | awk '{print $1}'):5173"
echo ""
echo "演示场景切换命令:"
echo "  curl -X POST http://localhost:8000/api/scenario -H 'Content-Type: application/json' -d '{\"scenario\":\"under\"}'"
echo ""
echo "使用 'tmux attach -t sintering-demo' 查看日志"
```

```bash
chmod +x start_demo.sh
```

**演示演练脚本**（给演示人员）：

| 时间 | 操作 | 台词要点 |
|-----|------|---------|
| 0:00 | 打开演示页面，画面运行中 | "系统正在实时对点火画面进行识别，可以看到当前是L1正常状态" |
| 1:00 | 点击"点火偏弱"按钮 | "现在我们模拟点火压力下降，系统识别到L2偏弱，置信度XX%" |
| 2:30 | 点击"欠点火"按钮 | "这是最关键的场景——系统检测到连续异常，30秒内自动触发告警" |
| 3:30 | 展示告警日志 | "告警同时会通过MQ推送到工业互联网平台，无需人工值守" |
| 4:30 | 展示历史趋势图 | "所有识别记录都留存下来，可以追溯任意时段的点火状态" |
| 5:30 | 点击"正常点火"，告警消除 | "异常处理后，系统自动恢复正常监控状态" |

---

## 五、Docker打包（可选，用于现场演示）

```yaml
# docker-compose.yml
version: '3.9'
services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    volumes:
      - ./backend/videos:/app/videos:ro
      - ./backend/models:/app/models:ro
      - demo-db:/app/data

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "5173:80"
    depends_on:
      - backend

volumes:
  demo-db:
```

```dockerfile
# backend/Dockerfile
FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y libglib2.0-0 libgl1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
# 打包并启动
docker compose build
docker compose up -d

# 查看日志
docker compose logs -f
```

---

## 六、风险与注意事项

| 风险 | 说明 | 应对 |
|-----|------|------|
| 样本量不足导致模型效果差 | 每类少于20张时准确率可能<70% | 优先保证L3/L4异常类样本；Demo阶段用规则辅助兜底（如HSV颜色阈值） |
| Ubuntu无GPU，推理较慢 | EfficientNet-B0 CPU推理约200~400ms | 分析帧率已降至2fps，完全可接受；如需加速可换MobileNetV3 |
| 视频切换后几帧画面闪烁 | OpenCV重新open视频有延迟 | 加载新视频前retain旧视频最后一帧做过渡 |
| 客户现场网络隔离 | 前后端需在同一局域网 | Docker Compose打包为离线镜像，或直接本地localhost访问 |
| 演示时模型推理结果不稳定 | 小样本模型边界情况识别不准 | 演示视频选取典型场景（中心区域），避免边界模糊素材 |

---

## 七、验收节点

| 时间 | 验收内容 | 通过标准 |
|------|---------|---------|
| Day 4 末 | 模型验收 | 验证集准确率 ≥ 75%，L3/L4召回率 ≥ 80% |
| Day 5 末 | 后端验收 | WebSocket可连接，推理结果格式正确 |
| Day 7 末 | 前端验收 | 页面布局完整，所有组件正常渲染 |
| Day 8 末 | 联调验收 | 端到端数据流通，场景切换功能正常 |
| **Day 10** | **Demo验收** | 完整演示15分钟无中断，告警演示成功触发 |

---

*本计划基于Ubuntu 24.04 LTS环境，开发人员：算法工程师×1 + 前端工程师×1*
*如素材获取或模型效果低于预期，优先降级为规则算法（HSV颜色阈值判断）保证演示效果*
