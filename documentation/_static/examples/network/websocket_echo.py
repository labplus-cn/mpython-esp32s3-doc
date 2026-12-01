# uwebsockets 基础示例：连接 WebSocket 服务器并收发消息
# 适用于 mPython 掌控板

from mpython import *
import network
import time
from uwebsockets.client import connect

# 连接 WiFi（请根据实际情况修改）
# connectWiFi("your_ssid", "your_password")

# 连接到 WebSocket Echo 服务器
# 该服务器会将收到的消息原样返回
ws = connect("ws://echo.websocket.org")
print("WebSocket 连接成功！")

# 发送文本消息
ws.send("Hello, mPython!")
print("已发送消息")

# 接收服务器返回的消息
message = ws.recv()
print("收到回复:", message)

# 发送多条消息
for i in range(3):
    msg = "消息 %d" % i
    ws.send(msg)
    time.sleep(0.5)
    reply = ws.recv()
    print("收到:", reply)

# 关闭连接
ws.close()
print("连接已关闭")
