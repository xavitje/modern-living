"""Send commands to the test server over RCON: python3 rcon.py "cmd" ["cmd" ...]"""
import socket, struct, sys

def pkt(i, t, body):
    d = struct.pack("<ii", i, t) + body.encode() + b"\0\0"
    return struct.pack("<i", len(d)) + d

s = socket.create_connection(("localhost", 25576))
s.sendall(pkt(1, 3, "test")); s.recv(4096)
for c in sys.argv[1:]:
    s.sendall(pkt(2, 2, c))
    r = s.recv(4096)
    print(c[:60], "->", r[12:-2].decode(errors="replace")[:120])
