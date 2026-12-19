"""Cut the recorded shots to the voice-over and add the on-screen text.  python3 compose.py [name ...]  ->  out/<name>.mp4

Each segment starts when its sentence starts in the voice-over (times from ffmpeg silencedetect on the take used).
"""
import os, subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"

# name: (voice-over, total length, [(start, shot, hook text, label, (from, to) of this sentence in the voice-over)])
# The sentences are cut out of the voice-over at its pauses and placed at each segment's start, so the pace is ours.
VIDEOS = {
    "14-modern-living-bathroom": ("vo/bath_a.mp3", 13.4, [
        (0.00, "b1", "Minecraft has no bathroom…", None, (0, 99)),
        (2.75, "b2", "…so I made one", None, None),
        (4.26, "b3", None, "Bathtub you can fill", None),
        (6.52, "b4", None, "Washing machine", None),
        (8.42, "b5", None, "Shower · Toilet · Mirror cabinet", None),
        (11.05, "b6", "Modern Living mod", "Free on CurseForge", None)]),
    "15-modern-living-garden": ("vo/garden_a.mp3", 13.5, [
        (0.00, "g1", "Your Minecraft backyard could look like this", None, (0, 99)),
        (2.78, "g2", None, "Barbecue that really cooks", None),
        (5.42, "g3", None, "Parasol opens & closes", None),
        (7.88, "g4", None, "Chairs · Hedges · Lamps at night", None),
        (11.55, "g5", "Which one would you build first?", "Modern Living mod · free", None)]),
    "16-modern-living-tv": ("vo/living.mp3", 12.9, [
        (0.0, "l1", "Minecraft TVs don't work…", None, (0, 1.76)),
        (2.3, "l2", "…this one does", None, (2.08, 2.97)),
        (3.6, "l3", None, "3 channels, one click", (3.13, 4.71)),
        (6.0, "l4", None, "Sofas that join together", (4.93, 6.67)),
        (8.4, "l5", None, "Lamps you can switch on", (6.84, 8.22)),
        (10.6, "l6", "Modern Living mod", "Free on CurseForge", (8.36, 10.3))]),
    "17-cozy-kitchen-dishes": ("vo/kitchen.mp3", 12.7, [
        (0.0, "k1", "Minecraft food is boring…", None, (0, 1.70)),
        (2.1, "k2", "…so I added 31 dishes", None, (1.99, 4.33)),
        (4.8, "k3", None, "Pizza, slice by slice", (4.60, 6.63)),
        (7.2, "k4", None, "Apple pie", (6.85, 7.65)),
        (8.5, "k5", None, "Pancakes", (7.91, 8.71)),
        (9.8, "k6", None, "Burgers", (8.84, 9.68)),
        (11.1, "k7", "What should I add next?", "Cozy Kitchen mod · free", (9.89, 11.0))]),
    "18-joyride-never-walk": ("vo/joyride.mp3", 11.0, [
        (0.0, "j1", "POV: you never walk in Minecraft again", None, (0, 2.57)),
        (3.0, "j2", None, "Cars", (3.08, 3.70)),
        (4.3, "j3", None, "Motorbikes", (3.93, 4.73)),
        (5.6, "j4", None, "A quad", (4.87, 5.49)),
        (6.9, "j5", None, "Even a caravan", (5.70, 6.72)),
        (8.6, "j6", "Which one are you driving?", "Joyride Vehicles mod · free", (7.05, 8.17))]),
    "19-christmas-dinner": ("vo/xmas.mp3", 11.7, [
        (0.0, "x1", "Christmas dinner in Minecraft", None, (0, 1.74)),
        (2.2, "x2", None, "A real dining table", (2.04, 3.60)),
        (4.2, "x3", None, "Pizza", (3.88, 4.55)),
        (5.3, "x4", None, "Apple pie", (4.63, 5.61)),
        (6.6, "x5", None, "Soup", (5.70, 6.11)),
        (7.7, "x6", None, "Lights on", (6.53, 7.32)),
        (8.8, "x7", None, "Fire going", (7.40, 8.31)),
        (10.2, "x8", "Who are you inviting?", "Modern Living + Cozy Kitchen", (8.64, 9.55))]),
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
    for i, (start, shot, hook, label, _) in enumerate(segs):
        length = (segs[i + 1][0] if i + 1 < len(segs) else total) - start
        src = f"raw/{shot}.mp4"
        assert dur(src) >= length - 0.02, (shot, dur(src), length)
        skip = dur(src) - length if i == len(segs) - 1 else 0  # the last shot ends on the first frame of the video (loop)
        overlay(f"tmp/{name}-{i}.png", hook, label)
        run(["-ss", f"{skip:.3f}", "-t", f"{length:.3f}", "-i", src, "-i", f"tmp/{name}-{i}.png", "-filter_complex",
             f"[0:v][1:v]overlay=0:0,fps={FPS},format=yuv420p", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", f"tmp/{name}-{i}.mp4"])
        parts.append(f"tmp/{name}-{i}.mp4")
    open(f"tmp/{name}.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    says = [(seg[0], seg[4]) for seg in segs if seg[4]]
    cut = ";".join(f"[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,adelay={int(start * 1000)}:all=1[s{i}]" for i, (start, (a, b)) in enumerate(says))
    mix = "".join(f"[s{i}]" for i in range(len(says))) + f"amix=inputs={len(says)}:normalize=0,loudnorm=I=-15:TP=-1.5,apad[a]"
    run(["-f", "concat", "-safe", "0", "-i", f"tmp/{name}.txt", "-i", vo, "-filter_complex", cut + ";" + mix,
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", f"out/{name}.mp4"])
    print(f"out/{name}.mp4  {dur(f'out/{name}.mp4'):.2f}s")


if __name__ == "__main__":
    for n in sys.argv[1:] or VIDEOS:
        build(n)
