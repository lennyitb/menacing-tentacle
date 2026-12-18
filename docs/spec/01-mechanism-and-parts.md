# Step 1: Mechanism and parts spec

Status: draft for review (2026-12-18)

This spec covers the mechanical design of the tentacle, the snapping pincher, the
servos, and a priced bill of materials. Electronics are covered only far enough to
budget them; the chip-down vs. stacked decision and the PCB itself are step 2.

## 1. Summary

| Item | Decision |
|---|---|
| Tentacle | Original parametric design: ~220 mm, 14 tapered ball-jointed vertebrae, one bending section |
| Tendons | 3 braided PE tendons at 120°, each pulled by its own MG90S servo in the base |
| Snapper tendon | Runs down the **center** of the spine inside a 2 × 4 mm PTFE tube, so bending never moves the jaws |
| Pincher | Sprung shut; tendon opens it. Snail cam with a sharp drop, driven by a continuous-rotation servo (Lenny's design, kept) |
| Cam homing | Microswitch tripped by the follower at full lift ("cocked") |
| Sensing | VL53L8CX multizone ToF: 1 on main board, 1–2 on breakaway satellites (already decided) |
| Power | USB-C 5 V, servos straight off VBUS behind a soft-start switch, bulk capacitance on the servo rail |
| Budget | Mechanical ~$45–60. Electronics is the budget driver: see section 7 |

## 2. Reference designs

| Reference | What it is | What we take from it | License |
|---|---|---|---|
| [Tentacle Animatronic (Paul6700)](https://www.printables.com/model/1448323-tentacle-animatronic) | Four-servo, two-stage tentacle with a flexible spine and linkages; STLs for base and two stages | Servos-in-base layout; proof that two stages give an S-curve if we ever want 6 tendons | CC BY-SA 4.0 |
| [Tentacle vertebrae 3.0 (Dinoman217)](https://www.thingiverse.com/thing:1278537) | A single Tinkercad vertebra STL (2016) | Stacked-vertebra idea only | CC BY-NC |
| [Cable Controlled Bone Tentacle (IGNITIONFOUNDRY)](https://www.printables.com/model/1312623-cable-controlled-bone-tentacle) | Paid, multi-jointed "bone" tentacle strung with 1.5 mm nylon cord, painted with primer, base coat, ink wash, dry brush | Aesthetic and the paint process | Personal use only, **no remixing** |

**Choice: design our own vertebrae in parametric CAD** (OpenSCAD or build123d) and
use the references for ideas only. Reasons:

- None of them has a center channel for a bowden tube, and we need one (section 3.2).
- The bone tentacle forbids remixes, the Thingiverse part is non-commercial, and the
  Paul6700 design is share-alike. An original design keeps the repo cleanly MIT.
- Parametric vertebrae let us tune taper, joint limits, and tendon radius from test
  prints instead of re-modeling.

The bone tentacle's paint process (prime, base, ink wash, dry brush) is worth copying
for the finish regardless.

## 3. Tentacle

### 3.1 Geometry

- Length ~220 mm from base plate to pincher mount; pincher adds ~35 mm.
- 14 vertebrae, outer diameter tapering ~30 mm at the base to ~14 mm at the tip
  (about 0.94× per segment), pitch ~16 mm tapering with diameter.
- Joints are ball-and-socket (compression-stiff, so tendon tension does not shorten
  the spine). Each joint is limited to ~10–12° by the rim gap, which gives
  ~140–170° total curl.
- Center bore 4.4 mm for the PTFE tube, free to slide axially; the tube is anchored
  only at the base and in the pincher head.
- Three tendon holes at 120°, at radius ~70% of each vertebra's outer radius
  (≈10 mm at the base, ≈5 mm at the tip). Holes are flared on both faces so the
  braid does not saw through PLA/PETG.
- Optional printed skin "scales" or a TPU sleeve later. A sleeve looks great but adds
  stiffness, so it gets its own test.

### 3.2 Why the snapper tendon runs down the middle

With a constant-length spine, the centerline does not change length when the
tentacle bends. Routing the PTFE bowden down the center means bending the tentacle
never tugs the pincher open or lets it go slack. This is the main reason we cannot
use any of the references unmodified.

### 3.3 Tendon kinematics

One bending section with three tendons gives two degrees of freedom: bend angle θ
and bend direction φ. For constant curvature, tendon *i* (at angle φᵢ = 0°, 120°,
240°, radius r) changes length by

    Δlᵢ = −r · θ · cos(φ − φᵢ)

The three changes sum to zero, so with a compression-stiff spine the tendons stay
consistent and the servos can hold the tentacle rigid against each other.

Worked numbers at the base (r ≈ 10 mm), for a 90° bend: Δl ≈ 15.7 mm on the
inside tendon. With a 9 mm-radius spool on each servo that is ~100° of servo
rotation, comfortably inside the MG90S's 180°.

A single section bends in a "C", not an "S". The taper helps: thinner tip
vertebrae curl first, so the tip hooks more than the base, which reads as more
organic. A second section (6 tendons, 6 servos) is the upgrade path, not in scope.

### 3.4 The lunge

The lunge comes from the tendons, not an extra axis: idle with the tentacle coiled
back and away from the target, then whip through straight and curl toward the
target in ~0.15–0.2 s (MG90S at 5 V: ~0.1 s per 60°), timed so the pincher snaps at
the end of the swing. Aim direction φ comes from which sensor and which of its 8×8
zones sees the person.

**Optional 5th servo:** a base tilt hinge would add a real forward thrust. It costs
one more MG90S (already in the 4-pack spare) and a printed hinge. Decide after the
first prototype moves.

## 4. Pincher

### 4.1 Chosen design: sprung-shut jaws, cam-and-lifter snap

```
 head (tip of tentacle)                     base
 ┌─────────────┐      PTFE 2×4 mm          ┌──────────────────────────┐
 │ jaws ◄─spring│◄═════ tendon ════════════►│ follower ─ roller        │
 │ (sprung shut)│    (down spine center)    │   ▲  return spring       │
 └─────────────┘                            │ snail cam ◄─ FS90R servo │
                                            │ microswitch at full lift │
                                            └──────────────────────────┘
```

- **Jaws:** two jaws coupled by printed gear segments so both move (looks more
  mechanical/cyborg than one fixed jaw), pivoting on 2 mm steel pins or M2 screws.
  A small steel torsion spring closes them. Printed PLA springs creep, so the spring
  must be metal.
- **Tendon:** pulls a short lever on the jaw gear to open them, ~40° of opening for
  ~3 mm of tendon travel.
- **Cam:** a snail (spiral) cam, base radius ~8 mm rising to ~14 mm over ~330°, then
  a radial step. The follower rides it on a roller (an M3 screw with a printed
  sleeve, or a 683ZZ bearing). 6 mm of lift covers the 3 mm jaw travel plus tendon
  stretch and slack.
- **Return spring on the follower:** pushes the follower down so it drops faster
  than the jaws close. The tendon goes slack for an instant and the jaws close at
  their own spring speed, unloaded by the bowden friction.
- **Homing:** a microswitch at the top of the follower's travel says "cocked".
  The continuous servo has no position feedback; this switch gives it one exactly
  where it matters.

**Behaviors this enables**

1. *Cock and hold:* rotate until the switch trips, then stop. Jaws are wide open and
   the snap is only a few degrees of cam rotation away (≈10 ms of servo travel), so
   the strike has almost no latency.
2. *Slow menacing open:* the ramp opens the jaws over ~0.4 s.
3. *Nibble:* a continuous servo can reverse, so rocking back and forth on the ramp
   makes the jaws chatter without ever reaching the drop.

**Numbers**

- Cam torque: with ~8 N on the follower and 6 mm of rise over 5.8 rad, torque is
  F · dr/dθ ≈ 8 N × 1.0 mm ≈ 8 N·mm (0.08 kg·cm). The FS90R's 1.5 kg·cm (~147 N·mm)
  is nearly 20× that, so we can use stiff springs for a sharper snap
  or a steeper cam for a faster reload.
- Reload time: FS90R ~100–130 rpm, so one full cycle is ~0.5 s.
- Snap time estimate: a 3 g jaw at 20 mm (I ≈ 4×10⁻⁷ kg·m²) under 20 N·mm of spring
  torque closes 40° in ~5 ms. Real hardware will be slower, but it will be an audible
  *clack*.

### 4.2 Alternatives considered

| Option | How it works | Pros | Cons | Verdict |
|---|---|---|---|---|
| **A. Cam + continuous servo (chosen)** | As above | Fastest snap, set by the spring; zero-latency strike from cocked; nibble possible | Needs a homing switch; cam is one more printed part to tune | **Use** |
| B. Positional servo pulls tendon directly | Servo opens jaws, swings back to let them close | Simplest; proportional jaw position, no homing | Snap limited by servo speed (~100 ms for the swing), and it sounds like a servo, not a spring | Fallback if the cam misbehaves |
| C. Latch/escapement | Servo cocks a spring, a pawl releases it | Very sharp snap, strong spring possible | More parts, harder to make reliable at this size; release needs its own actuator or careful geometry | Not worth it here |
| D. Servo in the head | Micro servo inside the pincher | No bowden | Puts 9–12 g and wires at the tip, which fights the tendons and looks bulkier | Rejected |

Alternative B shares every part with A except the cam, so the base can be designed
with a cam module that can be swapped for a direct-pull horn if needed.

### 4.3 Polish options

- Pincher printed in PETG, or silk silver/gunmetal PLA, for the cyborg look against a
  painted organic tentacle.
- A red LED "eye" in the head, fed by two strands of 0.2 mm magnet wire along the
  PTFE tube. Cheap and dramatic; decide during CAD.

## 5. Servos

| Role | Qty | Part | Key specs | Why |
|---|---|---|---|---|
| Tendons | 3 (+1 spare) | MG90S metal-gear micro | ~2 kg·cm, ~0.1 s/60° at 4.8–5 V | Metal gears survive the holding load and stall events; fast enough to whip |
| Cam | 1 | FEETECH FS90R continuous | 1.5 kg·cm, ~100–130 rpm | Huge torque margin for the cam (section 4.1); consistent speed |

Tendon load check: MG90S at ~2 kg·cm on a 9 mm spool pulls ~20 N. The tentacle and
pincher weigh well under 100 g, so holding and whipping are not torque-limited;
speed is what matters.

Notes:

- Buy the MG90S in a 4-pack from a seller with reviews; clones vary a lot. The spare
  covers a dud or the optional tilt servo.
- Analog servos hum while holding. Firmware should stop pulses when idle; gear
  friction holds the tendons well enough between moves.
- A generic 360° MG90S (~$5) can replace the FS90R if budget is tight, at some cost
  in speed consistency.

## 6. Power

- USB-C sink (5.1 kΩ on CC1/CC2). Read the CC voltage with the ADC to learn whether
  the source offers default, 1.5 A, or 3 A, and scale motion aggressiveness to match.
- Worst case is four servos starting at once: roughly 0.7–1 A each at stall, so
  2.5–3 A peaks for a few milliseconds. Firmware staggers starts by a few ms and ramps
  moves, which roughly halves the peak.
- Servos run directly from VBUS (they are rated 4.8–6 V) through a current-limited
  soft-start load switch or eFuse, so plugging in does not violate USB inrush limits
  despite the big capacitor.
- Bulk capacitance on the servo rail: ~2200 µF (electrolytic or polymer, 6.3 V+).
  This rides through millisecond start spikes. It cannot cover a sustained overload;
  that is the firmware's job.
- The 3.3 V logic rail gets its own regulator fed through a diode or separate filter
  from VBUS, so servo dips cannot reset the MCU.
- Step 2 option: a 1–2 F 5.5 V supercap behind a current-limited charger would cover a
  ~2 A burst for a quarter second, making the lunge independent of how good the
  USB source is. Worth pricing; not required.

## 7. Bill of materials

Prices are rough US retail as of December 2026 and should be re-checked when
ordering. "Lean" assumes common shop stock (screws, filament, ballast) is on hand.

### 7.1 Mechanical

| Item | Qty | Est. | Lean | Notes |
|---|---|---|---|---|
| MG90S micro servo, 4-pack | 1 | $14 | $14 | 3 tendons + spare |
| FEETECH FS90R continuous servo | 1 | $10 | $5 | Lean: generic 360° MG90S |
| PTFE tube 2 mm ID × 4 mm OD, 1–2 m | 1 | $7 | $7 | Bowden for snapper tendon |
| Braided PE fishing line ~0.4 mm (40–50 lb), 100 m | 1 | $9 | $9 | All 4 tendons; low stretch |
| Spring assortment (torsion + compression) | 1 | $10 | $10 | Jaw torsion spring, follower return spring |
| Micro limit switch, pack | 1 | $6 | $0 | Lean: put a switch footprint on the PCB BOM instead (~$0.30) |
| M2/M3 screw and pin assortment | 1 | $9 | $0 | Jaw pivots, cam follower, servo mounts |
| 683ZZ bearings, 10-pack | 1 | $7 | $0 | Optional cam roller; a printed sleeve on M3 works |
| Filament, ~150 g PLA/PETG | — | $4 | $0 | Spine, head, cam, base |
| Base ballast (steel washers or BBs) | — | $3 | $0 | The lunge will tip a light base |
| **Mechanical total** | | **~$79** | **~$45** | |

### 7.2 Electronics (rough, for budgeting only; step 2 gets real quotes)

Assumptions: JLCPCB fabrication and assembly, one panel design containing the main
board plus mouse-bitten satellites, minimum assembly quantity of 2 panels (so all
assembled parts are bought twice), and import duty on PCBA from China, which
JLCPCB currently lists at roughly 35% or more for US orders
([JLCPCB tariff FAQ](https://jlcpcb.com/help/article/us-tariff-policy-faq)).

Key part prices: VL53L8CX ~$6.14 each
([LCSC C7386355](https://www.lcsc.com/product-detail/C7386355.html)), RP2354A ~$1.25
([LCSC C41378174](https://www.lcsc.com/product-image/C41378174.html)), RM2 $4
([Raspberry Pi](https://www.raspberrypi.com/news/raspberry-pi-radio-module-2-available-now-at-4/)),
Pico 2 W ~$7.

| Line | Chip-down, 3 sensors | Chip-down, 2 sensors | Stacked Pico 2 W, 2 sensors |
|---|---|---|---|
| PCB fab (5 panels) | $5–15 (2- or 4-layer) | $5–15 | $5 |
| Assembly setup + stencil | $10 | $10 | $10 |
| Extended-part fees (~$3 per unique part) | $15 | $15 | $6 |
| VL53L8CX × 2 panels | $37 | $25 | $25 |
| MCU (RP2354A, flash in package), crystal, SMPS inductor, passives × 2 | $12 | $12 | — |
| USB-C, regulators, servo headers, JST-SH, bulk cap × 2 | $8 | $8 | $8 |
| RM2 × 2 (pre-order through JLC or hand-solder) | $8 | $8 | — |
| Pico 2 W (only one needed) | — | — | $7 |
| Shipping | $15–20 | $15–20 | $15–20 |
| Import duty (~35% of goods) | ~$35 | ~$30 | ~$20 |
| **Electronics total** | **~$145–160** | **~$130–145** | **~$95–105** |

Chip-down premium over stacked is roughly **$25–40**, which is right at the edge of
Lenny's "more than ~$40, go stacked" line. Treat these as ±30% until step 2 quotes.

### 7.3 Total and how to land near $100

| Build | Mechanical | Electronics | Total |
|---|---|---|---|
| Full: chip-down, 3 sensors | $79 | ~$150 | **~$230** |
| Lean: chip-down, 2 sensors | $45 | ~$135 | **~$180** |
| Leanest: stacked Pico 2 W, 2 sensors | $45 | ~$100 | **~$145** |

**The $100 target does not fit with factory-assembled PCBs ordered from China
today.** The sensors bought twice and the import duty are the two biggest lines.
Levers, roughly in order of payoff:

1. **Hand-assemble instead of PCBA.** Order bare boards and a stencil, buy exactly one
   set of parts from a US distributor, and reflow on a hot plate. Saves the second set
   of sensors, assembly fees, and most of the duty: likely $50–70. The VL53L8CX (LGA16)
   and RP2354A (QFN, 0.4 mm pitch) are both very doable with paste and a hot plate,
   and keeping the sensor's protective film on until after reflow protects the lens.
2. **Two wider sensors instead of three.** VL53L7CX has a 90° diagonal field of view
   vs. 65° for the L8CX; two of them cover about the same arc as three L8CX. Same
   driver and footprint family.
3. **Check US-based PCBA or US distributor-sourced parts** in step 2 to avoid duty.
4. **Lean mechanical** column above.

With lever 1 and the lean mechanical list, a chip-down build with 3 sensors lands
around **$110–120**, and a 2-sensor build around **$100**.

## 8. Open questions for step 2 and CAD

- PCBA vs. hand assembly (the biggest budget decision; see 7.3).
- 3× VL53L8CX vs. 2× VL53L7CX coverage.
- Whether the RM2 can be placed by JLC (pre-order) or must be hand-soldered.
- Base footprint: ~100 × 100 mm, ~50 mm tall, with the three tendon servos radial
  at 120° under the spine and the cam module beside them. Sensors face front and
  ±45°, behind open apertures (not a printed window, which causes crosstalk).
- Supercap vs. plain bulk capacitor.
- Optional base tilt servo and LED eye.

## 9. Suggested repo layout

```
docs/spec/      specs like this one
cad/            parametric source (OpenSCAD or build123d) + exported STLs
pcb/            KiCad project (step 2)
firmware/       RP2350 firmware (step 4)
```
