# Main board (KiCad)

Open `menacing-tentacle.kicad_pro` in KiCad 8 or 9 (the files are KiCad 7 format and
upgrade when saved). Design notes, GPIO map and open items:
[docs/spec/03-main-board.md](../docs/spec/03-main-board.md).

- `tentacle.kicad_sym`: project symbols (RP2354A, TPS56637, VL53L8CX, RM2, C8 inlet).
- `tentacle.pretty/`: project footprints (to be made before layout).
- `tools/gen_schematic.py`: the one-time generator that wrote the rev 0.1 schematic.
  Once the schematic is edited by hand, do not run it again: it overwrites the sheets.
