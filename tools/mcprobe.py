import os
import socket
import struct
import sys
import time

HOST = os.environ.get("NETTEST_HOST", "mcgraw-cavalier.tun.ply.gg")
PORT = int(os.environ.get("NETTEST_PORT", "9768"))


def varint(n: int) -> bytes:
    out = b""
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out += bytes([b | 0x80])
        else:
            out += bytes([b])
            return out


def mc_string(s: str) -> bytes:
    b = s.encode()
    return varint(len(b)) + b


def handshake(host: str, port: int, protocol: int = 767, next_state: int = 1) -> bytes:
    body = varint(0x00) + varint(protocol) + mc_string(host) + struct.pack(">H", port) + varint(next_state)
    return varint(len(body)) + body


def main() -> int:
    print(f"target {HOST}:{PORT} minecraft-java handshake from {os.uname().nodename}")
    try:
        s = socket.create_connection((HOST, PORT), timeout=15)
    except Exception as e:
        print(f"connect failed: {type(e).__name__}: {e}")
        return 2
    print("tcp connected")
    s.settimeout(12)
    pkt = handshake(HOST, PORT) + varint(1) + varint(0x00)
    try:
        s.sendall(pkt)
        print(f"mc handshake sent ({len(pkt)} bytes)")
    except Exception as e:
        print(f"send failed: {type(e).__name__}: {e}")
        return 3
    data = b""
    try:
        while len(data) < 16:
            chunk = s.recv(4096)
            if not chunk:
                print("peer closed connection")
                break
            data += chunk
    except socket.timeout:
        print("recv timeout")
    except Exception as e:
        print(f"recv failed: {type(e).__name__}: {e}")
    s.close()
    print(f"received {len(data)} bytes")
    if data:
        print("raw head:", data[:96].hex())
        try:
            print("text head:", data[:200].decode(errors="replace"))
        except Exception:
            pass
    print("RESULT:", "data flowed through tunnel" if data else "no data")
    return 0 if data else 4


if __name__ == "__main__":
    sys.exit(main())
