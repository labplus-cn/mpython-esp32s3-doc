# uwebsockets 实战示例：连接自定义 WebSocket 服务器
# 实现简单的设备远程控制功能
# 适用于 mPython 掌控板

from mpython import *
import network
import time
import ujson
from uwebsockets.client import connect

# 连接 WiFi
# connectWiFi("your_ssid", "your_password")

SERVER_URL = "ws://your-server.com/device/control"


def on_message(msg):
    """处理服务器下发的控制指令"""
    try:
        data = ujson.loads(msg)
        cmd = data.get("cmd", "")

        if cmd == "led_on":
            # 点亮 RGB LED
            rgb[0] = (255, 0, 0)  # 红色
            rgb.write()
            oled.DispChar("LED 已开启", 0, 0)
            oled.show()

        elif cmd == "led_off":
            # 关闭 RGB LED
            rgb[0] = (0, 0, 0)
            rgb.write()
            oled.DispChar("LED 已关闭", 0, 0)
            oled.show()

        elif cmd == "get_sensor":
            # 上报传感器数据
            report = {
                "type": "sensor_report",
                "temperature": 25.0,
                "light": 500
            }
            ws.send(ujson.dumps(report))

        elif cmd == "beep":
            # 蜂鸣器响一声
            music.play(music.POWER_ON)

    except Exception as e:
        print("解析指令失败:", e)


def send_heartbeat():
    """发送心跳包保持连接"""
    heartbeat = ujson.dumps({"type": "heartbeat", "device": "mPython"})
    ws.send(heartbeat)


# 主程序
ws = connect(SERVER_URL)
print("已连接到控制服务器")

oled.DispChar("WebSocket 已连接", 0, 0)
oled.show()

# 发送上线通知
ws.send(ujson.dumps({"type": "online", "device": "mPython"}))

last_heartbeat = time.time()

# 主循环：持续接收服务器指令
while True:
    try:
        msg = ws.recv()
        if msg:
            print("收到指令:", msg)
            on_message(msg)

        # 每30秒发送一次心跳
        if time.time() - last_heartbeat > 30:
            send_heartbeat()
            last_heartbeat = time.time()

    except Exception as e:
        print("连接异常:", e)
        # 尝试重连
        time.sleep(3)
        try:
            ws = connect(SERVER_URL)
            print("重连成功")
        except Exception:
            print("重连失败，继续重试...")
