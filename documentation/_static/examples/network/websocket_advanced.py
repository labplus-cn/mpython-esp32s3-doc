# uwebsockets 进阶示例：使用 SSL 加密连接 + 上下文管理器
# 适用于 mPython 掌控板

from mpython import *
import network
import time
import ujson
from uwebsockets.client import connect

# 连接 WiFi
# connectWiFi("your_ssid", "your_password")

# 示例1：使用 wss:// 加密连接
# ws = connect("wss://secure.websocket.server/socket")

# 示例2：使用上下文管理器（自动关闭连接）
# with connect("ws://echo.websocket.org") as ws:
#     ws.send("使用 with 语句")
#     print(ws.recv())

# 示例3：设置超时时间
ws = connect("ws://echo.websocket.org")
ws.settimeout(5.0)  # 5秒超时

try:
    ws.send("带超时的消息")
    msg = ws.recv()
    print("收到:", msg)
except Exception as e:
    print("接收超时或出错:", e)
finally:
    ws.close()

# 示例4：发送 JSON 数据
ws = connect("ws://echo.websocket.org")

data = {
    "device": "mPython",
    "temperature": 25.5,
    "humidity": 60
}
json_str = ujson.dumps(data)
ws.send(json_str)

reply = ws.recv()
print("服务器回复:", reply)

ws.close()

# 示例5：发送二进制数据
ws = connect("ws://echo.websocket.org")

# 发送二进制数据
binary_data = bytes([0x01, 0x02, 0x03, 0x04, 0x05])
ws.send(binary_data)

reply = ws.recv()
print("收到二进制数据:", reply)

ws.close()
