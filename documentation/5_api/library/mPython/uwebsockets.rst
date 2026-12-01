.. _uwebsockets:

.. module:: uwebsockets
   :synopsis: WebSocket 客户端，支持 ws:// 和 wss:// 协议

:mod:`uwebsockets` --- WebSocket 客户端
========================================

``uwebsockets`` 是一个轻量级的 WebSocket 客户端库，用于在 MicroPython 环境中建立 WebSocket 连接，
实现与服务器之间的全双工实时通信。支持 ``ws://`` 和 ``wss://``（SSL 加密）两种协议。

WebSocket 协议简介
------------------

WebSocket 是一种在单个 TCP 连接上进行全双工通信的协议（RFC 6455）。与 HTTP 不同，WebSocket 允许服务器主动向客户端推送数据，
无需客户端反复轮询，适用于实时数据推送、聊天、远程控制等场景。

WebSocket 通信流程：

1. 客户端通过 HTTP 握手请求建立连接
2. 连接建立后，双方可随时发送和接收数据
3. 任一方可以主动关闭连接

模块结构
--------

``uwebsockets`` 模块包含两个子模块：

- ``uwebsockets.protocol`` — WebSocket 协议核心实现（帧读写、消息收发、连接管理）
- ``uwebsockets.client`` — WebSocket 客户端，封装了握手连接过程

快速开始
--------

.. code-block:: python

    from uwebsockets.client import connect

    # 连接到 WebSocket 服务器
    ws = connect("ws://echo.example.com/ws")

    # 发送文本消息
    ws.send("Hello, WebSocket!")

    # 接收消息
    message = ws.recv()
    print("收到:", message)

    # 关闭连接
    ws.close()


URL 格式
--------

支持的 URL 格式：

- ``ws://host[:port][/path]`` — 普通 WebSocket 连接（默认端口 80）
- ``wss://host[:port][/path]`` — SSL 加密 WebSocket 连接（默认端口 443）

示例：

.. code-block:: python

    "ws://192.168.1.100:8080/ws"
    "wss://api.example.com/socket"
    "ws://echo.websocket.org"


API 参考
--------

connect 函数
~~~~~~~~~~~~

.. function:: connect(uri, uri_path='', file_path='')

    连接到指定的 WebSocket 服务器，完成 HTTP 握手后返回 ``WebsocketClient`` 对象。

    - ``uri`` — WebSocket 服务器地址，格式为 ``ws://...`` 或 ``wss://...``
    - ``uri_path`` — （可选）自定义请求路径，覆盖 URL 中的 path 部分。用于鉴权参数拼接在 path 中的场景
    - ``file_path`` — （可选）指定本地文件路径，接收到的数据将自动写入该文件（用于音频等大文件接收场景）
    - **返回值** — ``WebsocketClient`` 对象

Websocket 类
~~~~~~~~~~~~

.. class:: Websocket(sock, file_path='')

    WebSocket 协议的底层实现类，封装了帧的读写和连接管理。通常不直接使用，而是通过 ``connect()`` 函数获取实例。

    .. method:: send(buf)

        发送数据到 WebSocket 服务器。

        - ``buf`` — 要发送的数据。若为 ``str`` 类型，自动编码为 UTF-8 并以文本帧发送；若为 ``bytes`` 类型，以二进制帧发送

        .. code-block:: python

            # 发送文本
            ws.send("hello")

            # 发送二进制数据
            ws.send(b'\x01\x02\x03')

    .. method:: recv()

        接收来自服务器的消息。该方法会阻塞直到收到数据帧或连接关闭。

        - **返回值** — 文本消息返回 ``bytes``（UTF-8 编码）；二进制消息返回 ``bytes``；连接关闭时返回 ``None`` 或空字符串 ``''``

        .. code-block:: python

            msg = ws.recv()
            if msg:
                print("收到:", msg)

        .. note::

            该方法会自动处理 Ping/Pong 控制帧。收到 Ping 帧时会自动回复 Pong。

    .. method:: close(code=1000, reason='')

        关闭 WebSocket 连接。会向服务器发送关闭帧后再断开底层 TCP 连接。

        - ``code`` — 关闭状态码，默认 ``1000``（正常关闭）
        - ``reason`` — 关闭原因描述字符串

        .. code-block:: python

            ws.close()
            ws.close(1001, "going away")

    .. method:: settimeout(timeout)

        设置底层 socket 的超时时间（单位：秒）。

        - ``timeout`` — 超时时间

        .. code-block:: python

            ws.settimeout(5.0)

    .. method:: read_frame(max_size=None)

        从 socket 读取一个 WebSocket 帧（底层方法）。

        - **返回值** — 元组 ``(fin, opcode, data)``

          - ``fin`` — 是否为最终帧（bool）
          - ``opcode`` — 操作码（int）
          - ``data`` — 帧数据（bytes）

    .. method:: write_frame(opcode, data=b'')

        向 socket 写入一个 WebSocket 帧（底层方法）。

        - ``opcode`` — 操作码
        - ``data`` — 帧数据


上下文管理器支持
~~~~~~~~~~~~~~~~

``Websocket`` 对象支持 ``with`` 语句，退出时自动关闭连接：

.. code-block:: python

    with connect("ws://echo.example.com/ws") as ws:
        ws.send("hello")
        print(ws.recv())
    # 离开 with 块后自动关闭


关闭状态码
----------

以下是 RFC 6455 定义的标准关闭状态码：

==================  =====  ==============
名称                 代码    说明
==================  =====  ==============
CLOSE_OK            1000   正常关闭
CLOSE_GOING_AWAY    1001   端点离开（如服务器关闭）
CLOSE_PROTOCOL_ERROR 1002  协议错误
CLOSE_DATA_NOT_SUPPORTED 1003  收到不支持的数据类型
CLOSE_BAD_DATA      1007   数据内容与类型不一致
CLOSE_POLICY_VIOLATION 1008 违反策略
CLOSE_TOO_BIG       1009   消息过大
CLOSE_MISSING_EXTN  1010   缺少扩展
CLOSE_BAD_CONDITION 1011   意外情况
==================  =====  ==============

示例
----

基础示例：连接 WebSocket 服务器并收发消息

.. literalinclude:: /_static/examples/network/websocket_echo.py
    :caption: WebSocket Echo 示例
    :linenos:

进阶示例：SSL 加密连接、超时设置、JSON 和二进制数据收发

.. literalinclude:: /_static/examples/network/websocket_advanced.py
    :caption: WebSocket 进阶示例
    :linenos:

实战示例：设备远程控制（心跳保活 + 指令解析 + 断线重连）

.. literalinclude:: /_static/examples/network/websocket_remote_control.py
    :caption: WebSocket 远程控制示例
    :linenos:


异常类
------

.. exception:: NoDataException

    当 socket 中没有可读取的数据时抛出。

.. exception:: ConnectionClosed

    当连接已关闭时抛出。


注意事项
--------

1. **WiFi 连接**：使用 WebSocket 前需确保已连接 WiFi，可使用 ``mpython`` 模块的 ``connectWiFi()`` 函数。
2. **内存限制**：MicroPython 设备内存有限，接收大消息时可能触发 ``MemoryError``，模块会自动关闭连接并返回。
3. **阻塞行为**：``recv()`` 是阻塞调用，如需非阻塞可使用 ``settimeout()`` 设置超时。
4. **SSL 支持**：使用 ``wss://`` 协议时会自动进行 SSL 握手，需确保设备支持 SSL。
5. **自定义路径**：某些服务器 API 需要在 URL path 中携带鉴权参数，可使用 ``uri_path`` 参数覆盖默认路径。


操作码参考
----------

=========  =====  ==============
名称        代码    说明
=========  =====  ==============
OP_CONT     0x0    延续帧（分片消息）
OP_TEXT     0x1    文本帧
OP_BYTES    0x2    二进制帧
OP_CLOSE    0x8    连接关闭
OP_PING     0x9    Ping 控制帧
OP_PONG     0xa    Pong 控制帧
=========  =====  ==============
