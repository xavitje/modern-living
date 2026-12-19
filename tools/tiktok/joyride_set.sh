# Joyride: a parking strip at z 150 (vehicles face north, toward the camera) and a road along x = 2.5 for the drive-by.
v() { echo "summon joyride:$1 $2 -60 $3 {Tags:[\"veh\",\"$4\"],Rotation:[180f,0f],Color:\"$5\"}"; }
python3 rcon.py "time set noon" "kill @e[tag=veh]" "forceload add -32 128 47 191" "fill -14 -61 140 18 -61 152 minecraft:gray_concrete" "fill 1 -61 153 4 -61 185 minecraft:gray_concrete" \
"fill -14 -61 148 18 -61 148 minecraft:white_concrete" \
"$(v city_car 10 150.5 p_car light_blue)" "$(v pickup 6.5 150.5 p_pickup white)" "$(v motorbike 3.6 150.5 p_bike black)" "$(v scooter 2.0 150.5 p_scooter yellow)" \
"$(v quad -0.5 150.5 p_quad green)" "$(v golf_cart -3.5 150.5 p_golf white)" "$(v kart -6.0 150.5 p_kart red)" "$(v caravan -9.5 151 p_caravan white)" \
"$(v city_car 2.5 175 car1 red)" \
"tp @e[tag=cam] 2.5 -56 140 0 25" | grep -v "Changed the block\|Successfully filled\|Set the\|Marked\|Teleported\|already\|Killed\|No entity"
true
