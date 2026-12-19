# Modern Living

Modern furniture that works, for Minecraft 26.4 on Fabric and NeoForge: 74 pieces for the living room, kitchen, bedroom, bathroom, study and garden. See `curseforge/description.md` for the full list.

## Building
- `python3 tools/generate.py` regenerates every model, blockstate, item, loot table, recipe, translation, texture and `Catalog.java` from one catalogue. Edit the catalogue there, never the generated files.
- `./gradlew build` (JDK 25) builds `fabric/build/libs` and `neoforge/build/libs`.

## Releasing
1. Bump `version` in `gradle.properties` and add `changelogs/<version>.md`.
2. Run the GitHub Action **Upload to CurseForge** (needs the repo secret `CURSEFORGE_TOKEN` and `PROJECT` in `tools/curseforge-upload.sh`).

`curseforge/` holds the project page: description, icon and gallery screenshots.
