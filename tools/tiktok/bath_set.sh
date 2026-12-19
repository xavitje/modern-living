# The bathroom set: interior x 0..4, z 40..45, floor y -61, camera looks south (+z); +x is on the left of the picture.
M=modernliving
python3 rcon.py "gamemode spectator Tester" "time set noon" "weather clear" "gamerule advance_time false" "gamerule advance_weather false" "forceload add -16 16 31 63" \
"fill -3 -61 34 7 -61 47 minecraft:smooth_quartz" \
"fill -1 -61 39 5 -56 46 minecraft:white_concrete hollow" "fill 0 -60 39 4 -57 39 minecraft:air" \
"fill -1 -60 40 -1 -60 46 minecraft:light_gray_concrete" "fill 5 -60 40 5 -60 46 minecraft:light_gray_concrete" "fill 0 -60 46 4 -60 46 minecraft:light_gray_concrete" \
"fill 0 -61 40 4 -61 45 minecraft:polished_andesite" \
"setblock 0 -60 43 $M:bathtub[facing=east,link=right,mode=1]" "setblock 0 -60 44 $M:bathtub[facing=east,link=left,mode=1]" \
"setblock 1 -60 43 $M:bath_mat[facing=east]" "setblock 0 -58 41 $M:towel_rail[facing=east]" \
"setblock 4 -60 42 $M:washing_machine[facing=west,mode=0]" "setblock 4 -60 41 $M:kitchen_cabinet_white[facing=west]" "setblock 4 -59 41 $M:plant_snake[facing=west]" \
"setblock 4 -60 45 $M:shower[facing=north,half=lower,mode=1]" "setblock 4 -59 45 $M:shower[facing=north,half=upper,mode=1]" \
"setblock 2 -60 45 $M:bathroom_sink[facing=north,mode=0]" "setblock 2 -58 45 $M:mirror_cabinet[facing=north]" \
"setblock 1 -60 45 $M:toilet[facing=north]" "setblock 0 -60 45 $M:plant_monstera[facing=north]" \
"setblock 2 -57 42 $M:ceiling_lamp[facing=north,mode=1]" "setblock 3 -58 45 $M:wall_light[facing=north,mode=1]" "setblock 1 -58 45 $M:wall_light[facing=north,mode=1]" \
"kill @e[tag=cam]" "summon minecraft:armor_stand 2.5 -58.5 36.2 {Tags:[\"cam\"],Invisible:1b,NoGravity:1b,Marker:1b,Rotation:[0f,4f]}" \
"spectate @e[tag=cam,limit=1] Tester" | grep -v "Changed the block\|Successfully filled\|Set the\|Game rule\|Marked\|Set Tester"
