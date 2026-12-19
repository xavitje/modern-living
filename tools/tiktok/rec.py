"""Record shots through the camera armor stand (tag cam) that the client spectates.

The world runs K times slower while recording (software rendering is slow); the result is sped up K times, so
animations play at normal speed. The camera is moved once per server tick; the client smooths between ticks.
python3 rec.py <shots.json> [shot name ...]  ->  raw/<name>.mp4 (1080x1920, 30 fps)
"""
import json, os, socket, struct, subprocess, sys, time

K = 6          # slowdown while recording
LEAD = 1.5     # real seconds recorded before the move starts (cut off afterwards)
HERE = os.path.dirname(os.path.abspath(__file__))


class Rcon:
    def __init__(self):
        self.s = socket.create_connection(("localhost", 25576))
        self._send(3, "test")

    def _send(self, t, body):
        d = struct.pack("<ii", 1, t) + body.encode() + b"\0\0"
        self.s.sendall(struct.pack("<i", len(d)) + d)
        return self.s.recv(4096)[12:-2].decode(errors="replace")

    def cmd(self, c):
        return self._send(2, c)


def at(keys, t):
    """Camera (x, y, z, yaw, pitch) at video time t: smoothstep between keyframes [t, x, y, z, yaw, pitch]."""
    if t <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            u = u * u * (3 - 2 * u) if len(keys) > 2 else u  # a single move stays linear, so it never stalls
            return [a[i] + (b[i] - a[i]) * u for i in range(1, 6)]
    return keys[-1][1:]


def record(r, shot):
    name, dur = shot["name"], shot["dur"]
    for c in shot.get("pre", []):
        r.cmd(c)
    r.cmd("tp @e[tag=cam] %.3f %.3f %.3f %.2f %.2f" % tuple(shot["cam"][0][1:]))
    for sel, keys in shot.get("move", {}).items():
        r.cmd("tp %s %.3f %.3f %.3f %.2f %.2f" % (sel, *keys[0][1:]))
    time.sleep(4)
    raw = os.path.join(HERE, "raw", name + ".mkv")
    os.makedirs(os.path.dirname(raw), exist_ok=True)
    real = LEAD + dur * K + 1
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab", "-framerate", str(30 / K), "-video_size", "1080x1920",
                           "-i", ":78", "-t", f"{real:.2f}", "-c:v", "libx264", "-preset", "ultrafast", "-qp", "0", raw])
    time.sleep(LEAD)
    t0, events, step = time.time(), sorted(shot.get("events", [])), K / 20
    while True:
        t = (time.time() - t0) / K
        if t > dur + 0.2:
            break
        while events and events[0][0] <= t:
            r.cmd(events.pop(0)[1])
        r.cmd("tp @e[tag=cam] %.3f %.3f %.3f %.2f %.2f" % tuple(at(shot["cam"], t)))
        for sel, keys in shot.get("move", {}).items():  # anything else that moves (a vehicle driving past)
            r.cmd("tp %s %.3f %.3f %.3f %.2f %.2f" % (sel, *at(keys, t)))
        time.sleep(max(0, step - (time.time() - t0) % step))
    ff.wait()
    out = os.path.join(HERE, "raw", name + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-vf", f"setpts=PTS/{K},fps=30,trim=start={LEAD / K + 0.1:.3f},setpts=PTS-STARTPTS",
                    "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", out], check=True)
    os.remove(raw)
    print(out)


if __name__ == "__main__":
    shots = json.load(open(sys.argv[1]))
    r = Rcon()
    r.cmd(f"tick rate {20 / K:.3f}")
    for s in shots:
        if len(sys.argv) < 3 or s["name"] in sys.argv[2:]:
            record(r, s)
    r.cmd("tick rate 20")
