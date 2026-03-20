# backend/config.py
"""全局配置。修改此文件中的 INFERENCE_MODE 即可切换 Mock / 真实推理。"""

# ── 推理模式 ──────────────────────────────────────────────────────
# "mock" : HSV 颜色阈值规则，无需视频和模型文件，框架阶段使用
# "onnx" : 训练好的 ONNX 模型，需 models/ 目录下有 .onnx 文件
INFERENCE_MODE = "mock"

ONNX_MODEL_PATH = "models/ignition_efficientnet.onnx"
NUM_CLASSES     = 4
ANALYSIS_FPS    = 2.0
CONFIRM_FRAMES  = 3
JPEG_QUALITY    = 80
BACKEND_PORT    = 8000
FRONTEND_PORT   = 5173
DB_PATH         = "demo.db"
LOG_PATH        = "demo.log"
VIDEO_DIR       = "videos"
