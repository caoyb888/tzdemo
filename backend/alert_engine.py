# backend/alert_engine.py
"""告警规则引擎：连续 N 帧检测到异常才触发，防止单帧误报。"""

import logging
from collections import deque

import config

log = logging.getLogger(__name__)


class AlertEngine:
    """连续帧确认告警引擎。"""

    def __init__(self) -> None:
        self._confirm                    = config.CONFIRM_FRAMES
        self._history: deque[bool]       = deque(maxlen=self._confirm)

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
