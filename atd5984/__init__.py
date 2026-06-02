"""
ATD5984 — 单路迷你版步进电机驱动 Python 库
============================================

基于串口通讯协议 V1.0 (2024.11.16)
波特率 115200 8N1, 指令定长 20 字节.

快速开始:
    from atd5984 import ATD5984

    with ATD5984("/dev/ttyUSB0") as motor:
        motor.configure(mode="loop", speed=200, force=80, cycle=50)
        motor.start()
        # ... 跑一会儿
        motor.stop()
"""

from .driver import ATD5984, Mode, Direction

__all__ = ["ATD5984", "Mode", "Direction"]
