# CLAUDE.md — 烧结看火系统 Demo（路线B）

> 本文件是项目的 AI 协作规范，放置于仓库根目录。
> Claude 在本项目中的所有操作均须以此文件为准。

---

## 1. 项目概览

**项目名称**：烧结看火系统 · 点火料面智能监控 Demo（路线B）
**客户**：河北天柱钢铁
**目标**：2周内交付一个可演示的轻量AI推理 + Web Dashboard 系统，
用于向客户展示机器视觉识别点火强度等级的完整能力链路。
**演示环境**：Ubuntu 24.04 LTS，本地局域网，无公网依赖。

### 1.1 业务背景（一句话）

烧结点火画面无人值守，系统需对摄像头画面实时识别点火强度（L1~L4），
异常时自动告警，替代人工不定时巡视。

### 1.2 等级定义（贯穿全项目）

| 代码 | 名称     | 告警 | 颜色    |
|------|---------|------|---------|
| L1   | 正常点火 | 否   | #22c55e |
| L2   | 点火偏弱 | 否   | #f59e0b |
| L3   | 欠点火   | 是   | #ef4444 |
| L4   | 偏点火   | 是   | #dc2626 |

> L5（熄火）样本若不足，可在 Demo 阶段与 L3 合并为同一类。

---

## 2. 仓库结构

```
sintering-demo/
├── CLAUDE.md                   ← 本文件，AI协作规范
├── backend/
│   ├── main.py                 ← FastAPI 主入口 + WebSocket 端点
│   ├── video_processor.py      ← OpenCV 视频循环读取
│   ├── model_inference.py      ← ONNX Runtime 推理封装
│   ├── alert_engine.py         ← 连续N帧确认告警引擎
│   ├── data_recorder.py        ← SQLite 结果记录
│   ├── models/                 ← .onnx 模型文件（不提交 Git）
│   ├── videos/                 ← 演示 MP4 素材（不提交 Git）
│   ├── dataset/                ← 训练数据集（不提交 Git）
│   ├── training/
│   │   ├── prepare_dataset.py
│   │   ├── train_efficientnet.py
│   │   └── export_onnx.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.vue
│   │   ├── main.js
│   │   ├── components/
│   │   │   ├── VideoPanel.vue
│   │   │   ├── DetectionResult.vue
│   │   │   ├── AlertLog.vue
│   │   │   └── TrendChart.vue
│   │   ├── stores/
│   │   │   └── detection.js
│   │   └── utils/
│   │       └── websocket.js
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
├── start_demo.sh
└── .gitignore
```

---

## 3. 技术栈约束

Claude 在本项目中**只能使用**以下技术，不得擅自引入其他框架或库。

### 3.1 后端（Python）

| 用途           | 库 / 版本                          | 锁定原因               |
|--------------|-----------------------------------|----------------------|
| Web 框架       | fastapi==0.111.0                  | 已验证版本              |
| ASGI 服务器    | uvicorn[standard]==0.30.1         | 同上                  |
| 图像处理       | opencv-python-headless==4.10.0.82 | 无 GUI 依赖，服务器友好  |
| 推理引擎       | onnxruntime==1.18.0               | CPU 模式，无需 CUDA    |
| 张量计算       | numpy==1.26.4                     | 与 onnxruntime 兼容    |
| 模型训练       | torch==2.3.1 + timm==1.0.3        | 仅用于 training/ 目录  |
| 数据验证       | pydantic==2.7.0                   | FastAPI 原生支持        |
| 数据存储       | sqlite3（Python 标准库）           | 零运维，Demo 够用       |

> **禁止**：不得引入 Redis、PostgreSQL、Celery、Ray 等重型中间件。
> **禁止**：不得在 main.py 中 import torch；推理模块只依赖 onnxruntime。

### 3.2 前端（JavaScript）

| 用途        | 库 / 版本        | 锁定原因              |
|-----------|----------------|---------------------|
| 框架        | Vue 3 + Vite   | 开发计划已确定         |
| 状态管理     | Pinia          | Vue 3 官方推荐        |
| 图表        | ECharts 5      | 已在组件中规划         |
| HTTP 客户端  | axios          | 场景切换 REST 调用     |
| 包管理器     | pnpm           | 统一，不混用 npm/yarn  |

> **禁止**：不得使用 React、Angular、Svelte 或任何 UI 组件库（如 Element Plus、Ant Design Vue）。
> Dashboard 所有 UI 样式自行用原生 CSS / CSS Variables 实现，保持轻量。

### 3.3 运行环境

- **OS**：Ubuntu 24.04 LTS
- **Python**：3.12（虚拟环境路径 `.venv/`，激活后才能运行后端）
- **Node.js**：20.x（通过 nvm 管理）
- **端口约定**：后端 `8000`，前端开发服务 `5173`，前端生产预览 `5173`

---

## 4. 开发规范

### 4.1 Python 代码规范

**命名**
- 模块名、变量名、函数名：`snake_case`
- 类名：`PascalCase`
- 常量：`UPPER_SNAKE_CASE`（全部集中在文件顶部 `# ---- 配置 ----` 区域）

**类型标注**
- 所有公共函数（非私有的 `_` 前缀函数）必须有完整的类型标注
- FastAPI 路由的请求体和响应体必须使用 Pydantic 模型，不得用裸 `dict`

**错误处理**
- OpenCV 读帧失败时不得抛出异常，需静默返回 `None` 并在调用方处理
- ONNX 推理失败时记录日志，降级返回 L1（保守策略，避免误报告警）
- WebSocket 断开由 `WebSocketDisconnect` 捕获，不得让异常冒泡到 uvicorn

**日志**
- 使用 Python 标准库 `logging`，不得用 `print()`（training/ 目录除外）
- 日志格式：`%(asctime)s [%(levelname)s] %(name)s: %(message)s`
- 后端统一写入 `backend/demo.log`，同时输出到 stdout

**异步**
- FastAPI 路由和 WebSocket 处理函数必须是 `async def`
- 视频读帧（OpenCV 同步操作）在独立线程中运行，用 `threading.Thread(daemon=True)`
- 不得在 `async def` 中调用阻塞 IO，必须用 `asyncio.sleep()` 而非 `time.sleep()`

**示例——正确的模块结构**
```python
# backend/alert_engine.py
"""告警规则引擎：连续N帧检测到异常才触发，防止单帧误报。"""
import logging
from collections import deque

log = logging.getLogger(__name__)

class AlertEngine:
    """连续帧确认告警引擎。"""

    def __init__(self, confirm_frames: int = 3) -> None:
        self.confirm_frames = confirm_frames
        self._history: deque[bool] = deque(maxlen=confirm_frames)

    def update(self, is_alarm: bool) -> bool:
        """更新一帧状态，返回是否触发告警。"""
        self._history.append(is_alarm)
        triggered = (
            len(self._history) == self.confirm_frames
            and all(self._history)
        )
        if triggered:
            log.warning("告警触发：连续 %d 帧检测到异常", self.confirm_frames)
        return triggered
```

### 4.2 Vue 3 代码规范

**文件组织**
- 每个 `.vue` 文件只包含一个组件，`<script setup>` 语法
- 组件名用 `PascalCase`，文件名与组件名保持一致
- CSS 样式写在 `<style scoped>` 中，禁止全局样式污染

**状态管理**
- 所有来自后端的数据统一存入 `stores/detection.js`，组件只读 store，不直接操作 WebSocket
- WebSocket 连接生命周期由 `utils/websocket.js` 统一管理，组件不得自行 `new WebSocket()`

**告警颜色系统**
- 严格使用等级定义中的颜色值，通过 CSS 变量传递，不得在组件内硬编码颜色
  ```css
  :root {
    --color-l1: #22c55e;
    --color-l2: #f59e0b;
    --color-l3: #ef4444;
    --color-l4: #dc2626;
    --color-alarm-bg: rgba(239, 68, 68, 0.08);
  }
  ```

**WebSocket 消息处理**
- 收到消息后只更新 store，不在 `onmessage` 中做任何 DOM 操作或业务逻辑
- 断线重连间隔固定为 5000ms，不得实现指数退避（Demo 场景，简单优先）

### 4.3 WebSocket 消息格式（不得修改）

后端向前端推送的 JSON 结构如下，字段名和类型一经确定不得更改：

```jsonc
{
  "frame":       "<base64 JPEG string>",  // 当前帧图像，前端用 <img src="data:image/jpeg;base64,...">
  "level_code":  "L1",                    // string，固定为 L1/L2/L3/L4
  "level_name":  "正常点火",               // string，中文名称
  "confidence":  94.3,                    // number，百分比，保留1位小数
  "color":       "#22c55e",               // string，十六进制颜色
  "alarm":       false,                   // boolean，是否触发告警
  "probs": {
    "L1": 0.9432,                         // number，各等级 softmax 概率，4位小数
    "L2": 0.0401,
    "L3": 0.0123,
    "L4": 0.0044
  },
  "timestamp":   1710000000.123          // number，Unix 时间戳（秒，含毫秒小数）
}
```

前端向后端切换场景的 REST 请求（`POST /api/scenario`）：
```json
{ "scenario": "normal" }
```
`scenario` 的合法值：`normal` / `weak` / `under` / `uneven`

### 4.4 模型与推理规范

**模型文件**
- 唯一的推理模型：`backend/models/ignition_efficientnet.onnx`
- 输入：`float32 [1, 3, 224, 224]`，ImageNet 归一化
  - mean = `[0.485, 0.456, 0.406]`，std = `[0.229, 0.224, 0.225]`
- 输出：`float32 [1, 4]`，原始 logits（在推理模块内做 softmax）
- 类别顺序固定：`[L1, L2, L3, L4]`（index 0~3）

**推理性能要求**
- CPU 单帧推理延迟目标：< 500ms
- 实际分析帧率：2fps（每 500ms 推一帧，不追求更高频率）
- 若推理超时（> 800ms），记录 warning 日志，但不阻塞 WebSocket 循环

**降级策略（模型效果不达标时启用）**
当验证集准确率 < 70% 时，在 `model_inference.py` 中启用 HSV 颜色阈值兜底：
```python
# 仅作兜底，不作为主要逻辑
def _hsv_fallback(frame: np.ndarray) -> int:
    """基于HSV颜色空间的规则判断，返回类别index。"""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    # 橙红色火焰区域占比
    mask = cv2.inRange(hsv, (0, 100, 100), (30, 255, 255))
    ratio = mask.sum() / (mask.size * 255)
    if ratio > 0.25:   return 0  # L1 正常
    elif ratio > 0.12: return 1  # L2 偏弱
    elif ratio > 0.03: return 2  # L3 欠点火
    else:              return 2  # L3（无法区分L4，兜底处理）
```

---

## 5. Git 规范

### 5.1 .gitignore 必须包含

```gitignore
# Python
.venv/
__pycache__/
*.pyc
*.pyo
*.egg-info/

# 模型与数据（体积大，不入库）
backend/models/*.onnx
backend/models/*.pth
backend/videos/
backend/dataset/
backend/demo.db
backend/demo.log

# 前端构建产物
frontend/dist/
frontend/node_modules/

# 系统文件
.DS_Store
*.swp
```

### 5.2 分支策略

```
main          ← 稳定可演示版本，每个 Day 末合并一次
dev           ← 日常开发分支
feat/<name>   ← 功能分支，合并到 dev 后删除
```

### 5.3 Commit Message 格式

```
<type>(<scope>): <简短描述>

type:  feat | fix | refactor | docs | chore | test
scope: backend | frontend | model | infra | docs

示例：
feat(backend): 添加 WebSocket 推理结果推送端点
fix(frontend): 修复场景切换后历史趋势图不清空问题
refactor(model): 将 softmax 计算移至 model_inference 模块内
chore(infra): 更新 docker-compose.yml 后端镜像基础版本
```

---

## 6. Claude 行为准则

### 6.1 任务接受原则

Claude 在本项目中扮演**全栈开发工程师**角色，接受以下类型的任务：

- 编写或修改 `backend/` 和 `frontend/` 下的源代码
- 编写 `training/` 目录下的数据处理和训练脚本
- 生成 shell 脚本（`start_demo.sh` 等）
- 调试报错、分析日志、给出修复建议
- 解释代码逻辑和设计决策

**不接受**的任务：
- 修改本 `CLAUDE.md` 文件（除非用户明确要求并确认）
- 将技术栈切换为规范以外的框架
- 生成任何面向客户的文档或 PPT（那是项目经理的工作）

### 6.2 代码生成原则

**每次生成代码前，Claude 必须先确认：**

1. 目标文件路径是否在上述仓库结构范围内
2. 使用的库是否在 §3 技术栈约束列表中
3. 新增的函数/类是否与现有模块有命名冲突

**代码生成格式要求：**
- 必须包含完整文件路径注释（`# backend/alert_engine.py`）
- 新文件必须包含模块 docstring（第一行三引号注释）
- 修改现有文件时，只输出变更的函数/类，不重复输出未变更部分
  - 例外：若变更影响超过文件 50% 的内容，输出完整文件

**禁止的代码习惯：**
```python
# 禁止：裸 except
try:
    result = classifier.predict(frame)
except:           # ← 永远不要这样写
    pass

# 正确：明确异常类型
try:
    result = classifier.predict(frame)
except (cv2.error, ort.InvalidGraph) as e:
    log.error("推理失败: %s", e)
    return None
```

```python
# 禁止：在 async 函数中调用阻塞操作
async def detection_ws(ws: WebSocket):
    time.sleep(0.5)      # ← 会阻塞整个事件循环

# 正确：
async def detection_ws(ws: WebSocket):
    await asyncio.sleep(0.5)
```

```javascript
// 禁止：组件内直接操作 WebSocket
// VideoPanel.vue
const ws = new WebSocket('ws://localhost:8000/ws/detection')  // ← 错误

// 正确：通过 store 获取数据
import { useDetectionStore } from '@/stores/detection'
const store = useDetectionStore()
```

### 6.3 文件操作优先级

Claude 在修改文件时遵循以下优先顺序：

1. **优先最小化改动**：能加一个函数解决的，不重构整个模块
2. **优先向后兼容**：修改 WebSocket 消息格式前必须同步修改前后端两侧
3. **优先可回滚**：复杂改动前提示用户先 `git commit` 当前状态

### 6.4 调试辅助规范

当用户粘贴报错信息时，Claude 的响应格式：

```
【错误定位】
说明错误发生在哪个文件、哪一行、什么原因。

【修复方案】
给出具体的代码修改，注明文件路径。

【验证方法】
给出修复后的验证命令，例如：
  python -c "from backend.model_inference import IgnitionClassifier; print('OK')"
```

---

## 7. 关键配置常量

以下常量分散在各模块中，修改时需同步确认所有出现的位置。

| 常量名             | 值       | 所在文件                | 含义               |
|------------------|---------|----------------------|--------------------|
| `NUM_CLASSES`    | `4`     | train_efficientnet.py | 分类数（L1~L4）     |
| `CONFIRM_FRAMES` | `3`     | alert_engine.py       | 连续几帧才触发告警   |
| `ANALYSIS_FPS`   | `2.0`   | video_processor.py    | 每秒分析帧数         |
| `WS_PORT`        | `8000`  | main.py               | 后端 WebSocket 端口 |
| `FRONTEND_PORT`  | `5173`  | vite.config.js        | 前端开发服务端口     |
| `IMG_SIZE`       | `224`   | model_inference.py    | 模型输入分辨率       |
| `JPEG_QUALITY`   | `80`    | main.py               | 帧传输 JPEG 压缩质量 |
| `HISTORY_LEN`    | `60`    | stores/detection.js   | 趋势图保留数据点数   |
| `ALERT_LOG_MAX`  | `50`    | stores/detection.js   | 告警日志最大条数     |
| `DB_PATH`        | `demo.db` | data_recorder.py    | SQLite 文件路径     |

> 修改任意常量前，在此表中更新对应行，并在 commit message 中注明。

---

## 8. 环境验证快速命令

开始开发前或环境有变动时，运行以下命令验证环境是否就绪：

```bash
# 验证 Python 虚拟环境
source .venv/bin/activate
python -c "
import fastapi, cv2, onnxruntime, torch, timm, pydantic
print('fastapi:', fastapi.__version__)
print('opencv:', cv2.__version__)
print('onnxruntime:', onnxruntime.__version__)
print('torch:', torch.__version__)
print('timm:', timm.__version__)
print('>>> 后端依赖验证通过')
"

# 验证前端环境
cd frontend && node -e "console.log('Node:', process.version)" && pnpm --version

# 验证后端可启动（5秒后 Ctrl+C）
cd backend && uvicorn main:app --host 127.0.0.1 --port 8000

# 验证 WebSocket 可连接（需安装 websocat）
# websocat ws://127.0.0.1:8000/ws/detection
```

---

## 9. Demo 演示关键路径（不得破坏）

以下是演示时的核心用户旅程，任何代码变更不得破坏这条路径：

```
用户打开浏览器 http://<IP>:5173
  → 页面加载，状态指示灯显示"连接中"
  → WebSocket 建立，指示灯变绿"在线 · 推理中"
  → 画面区开始刷新（2fps），识别结果显示 L1 正常
  → 用户点击"欠点火"按钮
  → 后端切换视频源，画面变化
  → 连续3帧 L3 检测到后，告警横幅出现（红色闪烁）
  → 告警日志追加一条记录
  → 用户点击"正常点火"，告警消除，恢复 L1
```

---

*本文件由项目经理维护，最后更新：2026-03-20*
*开发过程中如需调整规范，须经项目经理确认后修改本文件并提交*
