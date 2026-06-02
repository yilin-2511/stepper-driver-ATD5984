# ATD5984 步进电机驱动控制

![Python](https://img.shields.io/badge/python-3.9+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

ATD5984 单路迷你版步进电机驱动的 Python 控制库 & 工具集.

基于串口通讯协议 (115200 8N1, 20 字节定长帧),
支持多种工作模式, 可完全替代厂商提供的 Windows 调试软件.

## 快速开始

```bash
pip install pyserial
```

```python
from atd5984 import ATD5984

with ATD5984("/dev/ttyUSB0") as motor:
    motor.configure(mode="loop", speed=200, force=80, cycle=50)
    motor.start()
    # ... 跑一会儿
    motor.stop()
```

## CLI 工具

```bash
# 配置
python -m atd5984 config -p /dev/ttyUSB0 -m loop -s 200 -f 80 -c 50

# 启动 (正转/反转)
python -m atd5984 start -p /dev/ttyUSB0
python -m atd5984 start -p /dev/ttyUSB0 --reverse

# 停止
python -m atd5984 stop -p /dev/ttyUSB0

# 串口点动
python -m atd5984 jog -p /dev/ttyUSB0

# 显示调试日志
python -m atd5984 -v config -p /dev/ttyUSB0 -m loop -s 200 -f 80 -c 50
```

## 安装 (可选)

```bash
cd stepper-driver-atd5984
pip install .
# 之后可以直接: atd5984 config -p /dev/ttyUSB0 -m loop ...
```

## 项目结构

```
stepper-driver-atd5984/
├── atd5984/              # Python 控制库
│   ├── __init__.py       # 包入口
│   ├── __main__.py       # CLI 入口
│   └── driver.py         # 核心驱动
├── configs/              # 预设参数配置文件
│   ├── config1.txt       # 循环 240/70/60
│   ├── config2.txt       # 单向 152/177/157
│   ├── config3.txt       # 循环 126/160/76
│   └── config_old.txt    # 老版 循环 247/80/17
├── docs/
│   └── protocol.md       # 串口通讯协议说明
├── drivers/              # 串口驱动 (厂商官方)
│   ├── CH341SER.rar
│   └── CP210x_Windows_Win10_Drivers.zip
├── examples/
│   └── basic_usage.py    # 使用示例
├── pyproject.toml
├── LICENSE
└── README.md
```

## 驱动工作模式

| 值 | 名称 | 说明 |
|----|------|------|
| 1 | loop | 循环模式 |
| 2 | one_way | 单向模式 |
| 3 | servo | 舵机模式 |
| 4 | button_jog | 按键点动 |
| 5 | start | 启动 |
| 6 | stop | 停止 |
| 7 | serial_jog | 串口点动 |

## 预设配置说明

配置文件格式: `模式 速度 力度 周期` (每行一个值)

| 文件 | 模式 | 速度 | 力度 | 周期 |
|------|------|------|------|------|
| config1.txt | 循环 | 240 | 70 | 60 |
| config2.txt | 单向 | 152 | 177 | 157 |
| config3.txt | 循环 | 126 | 160 | 76 |
| config_old.txt | 循环 | 247 | 80 | 17 |

## 协议说明

详见 [docs/protocol.md](docs/protocol.md).

## 许可证

MIT License. 详见 [LICENSE](LICENSE).
