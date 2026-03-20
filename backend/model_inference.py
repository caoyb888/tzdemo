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
        level_code=meta["code"],
        level_name=meta["name"],
        confidence=float(probs[idx]),
        color=meta["color"],
        alarm=meta["alarm"],
        timestamp=time.time(),
        raw_probs=[round(float(p), 4) for p in probs],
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

        hsv  = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        # 橙红色火焰区域：H 0~30，S/V 较高
        mask = cv2.inRange(hsv, (0, 80, 80), (30, 255, 255))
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
        self.sess = ort.InferenceSession(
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
def load_classifier() -> MockClassifier | OnnxClassifier:
    """根据 config.INFERENCE_MODE 返回对应的分类器实例。"""
    if config.INFERENCE_MODE == "onnx":
        return OnnxClassifier(config.ONNX_MODEL_PATH)
    log.warning("[推理] 使用 Mock 模式，仅用于框架验证，不代表真实识别效果")
    return MockClassifier()
