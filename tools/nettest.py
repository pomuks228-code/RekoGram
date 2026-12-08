import os
import socket
import struct
import subprocess
import sys
import time

HOST = os.environ.get("NETTEST_HOST", "mcgraw-cavalier.tun.ply.gg")
PORT = int(os.environ.get("NETTEST_PORT", "9768"))
DC_ID = int(os.environ.get("NETTEST_DC", "2"))


def aes_ctr(key: bytes, iv: bytes, data: bytes) -> bytes:
    p = subprocess.run(
        ["openssl", "enc", "-aes-256-ctr", "-K", key.hex(), "-iv", iv.hex(), "-nopad"],
        input=data,
        capture_output=True,
    )
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode())
    return p.stdout


def make_handshake():
    pq_nonce = os.urandom(16)
    while True:
        n = bytearray(os.urandom(64))
        if n[0] == 0xEF:
            continue
        if bytes(n[:4]) in (b"HEAD", b"POST", b"GET ", b"OPTI", b"\xee" * 4):
            continue
        if n[4:8] == b"\x00" * 4:
            continue
        break
    n[56:60] = b"\xef\xef\xef\xef"
    n[60:62] = struct.pack(">H", DC_ID)
    n[62:64] = os.urandom(2)
    ek, eiv = bytes(n[8:40]), bytes(n[40:56])
    tmp = bytes(n[55:7:-1])
    dk, div = tmp[:32], tmp[32:48]
    body = struct.pack("<I", 0xBE7E8EF1) + pq_nonce
    payload = b"\x00" * 8 + struct.pack("<Q", int(time.time() * 2**32) & ~3)
    payload += struct.pack("<I", len(body)) + body
    abr = bytes([len(payload) // 4]) + payload
    stream = aes_ctr(ek, eiv, bytes(n) + abr)
    return bytes(n[:56]) + stream[56:64] + stream[64:], dk, div, pq_nonce


def main() -> int:
    print(f"target {HOST}:{PORT} from {os.uname().nodename}")
    try:
        s = socket.create_connection((HOST, PORT), timeout=15)
    except Exception as e:
        print(f"connect failed: {type(e).__name__}: {e}")
        return 2
    print("tcp connected")
    s.settimeout(15)
    pkt, dk, div, pq_nonce = make_handshake()
    try:
        s.sendall(pkt)
        print("handshake sent")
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
    if not data:
        print("RESULT: no data")
        return 4
    print("raw head:", data[:48].hex())
    plain = aes_ctr(dk, div, data)
    print("plain head:", plain[:48].hex())
    ok = struct.pack("<I", 0x05162463) in plain and pq_nonce in plain
    print("RESULT:", "resPQ OK - tunnel WORKS" if ok else "reply is not resPQ")
    return 0 if ok else 5


if __name__ == "__main__":
    sys.exit(main())
