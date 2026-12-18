# Step 2b: Main board schematic

Status: rev 0.1 schematic; MCU core power section placed (2026-12-18)

The KiCad project is in [`pcb/`](../../pcb). The schematic is done; placement and
routing are left to Lenny. The power design follows
[02-power.md](02-power.md), with the changes listed below.

## 1. What changed since 02-power.md

| Item | 02-power.md | Schematic | Why |
|---|---|---|---|
| RP2354A core supply | (not covered) | On-chip switching regulator, copied from Raspberry Pi's *Hardware design with RP2350* minimal design | An external 1.1 V LDO would not save a JLC fee: the Abracon inductor and every 1.1 V LDO found are both Extended parts |
| 1.8 V rail | (none) | AP2112K-1.8 from 3.3 V | VL53L8CX needs 1.8 V on CORE_1V8, and IOVDD only accepts 1.2 V or 1.8 V |
| I2C to the sensors | direct | BSS138 level shifters, 3.3 V to 1.8 V | Follows from the 1.8 V IOVDD |
| 74AHCT245 servo buffer | DNP footprint | Left out | Short runs to servos in the base; add back if a servo ignores 3.3 V pulses |

## 2. Sheets

| Sheet | Contents |
|---|---|
| `power.kicad_sch` | C8 inlet, fuse, MOV (DNP), IRM-60-12, 12 V shunt + INA180A2, servo rails A and B (TPS56637), 5 V (AP63205), 3.3 V (AP63203, diode-OR of 12 V and VBUS), 1.8 V (AP2112K-1.8) |
| `mcu.kicad_sch` | RP2354A, core regulator, decoupling, 12 MHz crystal, RUN and BOOTSEL buttons, SWD (JST-SH, Debug Probe pinout), USB-C with ESD, DNP QSPI CS1 flash or PSRAM, RM2, status LED, expansion header |
| `io.kicad_sch` | 6 tendon servo headers, cam servo header, cam switch, LED eye driver, I2C level shift, on-board VL53L8CX, two satellite connectors |

Every pin connects to its net through a global label, so the sheets are a complete
netlist but not a tidy drawing. Rearrange them freely in Eeschema.

## 3. RP2354A core regulator (Raspberry Pi reference values)

From the RP2350 minimal design in *Hardware design with RP2350*:

| Ref | Value | Connection |
|---|---|---|
| L201 | 3.3 µH Abracon AOTA-B201610S3R3-101-T | VREG_LX to DVDD (+1V1). Pin 1 (the dot) is on +1V1, as in Raspberry Pi's layout |
| C201 | 4.7 µF X5R 0402 | VREG_VIN, right at the pin |
| C202 | 4.7 µF X5R 0402 | Regulator output (+1V1) |
| R201 + C203 | 33 Ω + 4.7 µF | RC filter from 3.3 V into VREG_AVDD |
| C220–C222 | 100 nF | DVDD pins |
| C210–C215, C218 | 100 nF | IOVDD pins 1, 11, 20, 30, 38; pin 45 shared with ADC_AVDD (C215); QSPI_IOVDD (C218). USB_OTP_VDD has no cap of its own, as in the reference |
| Y201, C230/C231, R230 | 12 MHz ABM8-272-T3, 15 pF, 1 kΩ on XOUT | Crystal |
| R242/R243 | 27 Ω | USB D+/D−, close to the chip |
| SW202 + R231 | BOOTSEL, 1 kΩ to QSPI_SS | R232 (10 kΩ pull-up) is DNF, as in the reference |

VREG_FB connects to DVDD, and VREG_PGND returns directly to its own pin.

### Placement (done, 2026-12-18)

`menacing-tentacle.kicad_pcb` holds only these 20 parts, in a group named
"RP2354A core power", at the exact positions and rotations of Raspberry Pi's
`RPI-RP2350A-MINIMAL_R4-S1` board (U201 at 100, 100 as in the reference; move the
group as a whole). Their footprints are Raspberry Pi's own, copied into
`tentacle.pretty` (MIT licence). Every pad was checked to land on the same net as
in the reference.

| Ours | RPi ref | | Ours | RPi ref |
|---|---|---|---|---|
| U201 | U1 | | C210 | C13 |
| L201 | L1 | | C211 | C15 |
| C201 (VREG_VIN) | C6 | | C212 | C18 |
| C202 (+1V1 out) | C7 | | C213 | C16 |
| C203 (VREG_AVDD) | C9 | | C214 | C14 |
| R201 | R3 | | C215 | C17 |
| C220 | C8 | | C218 | C12 |
| C221 | C10 | | Y201 | X1 |
| C222 | C11 | | C230 / C231 | C3 / C4 |
| | | | R230 | R2 |

Not copied: tracks, vias and copper zones. In the reference the regulator corner
(VREG_LX, +1V1, GND) is partly made of copper pours, so copy those too if you want
the corner identical.

## 4. GPIO map

| GPIO | Net | Use |
|---|---|---|
| 0 | QSPI_CS1 | XIP CS1 for the optional flash/PSRAM (10 kΩ pull-up fitted) |
| 1 | EXP1 | Expansion header |
| 2–7 | SERVO1–6_PWM | Tendon servos (PWM slices 1–3) |
| 8 | CAM_PWM | Cam servo (PWM slice 4A) |
| 9 | CAM_HOME | Cam "cocked" switch, 10 kΩ pull-up + RC |
| 10, 11, 12 | EN_A, EN_B, EN_5V | Rail enables (100 kΩ pull-downs: rails off at boot) |
| 13, 14 | PG_A, PG_B | Servo rail power-good |
| 15 | MAINS_OK | 12 V present (100k/33k divider) |
| 16, 17 | SDA_3V3, SCL_3V3 | I2C0 to the ToF sensors via level shifters |
| 18, 19, 20 | LPN1–3 | Sensor LPn, open-drain (drive low or float; 47 kΩ to 1.8 V) |
| 21 | EYE_EN | LED eye MOSFET |
| 22 | STATUS_LED | Green status LED |
| 23, 24, 25, 29 | WL_ON, WL_DATA, WL_CS, WL_CLK | RM2, same as Pico 2 W |
| 26 | ISENSE | INA180A2 output (ADC0) |
| 27, 28 | VSA_SENSE, VSB_SENSE | Servo rail voltages through 20k/10k (ADC1, ADC2) |

## 5. Flash budget (2 MB in package)

| Region | Size |
|---|---|
| Firmware slot A | 768 KB |
| Firmware slot B (A/B over-the-air update with rollback, native in the RP2350 bootrom) | 768 KB |
| LittleFS for choreography routines and settings | 512 KB |

A C/C++ firmware with Wi-Fi and a small web or websocket server is typically
400–700 KB (an estimate). A choreography keyframe is about 16 bytes, so a 30 s
routine at 20 keyframes/s is about 10 KB. If the firmware outgrows its slot, fit U250
(W25Q128JVS, 16 MB, or an APS6404L PSRAM) on CS1 without a board respin.

## 6. Before layout (open items)

- **Custom footprints to make** in `pcb/tentacle.pretty`: TPS56637 RPA (VQFN-HR-10,
  3 × 3 mm), VL53L8CX LGA16, RM2 (21 castellated pads, 1.5 mm pitch, antenna
  keep-out), right-angle PCB C8 inlet (pick the LCSC part first). The RP2354A,
  Abracon inductor and core passives now use Raspberry Pi's footprints.
- **ERC (KiCad 9.0.9): 0 errors, 10 warnings.** 3 are footprints still to make
  (C8 inlet, RM2, VL53L8CX) and 7 are embedded symbols that differ from KiCad 9's
  library copies (cosmetic). The W25Q footprint name was fixed to KiCad 9's
  `SOIC-8_5.3x5.3mm_P1.27mm`.
- **RP2354A thermal-pad vias are 0.25 mm drills** (Raspberry Pi's footprint). JLCPCB
  lists 0.3 mm as the minimum via hole on 2-layer boards, so either confirm 0.25 mm
  with JLC (it may cost extra) or enlarge them to 0.3 mm. The project's minimum hole
  rule is set to 0.25 mm to match the reference for now.
- **TPS56637 feed-forward (R113/C114, R133/C134):** placed as 20 kΩ + 150 pF in series
  across the upper feedback resistor. Check against the datasheet's reference design
  before ordering.
- **LPn pull-down at boot:** RP2350 GPIOs reset with pull-downs, which fight the 47 kΩ
  pull-ups to 1.8 V. Firmware must disable the pad pulls on GPIO18–20 before talking
  to the sensors.
- **VL53L8CX INT** is pulled up to 1.8 V but not wired to the MCU (a 1.8 V high is
  below the RP2350's 3.3 V input threshold). Firmware polls instead.
- **Satellites** (breakaway panels) are not drawn yet. Each needs a VL53L8CX, its
  decoupling, and 47 kΩ pull-ups on LPn, INT, SYNC, plus pull-downs on SPI_I2C_N and NCS.
