"""
ATD5984 基本使用示例
====================

运行前:
  1. pip install pyserial
  2. 确认串口设备路径, 默认 /dev/ttyUSB0

用法:
  python basic_usage.py                  # 使用默认端口
  python basic_usage.py /dev/ttyACM0     # 指定串口
  python basic_usage.py COM3             # Windows
"""

import sys
import time
import logging

logging.basicConfig(level=logging.INFO)

from atd5984 import ATD5984, Mode


def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyUSB0"

    with ATD5984(port, timeout=1.0) as motor:
        print(f"🔌 已连接 {port}")

        # 1. 循环模式 — 持续正反转
        print("▶️  循环模式: 速度 200, 力度 80, 周期 50")
        motor.configure(mode=Mode.LOOP, speed=200, force=80, cycle=50)
        motor.start()
        time.sleep(3)

        # 2. 换配置 — 单向模式
        print("➡️  单向模式: 速度 150, 力度 200, 周期 30")
        motor.configure(mode=Mode.ONE_WAY, speed=150, force=200, cycle=30)
        motor.start(direction=1)  # 反转
        time.sleep(3)

        # 3. 也可以用字符串指定模式
        print("🔁 循环模式 (字符串传参)")
        motor.configure(mode="loop", speed=180, force=100, cycle=40)
        motor.start()
        time.sleep(2)

        # 4. 停止
        print("⏹️  停止")
        motor.stop()
        time.sleep(1)

        # 5. 串口点动 — 按一下动一下
        print("👆 串口点动 (周期×20ms 后自动停)")
        motor.configure(mode="serial_jog", speed=200, force=128, cycle=50)
        for i in range(3):
            print(f"  点动 #{i+1}")
            motor.jog()
            time.sleep(1.5)

        print("✅ 完成")


if __name__ == "__main__":
    main()
