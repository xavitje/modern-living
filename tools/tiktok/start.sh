# Test server + vertical client (1080x1920) on a virtual display, for recording.
export JAVA_HOME=/opt/jdk25 PATH=/opt/jdk25/bin:$PATH
cd /home/claude/modern-living
pkill -9 -f "KnotClient|KnotServer|Xvfb" 2>/dev/null; sleep 1
(nohup Xvfb :78 -screen 0 1080x1920x24 +extension GLX +render -noreset > /tmp/xvfb78.log 2>&1 &)
sed -i 's/^white-list=.*/white-list=false/' fabric/run/server.properties
: > /home/claude/tiktok/server.log
(nohup ./gradlew :fabric:runServer --args=nogui > /home/claude/tiktok/server.log 2>&1 &)
for i in $(seq 1 80); do grep -q "Done (" /home/claude/tiktok/server.log && break; sleep 3; done
export DISPLAY=:78 LIBGL_ALWAYS_SOFTWARE=1 SDL_VIDEO_FORCE_EGL=1 SDL_VIDEO_X11_FORCE_EGL=1
(nohup ./gradlew :fabric:runClient --args="--quickPlayMultiplayer localhost:25566 --username Tester --width 1080 --height 1920" > /home/claude/tiktok/client.log 2>&1 &)
for i in $(seq 1 80); do grep -q "Tester joined the game" /home/claude/tiktok/server.log && break; sleep 3; done
grep "Done (\|joined the game" /home/claude/tiktok/server.log | tail -2
