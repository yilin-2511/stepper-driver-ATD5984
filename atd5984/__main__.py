"""
ATD5984 CLI — 命令行控制步进电机

用法:
  atd5984 --port /dev/ttyUSB0 config --mode loop --speed 200 --force 80 --cycle 50
  atd5984 --port /dev/ttyUSB0 start
  atd5984 --port /dev/ttyUSB0 start --reverse
  atd5984 --port /dev/ttyUSB0 stop
  atd5984 --port /dev/ttyUSB0 jog
"""

import sys
import argparse
import logging

from .driver import ATD5984


def main():
    parser = argparse.ArgumentParser(
        prog="atd5984",
        description="ATD5984 步进电机驱动 — 命令行控制",
    )
    parser.add_argument("--port", "-p", default="/dev/ttyUSB0",
                        help="串口设备路径 (默认 /dev/ttyUSB0)")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="显示调试日志")

    sub = parser.add_subparsers(dest="action", required=True)

    # config
    cfg = sub.add_parser("config", help="发送配置指令")
    cfg.add_argument("--mode", "-m", default="loop",
                     help="模式: loop/one_way/servo/button_jog/start/stop/serial_jog")
    cfg.add_argument("--speed", "-s", type=int, default=128, help="速度 1~250")
    cfg.add_argument("--force", "-f", type=int, default=128, help="力度 1~250")
    cfg.add_argument("--cycle", "-c", type=int, default=50, help="周期 1~250")

    # start / jog
    for cmd_name in ("start", "jog"):
        p = sub.add_parser(cmd_name, help=f"发送 {cmd_name} 指令")
        p.add_argument("--reverse", "-r", action="store_true",
                       help="反转方向")

    # stop
    sub.add_parser("stop", help="发送停止指令")

    args = parser.parse_args()

    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.WARNING)

    motor = ATD5984(args.port)
    try:
        motor.open()
    except Exception as e:
        print(f"❌ 无法打开串口 {args.port}: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        if args.action == "config":
            motor.configure(mode=args.mode, speed=args.speed,
                            force=args.force, cycle=args.cycle)
            print(f"✓ 配置已发送: mode={args.mode} speed={args.speed} "
                  f"force={args.force} cycle={args.cycle}")

        elif args.action == "start":
            direction = 1 if args.reverse else 0
            motor.start(direction=direction)
            print(f"✓ 启动 ({'反转' if args.reverse else '正转'})")

        elif args.action == "stop":
            motor.stop()
            print("✓ 停止")

        elif args.action == "jog":
            direction = 1 if args.reverse else 0
            motor.jog(direction=direction)
            print(f"✓ 点动 ({'反转' if args.reverse else '正转'})")

    finally:
        motor.close()


if __name__ == "__main__":
    main()
