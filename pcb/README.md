# Main board (KiCad)

Open `menacing-tentacle.kicad_pro` in KiCad 9 or later. The board file is KiCad 9
format; the schematic sheets are KiCad 7 format and upgrade when saved. Design notes, GPIO map and open items:
[docs/spec/03-main-board.md](../docs/spec/03-main-board.md).

- `tentacle.kicad_sym`: project symbols (RP2354A, TPS56637, VL53L8CX, RM2, C8 inlet).
- `menacing-tentacle.kicad_pcb`: only the RP2354A core power section is placed, copied
  from Raspberry Pi's RP2350A minimal design (grouped; see 03-main-board.md §3).
  Pull in everything else with Tools > Update PCB from Schematic.
- `tentacle.pretty/`: project footprints. `RP2350A_QFN-60_RPi`, `L_Abracon_AOTA-B201610`,
  `C_0402_RPi*`, `R_0402_RPi` and `Crystal_3225_RPi` are copied from Raspberry Pi's
  `RPI-RP2350A-MINIMAL_R4-S1` (MIT licence, Copyright (c) 2026 Raspberry Pi Ltd).
  The rest are still to be made.
- `tools/gen_schematic.py`: the one-time generator that wrote the rev 0.1 schematic.
  The sheets have since been edited by hand (L201 turned, C216/C217 removed, footprints
changed), so do not run it again: it would overwrite them.
