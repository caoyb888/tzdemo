# backend/video_processor.py
"""视频循环读取模块。
- 视频未到位时：生成带场景色调的占位帧，让 WebSocket 链路可正常运行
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

# ── 各场景橙色区域覆盖行数（总帧高 480px），控制 HSV 橙红占比 ────
# MockClassifier 阈值：>30%→L1, 15~30%→L2, 5~15%→L3, <5%→L4
# 橙色 BGR: (0, 128, 220)，HSV H≈17, S≈255, V≈220，100% 命中检测
SCENARIO_ORANGE_ROWS: dict[str, int] = {
    "normal": 350,   # 350/480 ≈ 72.9% → L1 正常点火
    "weak":   110,   # 110/480 ≈ 22.9% → L2 点火偏弱
    "under":  45,    # 45/480  ≈  9.4% → L3 欠点火（触发告警）
    "uneven": 15,    # 15/480  ≈  3.1% → L4 偏点火（触发告警）
}
_ORANGE_BGR = (0, 128, 220)   # 标准橙色（B, G, R）
_BG_BGR     = (45, 45, 45)    # 深灰背景


def _make_placeholder_frame(scenario: str) -> np.ndarray:
    """生成占位帧：上部橙色区域 + 下部灰色背景，通过覆盖行数控制 HSV 比值，
    使 MockClassifier 对各场景产生对应等级的识别结果。"""
    frame = np.full((480, 640, 3), _BG_BGR, dtype=np.uint8)
    rows  = SCENARIO_ORANGE_ROWS.get(scenario, 45)
    frame[:rows, :] = _ORANGE_BGR   # 橙色区域，触发 HSV 检测
    cv2.putText(
        frame,
        f"等待视频素材: {scenario}.mp4",
        (int(640 * 0.08), rows + 40 if rows < 420 else rows - 20),
        cv2.FONT_HERSHEY_SIMPLEX, 0.8,
        (200, 200, 200), 2, cv2.LINE_AA,
    )
    return frame


class VideoLoopProcessor:
    """循环播放演示视频，模拟摄像头实时输入。"""

    VALID_SCENARIOS = ("normal", "weak", "under", "uneven")

    def __init__(self) -> None:
        self._video_dir                    = Path(config.VIDEO_DIR)
        self._interval                     = 1.0 / config.ANALYSIS_FPS
        self._scenario                     = "normal"
        self._cap: cv2.VideoCapture | None = None
        self._frame: np.ndarray | None     = None
        self._lock                         = threading.Lock()
        self._running                      = False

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
            return _make_placeholder_frame(self._scenario)

        # 初始化或重新打开 cap
        if self._cap is None:
            self._cap = cv2.VideoCapture(str(video_path))

        ret, frame = self._cap.read()
        if not ret:
            # 播完一遍，循环
            self._cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self._cap.read()

        return frame if ret else _make_placeholder_frame(self._scenario)
