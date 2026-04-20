"""
GhPython component script: receive UDP JSON pinch packets.

Inputs:
    run: bool
    port: int (e.g. 5055)

Outputs:
    pinch: bool
    x: float
    y: float
    z: float
    confidence: float
    raw: str
"""

import json
import socket
import scriptcontext as sc

KEY_SOCKET = "pinch_udp_socket"
KEY_LAST = "pinch_udp_last"

if run:
    if KEY_SOCKET not in sc.sticky:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", int(port)))
        sock.setblocking(False)
        sc.sticky[KEY_SOCKET] = sock
        sc.sticky[KEY_LAST] = {
            "pinch": False,
            "x": 0.5,
            "y": 0.5,
            "z": 0.0,
            "confidence": 0.0,
        }

    sock = sc.sticky[KEY_SOCKET]
    last = sc.sticky[KEY_LAST]

    while True:
        try:
            data, _addr = sock.recvfrom(4096)
        except Exception:
            break
        try:
            msg = json.loads(data.decode("utf-8"))
            last = msg
        except Exception:
            pass

    sc.sticky[KEY_LAST] = last

    pinch = bool(last.get("pinch", False))
    x = float(last.get("x", 0.5))
    y = float(last.get("y", 0.5))
    z = float(last.get("z", 0.0))
    confidence = float(last.get("confidence", 0.0))
    raw = json.dumps(last)

else:
    if KEY_SOCKET in sc.sticky:
        try:
            sc.sticky[KEY_SOCKET].close()
        except Exception:
            pass
        del sc.sticky[KEY_SOCKET]

    pinch = False
    x = 0.5
    y = 0.5
    z = 0.0
    confidence = 0.0
    raw = "{}"
