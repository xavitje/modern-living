"""Cut the recorded shots to the voice-over and add the on-screen text.  python3 compose.py [name ...]  ->  out/<name>.mp4

Each segment starts when its sentence starts in the voice-over (times from ffmpeg silencedetect on the take used).
"""
import os, subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"

VIDEOS = {  # name: voice-over, total length, [(start, shot, hook text, label)]
    "14-modern-living-bathroom": ("vo/bath_a.mp3", 13.4, [
        (0.00, "b1", "Minecraft has no bathroom…", None),
        (2.75, "b2", "…so I made one", None),
        (4.26, "b3", None, "Bathtub you can fill"),
        (6.52, "b4", None, "Washing machine"),
        (8.42, "b5", None, "Shower · Toilet · Mirror cabinet"),
        (11.05, "b6", "Modern Living mod", "Free on CurseForge")]),
    "15-modern-living-garden": ("vo/garden_a.mp3", 13.5, [
        (0.00, "g1", "Your Minecraft backyard could look like this", None),
        (2.78, "g2", None, "Barbecue that really cooks"),
        (5.42, "g3", None, "Parasol opens & closes"),
        (7.88, "g4", None, "Chairs · Hedges · Lamps at night"),
        (11.55, "g5", "Which one would you build first?", "Modern Living mod · free")]),
}


def overlay(path, hook, label):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if hook:
        f, y = ImageFont.truetype(BOLD, 84), 270
        for line in textwrap.wrap(hook, 17):
            d.text(((W - d.textlength(line, font=f)) / 2, y), line, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
            y += 100
    if label:
        f = ImageFont.truetype(BOLD, 58 if len(label) < 26 else 46)
        w, y = d.textlength(label, font=f), 1300
        d.rounded_rectangle(((W - w) / 2 - 40, y - 18, (W + w) / 2 + 40, y + 92), 46, fill=(20, 22, 28, 220))
        d.text(((W - w) / 2, y), label, font=f, fill=(255, 255, 255))
    im.save(path)


def run(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args, check=True)


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout)


def build(name):
    vo, total, segs = VIDEOS[name]
    os.makedirs("tmp", exist_ok=True)
    os.makedirs("out", exist_ok=True)
    parts = []
    for i, (start, shot, hook, label) in enumerate(segs):
        length = (segs[i + 1][0] if i + 1 < len(segs) else total) - start
        src = f"raw/{shot}.mp4"
        assert dur(src) >= length - 0.02, (shot, dur(src), length)
        skip = dur(src) - length if i == len(segs) - 1 else 0  # the last shot ends on the first frame of the video (loop)
        overlay(f"tmp/{name}-{i}.png", hook, label)
        run(["-ss", f"{skip:.3f}", "-t", f"{length:.3f}", "-i", src, "-i", f"tmp/{name}-{i}.png", "-filter_complex",
             f"[0:v][1:v]overlay=0:0,fps={FPS},format=yuv420p", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", f"tmp/{name}-{i}.mp4"])
        parts.append(f"tmp/{name}-{i}.mp4")
    open(f"tmp/{name}.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    run(["-f", "concat", "-safe", "0", "-i", f"tmp/{name}.txt", "-i", vo, "-filter_complex", "[1:a]loudnorm=I=-15:TP=-1.5,apad[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"out/{name}.mp4"])
    print(f"out/{name}.mp4  {dur(f'out/{name}.mp4'):.2f}s")


if __name__ == "__main__":
    for n in sys.argv[1:] or VIDEOS:
        build(n)
