# TikTok recording setup (no test code in the mod)

1. `bash start.sh` – virtual display (1080x1920), test server with RCON, client that joins it. Needs `enable-rcon=true`, `rcon.port=25576`, `rcon.password=test`, `server-port=25566`, `online-mode=false` in `fabric/run/server.properties`, and in `fabric/run/options.txt`: `pauseOnLostFocus:false`. A resource pack with a transparent `textures/gui/sprites/hud/crosshair.png` hides the crosshair.
2. `bash bath_set.sh` / `bash garden_set.sh` – build the set and the camera (an invisible armor stand, tag `cam`, that the player spectates).
3. `python3 rec.py bath.json` – records every shot to `raw/<name>.mp4`. The world runs 6x slower while recording and the result is sped up 6x; the camera moves once per server tick and the client smooths it.
4. `python3 compose.py` – cuts the shots to the voice-over in `vo/` (sentence starts from `ffmpeg -af silencedetect`), adds the text, writes `out/`.

Run the scripts from a working folder with `raw/`, `vo/`, `tmp/`, `out/` next to them.

## Batch 16-19 (21-24 Dec)
- `mk.py` writes the shot lists (`living/kitchen/joyride/xmas.json`); `*_set.sh` build the sets.
- Cozy Kitchen and Joyride are loaded by putting their Fabric jars in `fabric/run/mods`.
- Dishes on a table are `item_display` entities lying flat (`Rotation:[180f,-90f]`, scale 0.5); feasts are blocks with `servings=1..4`.
- A vehicle "drives" by teleporting it every tick (`"move"` in a shot); the client smooths it.
- The voice-over is cut into sentences at its pauses and each sentence is placed at the start of its shot (`compose.py`).
- Voice: ElevenLabs voice id `cBTYF7NiJbR8Bvmdeuse`, model `eleven_v4`.
