"""
ATD5984 驱动核心 — 串口协议封装
"""

from __future__ import annotations

import enum
import time
import logging
from typing import Optional

logger = logging.getLogger("atd5984")


# ── 枚举定义 ──────────────────────────────────────────────────────

class Mode(enum.IntEnum):
    """驱动工作模式 (配置指令字节 1, 取值 1~7)"""
    LOOP       = 0x01  # 循环模式
    ONE_WAY    = 0x02  # 单向模式
    SERVO      = 0x03  # 舵机模式
    BUTTON_JOG = 0x04  # 按键点动
    START      = 0x05  # 启动
    STOP       = 0x06  # 停止
    SERIAL_JOG = 0x07  # 串口点动


class Direction(enum.IntEnum):
    """方向 (控制指令字节 2)"""
    CW  = 0x00  # 正转
    CCW = 0x01  # 反转


class _Frame(enum.IntEnum):
    CONFIGURE = 0xFF  # 配置指令帧头
    CONTROL   = 0xFE  # 控制指令帧头


# ── 主类 ──────────────────────────────────────────────────────────

class ATD5984:
    """
    ATD5984 单路迷你版步进电机驱动器控制接口.

    使用方式 (上下文管理器):
        with ATD5984("/dev/ttyUSB0") as motor:
            motor.configure(mode="loop", speed=200, force=80, cycle=50)
            motor.start()
            time.sleep(5)
            motor.stop()

    或手动 open/close:
        motor = ATD5984("/dev/ttyUSB0")
        motor.open()
        ...
        motor.close()
    """

    FRAME_LEN = 20  # 指令固定长度

    def __init__(self, port: str, timeout: float = 1.0):
        """
        Args:
            port: 串口设备路径, 如 "/dev/ttyUSB0" 或 "COM3"
            timeout: 串口读写超时 (秒)
        """
        self._port = port
        self._timeout = timeout
        self._ser: Optional["serial.Serial"] = None  # type: ignore[name-defined]

    # ── 生命周期 ──────────────────────────────────────────────────

    def open(self):
        """打开串口连接."""
        import serial
        self._ser = serial.Serial(
            port=self._port,
            baudrate=115200,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=self._timeout,
        )
        logger.info("Connected to %s", self._port)

    def close(self):
        """关闭串口连接."""
        if self._ser and self._ser.is_open:
            self._ser.close()
            logger.info("Disconnected from %s", self._port)
        self._ser = None

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, *args):
        self.close()

    # ── 底层发送 ──────────────────────────────────────────────────

    def _send_frame(self, header: int, data: bytes) -> None:
        """
        构造并发送 20 字节指令帧.

        Args:
            header: 帧头字节 (0xFF 或 0xFE)
            data:   有效载荷 (配置指令 5 字节 / 控制指令 3 字节)
        """
        if self._ser is None or not self._ser.is_open:
            raise RuntimeError("Serial port not opened. Call open() first.")

        frame = bytearray(self.FRAME_LEN)
        frame[0] = header
        for i, b in enumerate(data):
            frame[1 + i] = b
        # 剩余字节默认已是 0x00

        self._ser.write(bytes(frame))
        logger.debug("TX: %s", frame.hex(" "))

    # ── 配置指令 (0xFF) ────────────────────────────────────────────

    def configure(
        self,
        mode: Mode | int | str = "loop",
        speed: int = 128,
        force: int = 128,
        cycle: int = 50,
    ) -> None:
        """
        发送配置指令.

        Args:
            mode:  工作模式.
                   Mode 枚举, int 值 (1~7), 或字符串名:
                   "loop", "one_way", "servo", "button_jog",
                   "start", "stop", "serial_jog"
            speed: 速度 (1~250)
            force: 力度 (1~250)
            cycle: 周期 (1~250)

        Raises:
            ValueError: 参数超出范围
        """
        mode_val = self._resolve_mode(mode)
        self._check_range("speed", speed, 1, 250)
        self._check_range("force", force, 1, 250)
        self._check_range("cycle", cycle, 1, 250)

        self._send_frame(_Frame.CONFIGURE, bytes([mode_val, speed, force, cycle]))

    # ── 控制指令 (0xFE) ────────────────────────────────────────────

    def control(
        self,
        mode: Mode | int | str = "start",
        direction: Direction | int = Direction.CW,
    ) -> None:
        """
        发送控制指令.

        Args:
            mode: 控制模式. 通常只用 "button_jog"(4), "start"(5),
                  "stop"(6), "serial_jog"(7).
            direction: 方向 (CW=正转, CCW=反转)
        """
        mode_val = self._resolve_mode(mode)
        dir_val = int(direction)
        self._send_frame(_Frame.CONTROL, bytes([mode_val, dir_val]))

    # ── 便捷方法 ───────────────────────────────────────────────────

    def start(self, direction: Direction | int = Direction.CW) -> None:
        """启动电机."""
        self.control(mode=Mode.START, direction=direction)

    def stop(self) -> None:
        """停止电机."""
        self.control(mode=Mode.STOP, direction=Direction.CW)

    def jog(self, direction: Direction | int = Direction.CW) -> None:
        """串口点动 — 电机运动 (周期 × 20ms) 后自动停止."""
        self.control(mode=Mode.SERIAL_JOG, direction=direction)

    def set_speed(self, speed: int) -> None:
        """
        快捷设置速度 (保持当前模式/力度/周期不变).

        注意: 此方法会读取不到当前值, 需要用户自行传入.
        如果已知当前参数, 建议直接调用 configure().
        """
        logger.warning("set_speed() 只能独立设置速度, "
                       "需要已知当前 mode/force/cycle. 推荐直接调用 configure().")
        # 仅作占位 — 实际使用建议直接 configure()
        raise NotImplementedError(
            "请使用 motor.configure(mode=..., speed=x, force=..., cycle=...) "
            "完整设置参数."
        )

    # ── 工具方法 ───────────────────────────────────────────────────

    @staticmethod
    def _resolve_mode(mode: Mode | int | str) -> int:
        if isinstance(mode, Mode):
            return mode.value
        if isinstance(mode, int):
            if 1 <= mode <= 7:
                return mode
            raise ValueError(f"Mode value {mode} out of range (1~7)")
        if isinstance(mode, str):
            name_map = {
                "loop": 1, "one_way": 2, "servo": 3,
                "button_jog": 4, "start": 5, "stop": 6, "serial_jog": 7,
            }
            key = mode.lower().replace("-", "_")
            if key not in name_map:
                raise ValueError(
                    f"Unknown mode '{mode}'. "
                    f"Options: {', '.join(name_map.keys())}"
                )
            return name_map[key]
        raise TypeError(f"Unsupported mode type: {type(mode)}")

    @staticmethod
    def _check_range(name: str, value: int, lo: int, hi: int):
        if not lo <= value <= hi:
            raise ValueError(f"{name} must be {lo}~{hi}, got {value}")
