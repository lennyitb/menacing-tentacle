# Step 2a: HV servo power circuit

Status: draft for review (2026-12-18)

This spec replaces the USB-C power plan in section 6 of
[01-mechanism-and-parts.md](01-mechanism-and-parts.md). Power now comes from mains
through an IEC inlet and a certified AC/DC module soldered to the main board, and the
servos run on regulated high-voltage (HV) rails. USB-C stays, for flashing and
debugging only.

## 1. Summary

An IEC C8 inlet (it takes a standard C7 "figure-8" cord) feeds a fuse and a Mean Well
IRM-60-12, a 60 W, 12 V encapsulated AC/DC module certified to IEC/UL 62368-1. The
12 V bus then feeds:

- **Two 6 A servo rails** (TPS56637 bucks), one per tentacle bend section, set to
  **7.4 V** for HV servos. One resistor changes either rail to 6.0 V, so the same
  board also runs MG90S servos.
- **A 5 V, 2 A rail** (AP63205) for the cam servo (FS90R is a 4.8–6 V part) and an
  optional LED eye.
- **A 3.3 V, 2 A rail** (AP63203) for the RP2354A, RM2 and VL53L8CX sensors. Its input
  is diode-ORed from 12 V and USB VBUS, so the logic runs and can be flashed without
  mains.

The MCU switches every servo rail on and off (enable pins pulled low by default, so
nothing twitches at plug-in) and measures total input current with an INA180 on the
12 V bus. The supercap and USB-PD ideas are dropped: 60 W of mains power makes them
unnecessary.

```
 C7 cord
   │
 [C8 inlet]─[F1 T3.15A]─[IRM-60-12]══ 12 V bus ══╦═[INA180 shunt]
  primary (mains) zone  │ 8 mm creepage + slot   ║
                                                 ╠═[TPS56637 A]→ VSERVO_A 7.4 V 6 A → 3 tendon servos (section 1)
                                                 ╠═[TPS56637 B]→ VSERVO_B 7.4 V 6 A → 3 tendon servos (section 2)
                                                 ╠═[AP63205]───→ 5 V 2 A → cam servo FS90R, LED eye
                                                 ╚═[D]─┐
 USB-C VBUS ─────────────────────────────────────[D]──┴[AP63203]→ 3.3 V 2 A → RP2354A, RM2, VL53L8CX ×2–3
```

## 2. HV servo choice and power budget

| Servo | Rail | Stall torque | Speed | Price | Notes |
|---|---|---|---|---|---|
| [EMAX ES09MD HV](https://alofthobbies.com/products/emax-es09md-hv-servo-3-1kg-43-0-oz-in-0-12-sec-13-3-grams) | 7.4 V (6.0–8.4 V) | 2.3 kg·cm at 6.0 V; 2.6–3.1 kg·cm at 8.4 V (sources differ) | 0.17 s/60° at 6.0 V; 0.12 s/60° at 8.4 V | ~$18 each | Digital, metal gear, 23 × 12 × 24.5 mm, ~14 g. Specs from a real brand, not a clone |
| MG90S (current spec) | 6.0 V | ~2.2 kg·cm claimed | ~0.1 s/60° claimed | ~$3.50 each in 4-packs | Clone specs are optimistic; budget option on the same board |

Recommendation: **EMAX ES09MD HV on a 7.4 V rail** if the budget allows. Expect about
30% more real torque than MG90S, and consistent parts. The catch is price: six of
them cost about $108, more than the whole project budget. The board does not commit
to either: each servo rail's voltage is one feedback resistor.

Digital servos actively hold position while they receive pulses, so they draw
holding current all day. Firmware should stop pulses (or switch off the rail) when
the tentacle rests, and lean on gear friction plus a return spring.

**Load estimate** (HV micro stall current is not published for this servo; ~1.2–1.5 A
at 7.4 V is a typical figure for the class and is an estimate):

| Case | Servo-side current | 12 V input (90% buck efficiency) |
|---|---|---|
| Idle, pulses off | ~0.1 A | <0.1 A |
| Holding the arch, pulses on | 1–1.5 A at 7.4 V | ~1 A |
| Lunge, one section moving hard | 3–4.5 A at 7.4 V | 2–3 A |
| Both sections whipping at once | 6–8 A at 7.4 V | 4–5.5 A |
| All six stalled (fault) | ~8–9 A, capped by the two buck current limits | over 60 W, so the module hiccups |

The IRM-60-12 delivers 5 A at 12 V continuously and 115–160% briefly before its
overload protection hiccups, so the worst realistic case (both sections whipping)
fits. A stall of everything is a fault; the firmware catches it with the INA180
before the module trips.

## 3. Mains input

| Ref | Part | Why |
|---|---|---|
| J1 | IEC 60320 **C8** appliance inlet, PCB-mount, right-angle at the board edge (for example the [Schurter 2572 family](https://www.schurter.com/datasheet/2572): 2.5 A 250 VAC IEC, protection class II) | The C7 is the cord end; the device side is a C8. Two-pin, unearthed, which matches a class II design |
| F1 | T3.15 A 250 V slow-blow fuse, TR5 (encapsulated, radial) or 5 × 20 mm in a covered holder | IRM-60 draws 1.8 A at 115 VAC full load and has a 30 A cold-start inrush, so it needs a time-lag fuse |
| RV1 | 275 VAC 10 mm MOV, footprint only (DNP) | Not required by the module; a spot to add surge clamping later |
| PS1 | [Mean Well IRM-60-12](https://files.trcelectronics.com/datasheets/irm60.pdf), 12 V 5 A | IEC/UL/TÜV 62368-1 approved, 4 kVAC input-to-output isolation, 85–305 VAC input, 87 × 52 × 29.5 mm, about $10.40 at [LCSC](https://www.lcsc.com/product-detail/C6577383.html) |

The module has its own EMI filter and meets EN55032 class B without extra parts, so
there is no X capacitor or common-mode choke on the board. The cheaper, same-size
[IRM-45-12](https://www.lcsc.com/product-detail/C5772350.html) (3.8 A, class II
stated, under 0.15 W at no load) is pin-compatible and is the fallback if 60 W turns
out to be more than needed.

## 4. Servo rails and bulk capacitance

- **U2, U3: [TPS56637](https://ti.com/product/TPS56637)** synchronous bucks: 4.5–28 V
  in, 0.6–13 V out, 6 A, 500 kHz, 3 × 3 mm VQFN, internal 2 ms soft start, enable and
  power-good pins. One per bend section, so each rail carries at most three servos
  (about 4.5 A on a hard move) and a stall on one section cannot sag the other.
- **Output set by R_FB:** 7.4 V default, 6.0 V for MG90S. Both rails use the same parts
  except that one resistor.
- **EN_A, EN_B** come from GPIOs with 100 kΩ pull-downs. Firmware starts sending pulses
  for the current pose, then enables the rail, so servos never jump at power-up.
- **PG_A, PG_B** go to GPIOs so firmware can tell a rail has dropped out.
- **Bulk capacitance per rail:** 1000 µF 16 V low-ESR electrolytic (or 2 × 470 µF
  polymer) near the headers, plus 10 µF ceramic at each servo header. The buck covers
  the steady current; the capacitors cover sub-millisecond start edges and absorb the
  energy servos push back into the rail when they brake.
- **12 V bus:** 470 µF 25 V bulk, an SMBJ15A TVS, and a 10 mΩ shunt into an
  **INA180A2** (gain 50, so 5 A reads 2.5 V on an ADC pin). This measures the whole
  board's draw, which is what matters for the module's 60 W limit.
- **Rail monitors:** a divider on each servo rail to an ADC pin, to log sag during
  lunges while tuning.
- **5 V rail:** U4 AP63205 (fixed 5 V, 2 A, 3.8–32 V in) feeds the cam servo header and
  the optional LED eye. EN_5V from a GPIO with a pull-down, same as the servo rails.

## 5. Logic rails and servo signals

- **3.3 V:** U5 AP63203 (fixed 3.3 V, 2 A, 3.8–32 V in, TSOT-26). Its input is a
  diode-OR of the 12 V bus and USB VBUS through two Schottky diodes (SS14 class), so
  plugging in USB alone powers the MCU, radio and sensors for flashing and debugging,
  but never the servos.
- **12 V present:** a divider from the 12 V bus to a GPIO tells firmware whether mains
  is connected, so it can refuse to move on USB power alone.
- **USB-C:** data only to the RP2354A, 5.1 kΩ pull-downs on CC1/CC2, USBLC6-2 ESD.
- **Servo signals:** 3.3 V GPIO through 220 Ω series resistors to each header. Digital
  HV servos accept 3.3 V pulses in practice. A 74AHCT245 footprint on the 5 V rail
  (DNP, bypassed with solder jumpers) is the fix if one does not.
- **Headers:** standard 2.54 mm 3-pin (signal, +, −), grouped by rail: 3 on VSERVO_A,
  3 on VSERVO_B (section 2 or the optional tilt servo), 1 on 5 V for the cam, plus the
  cam's "cocked" microswitch.

## 6. PCB layout and safety rules for the mains section

Only J1, F1, RV1 and PS1's two AC pins touch mains. Everything after PS1's output is
safety extra-low voltage (SELV). The layout has to keep it that way.

1. **Primary zone:** put J1, F1 and PS1's AC pins in one corner, at the board edge.
   Outline it on silkscreen with a hazard label.
2. **Creepage to everything else: at least 8 mm** on the surface, plus a 2 mm routed
   slot between the primary zone and the rest of the board. Reinforced insulation at
   250 VAC needs roughly 5–6.4 mm, depending on the standard and pollution degree; 8 mm
   with a slot leaves margin.
3. **L to N:** at least 3 mm apart. 1.5–2 mm traces on 1 oz copper for the ~2 A input.
4. **No other copper in the primary zone on any layer:** no ground pour, no vias, no
   inner-layer planes under or near the AC traces or PS1's input pins.
5. **Mechanical strain:** a cord plug pushes on J1 every time it goes in. Put a screw
   boss next to J1 that ties the board to the printed base, so the force does not land
   on solder joints.
6. **Enclosure:** the printed base must fully cover the primary zone with no slot or
   vent a finger or a paper clip can reach. PLA softens around 60 °C and is not flame
   rated; print the base in PETG or ASA. A printed wall around the primary zone inside
   the base adds a second barrier.
7. **Thermals:** average draw is a few watts, so PS1 runs cool, but give it some
   airflow away from the VL53L8CX sensors and the RM2 antenna.
8. **First power-up:** use a GFCI outlet and, if you can borrow one, an isolation
   transformer or a current-limited variac. Check the 12 V bus before fitting servos.

## 7. Power section BOM and cost

Prices are rough single-quantity estimates from LCSC listings and typical
distributor pricing, December 2026; re-check when ordering.

| Item | Qty | Est. |
|---|---|---|
| Mean Well IRM-60-12 | 1 | $10.40 |
| C8 PCB inlet | 1 | $1.50–3 |
| T3.15 A fuse + TR5 socket or covered holder | 1 | $1 |
| TPS56637 + 2.2 µH 8 A inductor | 2 | $4 |
| AP63203 + AP63205 + inductors | 2 | $1.50 |
| Bulk caps (2 × 1000 µF 16 V, 470 µF 25 V) | 3 | $1.50 |
| INA180A2 + 10 mΩ shunt, TVS, Schottkys, dividers, ceramics | — | $1.50 |
| **Power section** | | **~$21–23** |

This replaces about $3 of USB-C power parts (eFuse and bulk cap), so the board costs
about **$18–20 more**, plus duty if it goes through PCBA. PS1 and J1 are through-hole;
hand-solder them even if JLC assembles the rest.

Servos are the bigger budget line: 6 × ES09MD HV is about $108, versus about $28 for
two MG90S 4-packs.

## 8. Open questions

- HV servos (~$108 for six) or MG90S at 6.0 V (~$28) on the same board?
- PCB-mount right-angle C8 inlet (recommended), or a panel snap-in inlet wired to the
  board?
- One bend section (3 tendon servos) or two (6)? With one, VSERVO_B can be left
  unpopulated or used for the tilt servo.
- Confirm a specific C8 inlet part with LCSC stock, and the PCB footprint, in the
  schematic step.
