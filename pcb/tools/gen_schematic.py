#!/usr/bin/env python3
"""One-time bootstrap of the main-board schematic.

Run:  python3 pcb/tools/gen_schematic.py
Writes pcb/menacing-tentacle*.kicad_sch and the project file. Every pin is
tied to its net with a global label, so the sheets are a correct netlist but
not a pretty drawing: tidy them in Eeschema. Once you edit the schematic by
hand, stop re-running this script (it would overwrite your edits).

Design source: docs/spec/02-power.md and docs/spec/03-main-board.md.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import kigen as K  # noqa: E402
from kigen import Comp, Sheet  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..")
DATE = "2026-12-18"

# ---------------------------------------------------------------- custom symbols
RP_PINS = [  # (number, name, type) from KiCad 9 library MCU_RaspberryPi:RP2350A
    ("1", "IOVDD", "power_in"), ("2", "GPIO0", "bidirectional"), ("3", "GPIO1", "bidirectional"),
    ("4", "GPIO2", "bidirectional"), ("5", "GPIO3", "bidirectional"), ("6", "DVDD", "power_in"),
    ("7", "GPIO4", "bidirectional"), ("8", "GPIO5", "bidirectional"), ("9", "GPIO6", "bidirectional"),
    ("10", "GPIO7", "bidirectional"), ("11", "IOVDD", "power_in"), ("12", "GPIO8", "bidirectional"),
    ("13", "GPIO9", "bidirectional"), ("14", "GPIO10", "bidirectional"), ("15", "GPIO11", "bidirectional"),
    ("16", "GPIO12", "bidirectional"), ("17", "GPIO13", "bidirectional"), ("18", "GPIO14", "bidirectional"),
    ("19", "GPIO15", "bidirectional"), ("20", "IOVDD", "power_in"), ("21", "XIN", "input"),
    ("22", "XOUT", "output"), ("23", "DVDD", "power_in"), ("24", "SWCLK", "input"),
    ("25", "SWDIO", "bidirectional"), ("26", "RUN", "input"), ("27", "GPIO16", "bidirectional"),
    ("28", "GPIO17", "bidirectional"), ("29", "GPIO18", "bidirectional"), ("30", "IOVDD", "power_in"),
    ("31", "GPIO19", "bidirectional"), ("32", "GPIO20", "bidirectional"), ("33", "GPIO21", "bidirectional"),
    ("34", "GPIO22", "bidirectional"), ("35", "GPIO23", "bidirectional"), ("36", "GPIO24", "bidirectional"),
    ("37", "GPIO25", "bidirectional"), ("38", "IOVDD", "power_in"), ("39", "DVDD", "power_in"),
    ("40", "GPIO26/ADC0", "bidirectional"), ("41", "GPIO27/ADC1", "bidirectional"),
    ("42", "GPIO28/ADC2", "bidirectional"), ("43", "GPIO29/ADC3", "bidirectional"),
    ("44", "ADC_AVDD", "power_in"), ("45", "IOVDD", "power_in"), ("46", "VREG_AVDD", "power_in"),
    ("47", "VREG_PGND", "power_in"), ("48", "VREG_LX", "power_out"), ("49", "VREG_VIN", "power_in"),
    ("50", "VREG_FB", "passive"), ("51", "USB_DM", "bidirectional"), ("52", "USB_DP", "bidirectional"),
    ("53", "USB_OTP_VDD", "power_in"), ("54", "QSPI_IOVDD", "power_in"), ("55", "QSPI_SD3", "bidirectional"),
    ("56", "QSPI_SCLK", "output"), ("57", "QSPI_SD0", "bidirectional"), ("58", "QSPI_SD2", "bidirectional"),
    ("59", "QSPI_SD1", "bidirectional"), ("60", "~{QSPI_SS}", "bidirectional"), ("61", "GND", "power_in"),
]
_rp = {n: (n, nm, t) for (n, nm, t) in RP_PINS}
K.register(K.make_ic(
    "tentacle:RP2354A", "U", "RP2354A",
    {
        "left": [_rp["26"], _rp["21"], _rp["22"], None, _rp["24"], _rp["25"], None, _rp["52"], _rp["51"],
                 None, _rp["60"], _rp["56"], _rp["57"], _rp["59"], _rp["58"], _rp["55"], None,
                 _rp["49"], _rp["48"], _rp["50"], _rp["46"], None, _rp["44"], _rp["53"], _rp["54"]],
        "right": [_rp[str(n)] for n in (2, 3, 4, 5, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 27, 28, 29,
                                        31, 32, 33, 34, 35, 36, 37, 40, 41, 42, 43)],
        "top": [_rp["1"], _rp["11"], _rp["20"], _rp["30"], _rp["38"], _rp["45"], None,
                _rp["6"], _rp["23"], _rp["39"]],
        "bottom": [_rp["47"], _rp["61"]],
    },
    footprint="Package_DFN_QFN:QFN-60-1EP_7x7mm_P0.4mm_EP3.4x3.4mm",
    datasheet="https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf"))

K.register(K.make_ic(
    "tentacle:TPS56637", "U", "TPS56637",
    {"left": [("8", "VIN", "power_in"), ("1", "EN", "input"), ("10", "MODE", "input"), ("5", "NC", "no_connect")],
     "right": [("6", "SW", "power_out"), ("7", "BOOT", "passive"), ("2", "FB", "input"), ("4", "PG", "open_collector")],
     "bottom": [("3", "AGND", "power_in"), ("9", "PGND", "power_in")]},
    footprint="tentacle:TI_RPA_VQFN-HR-10_3x3mm",
    datasheet="https://www.ti.com/lit/ds/symlink/tps56637.pdf"))

K.register(K.make_ic(
    "tentacle:VL53L8CX", "U", "VL53L8CX", width=20.32, sides=
    {"left": [("C4", "AVDD", "power_in"), ("B7", "CORE_1V8", "power_in"), ("A3", "IOVDD", "power_in"), None,
              ("A2", "LPn", "input"), ("C1", "SPI_I2C_N", "input"), ("C2", "NCS", "input")],
     "right": [("A4", "SDA/MOSI", "bidirectional"), ("A5", "SCL/MCLK", "input"), ("C5", "MISO", "output"), None,
               ("A1", "GPIO1/INT", "open_collector"), ("B1", "GPIO2/SYNC", "bidirectional")],
     "bottom": [("C3", "GND", "power_in"), ("C7", "GND", "power_in"), ("B4", "PAD", "power_in"),
                ("A6", "RSVD1", "passive"), ("A7", "RSVD2", "passive"), ("C6", "RSVD3", "passive")]},
    footprint="tentacle:ST_VL53L8CX_LGA16",
    datasheet="https://www.st.com/resource/en/datasheet/vl53l8cx.pdf"))

K.register(K.make_ic(
    "tentacle:RM2", "U", "Raspberry Pi RM2",
    {"left": [("16", "VIN", "power_in"), ("14", "VDDIO", "power_in"), None, ("12", "WL_ON", "input"),
              ("13", "BT_ON", "input"), None, ("3", "SPI_CLK", "input"), ("9", "SPI_CS", "input"),
              ("5", "SPI_DIN", "bidirectional"), ("6", "SPI_DOUT", "bidirectional"), ("10", "~{IRQ}", "output")],
     "right": [("8", "GPIO0", "bidirectional"), ("18", "GPIO1", "bidirectional"), ("17", "GPIO2", "bidirectional"),
               None, ("2", "NC", "no_connect"), ("19", "NC", "no_connect"), ("20", "NC", "no_connect")],
     "bottom": [("1", "GND", "power_in"), ("4", "GND", "power_in"), ("7", "GND", "power_in"),
                ("11", "GND", "power_in"), ("15", "GND", "power_in"), ("21", "GND", "power_in")]},
    footprint="tentacle:RaspberryPi_RM2",
    datasheet="https://datasheets.raspberrypi.com/rm2/rm2-datasheet.pdf"))

K.register(K.make_ic(
    "tentacle:IEC_C8_Inlet", "J", "IEC C8 inlet",
    {"right": [("1", "L", "passive"), ("2", "N", "passive")]},
    footprint="tentacle:IEC_C8_Inlet_PCB_RightAngle", width=10.16))

# ---------------------------------------------------------------- helpers
FP_R = "Resistor_SMD:R_0402_1005Metric"
FP_C = "Capacitor_SMD:C_0402_1005Metric"
FP_C0805 = "Capacitor_SMD:C_0805_2012Metric"
FP_C1206 = "Capacitor_SMD:C_1206_3216Metric"


def R(ref, val, a, b, fp=FP_R, **kw):
    return Comp(ref, "Device:R", val, fp, {"1": a, "2": b}, **kw)


def C(ref, val, a, b="GND", fp=FP_C, **kw):
    return Comp(ref, "Device:C", val, fp, {"1": a, "2": b}, **kw)


def CP(ref, val, a, b="GND", fp="Capacitor_SMD:CP_Elec_10x10.5", **kw):
    return Comp(ref, "Device:C_Polarized", val, fp, {"1": a, "2": b}, **kw)


def L(ref, val, a, b, fp, **kw):
    return Comp(ref, "Device:L", val, fp, {"1": a, "2": b}, **kw)


def servo_rail(sfx, n0, vnet, en, pg, sense, vlabel):
    """TPS56637 rail. sfx 'A' or 'B'; n0 = first designator number."""
    u = "U%d" % n0
    comps = [
        Comp(u, "tentacle:TPS56637", "TPS56637", by_name={
            "VIN": "+12V", "EN": en, "MODE": None, "SW": "SW_" + sfx, "BOOT": "BOOT_" + sfx,
            "FB": "FB_" + sfx, "PG": pg, "AGND": "GND", "PGND": "GND"}),
        C("C%d" % n0, "10u 25V X7R", "+12V", fp=FP_C1206),
        C("C%d" % (n0 + 1), "10u 25V X7R", "+12V", fp=FP_C1206),
        C("C%d" % (n0 + 2), "100n 50V", "+12V"),
        R("R%d" % n0, "100k", en, "GND"),
        C("C%d" % (n0 + 3), "100n 16V", "BOOT_" + sfx, "SW_" + sfx),
        L("L%d" % n0, "5.6u Isat>=9A", "SW_" + sfx, vnet, "Inductor_SMD:L_Bourns_SRP1038C_10.0x10.0mm"),
        R("R%d" % (n0 + 1), "113k 1%", vnet, "FB_" + sfx, fields={"Note": vlabel}),
        R("R%d" % (n0 + 2), "10k 1%", "FB_" + sfx, "GND"),
        R("R%d" % (n0 + 3), "20k", vnet, "FF_" + sfx),
        C("C%d" % (n0 + 4), "150p", "FF_" + sfx, "FB_" + sfx),
        R("R%d" % (n0 + 4), "10k", pg, "+3V3"),
        C("C%d" % (n0 + 5), "10u 25V X7R", vnet, fp=FP_C1206),
        C("C%d" % (n0 + 6), "10u 25V X7R", vnet, fp=FP_C1206),
        C("C%d" % (n0 + 7), "10u 25V X7R", vnet, fp=FP_C1206),
        CP("C%d" % (n0 + 8), "1000u 16V low-ESR", vnet),
        R("R%d" % (n0 + 5), "20k 1%", vnet, sense),
        R("R%d" % (n0 + 6), "10k 1%", sense, "GND"),
        C("C%d" % (n0 + 9), "100n", sense),
    ]
    return comps


# ================================================================ POWER sheet
power = Sheet("Power", "power.kicad_sch", "Power: mains in, 12 V bus, servo, 5 V, 3.3 V and 1.8 V rails")
power.block("Mains input  (PRIMARY ZONE: 8 mm creepage to all other copper, routed slot, no pours)", [
    Comp("J101", "tentacle:IEC_C8_Inlet", "IEC C8 inlet (C7 cord)", "tentacle:IEC_C8_Inlet_PCB_RightAngle",
         by_name={"L": "AC_L_IN", "N": "AC_N"}),
    Comp("F101", "Device:Fuse", "T3.15A 250V slow-blow", "Fuse:Fuseholder_TR5_Littelfuse_No560_No460",
         {"1": "AC_L_IN", "2": "AC_L"}),
    Comp("RV101", "Device:Varistor", "275VAC MOV", "Varistor:RV_Disc_D12mm_W4.2mm_P7.5mm",
         {"1": "AC_L", "2": "AC_N"}, dnp=True),
    Comp("PS101", "Converter_ACDC:IRM-60-12", "IRM-60-12", "Converter_ACDC:Converter_ACDC_MeanWell_IRM-60-xx_THT",
         by_name={"AC/L": "AC_L", "AC/N": "AC_N", "+Vout": "+12V_RAW", "-Vout": "GND"}),
], "Only J101, F101, RV101 and PS101 pins 1-2 carry mains. RV101 is footprint only (DNP).")

power.block("12 V bus and whole-board current sense", [
    R("R101", "10m 1% 1W", "+12V_RAW", "+12V", fp="Resistor_SMD:R_2512_6332Metric"),
    Comp("U101", "Amplifier_Current:INA180A2", "INA180A2", "Package_TO_SOT_SMD:SOT-23-5",
         by_name={"+": "+12V_RAW", "-": "+12V", "V+": "+3V3", "GND": "GND", "~": "ISENSE"}),
    C("C101", "100n", "+3V3"),
    CP("C102", "470u 25V", "+12V"),
    Comp("D101", "Device:D_TVS", "SMBJ15CA", "Diode_SMD:D_SMB", {"1": "+12V", "2": "GND"}),
    R("R102", "100k", "+12V", "MAINS_OK"),
    R("R103", "33k", "MAINS_OK", "GND"),
], "INA180A2 gain 50: 5 A through 10 mOhm reads 2.5 V on ISENSE (GPIO26/ADC0). MAINS_OK = 12 V present (~3.0 V).")

power.block("Servo rail A  (bend section 1, 7.4 V, 6 A)",
            servo_rail("A", 110, "VSERVO_A", "EN_A", "PG_A", "VSA_SENSE", "7.4V: 113k; 6.0V (MG90S): 90.9k"),
            "VOUT = 0.6 V x (1 + Rtop/10k). MODE floating = FCCM, so the rail can sink current when servos brake. "
            "Feed-forward 20k + 150p: check against the TPS56637 datasheet reference design.")
power.block("Servo rail B  (bend section 2 or tilt, 7.4 V, 6 A)",
            servo_rail("B", 130, "VSERVO_B", "EN_B", "PG_B", "VSB_SENSE", "7.4V: 113k; 6.0V (MG90S): 90.9k"))

power.block("5 V rail (cam servo, LED eye)", [
    Comp("U150", "Regulator_Switching:AP63205WU", "AP63205WU", "Package_TO_SOT_SMD:TSOT-23-6",
         by_name={"IN": "+12V", "EN": "EN_5V", "GND": "GND", "BST": "BST_5V", "SW": "SW_5V", "FB": "+5V"}),
    C("C150", "10u 25V X7R", "+12V", fp=FP_C1206),
    R("R150", "100k", "EN_5V", "GND"),
    C("C151", "100n", "BST_5V", "SW_5V"),
    L("L150", "6.8u 3A", "SW_5V", "+5V", "Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm"),
    C("C152", "22u 10V", "+5V", fp=FP_C0805),
    C("C153", "22u 10V", "+5V", fp=FP_C0805),
])

power.block("3.3 V rail (logic; powered from 12 V or from USB alone)", [
    Comp("D150", "Device:D_Schottky", "SS14", "Diode_SMD:D_SMA", {"1": "VIN_3V3", "2": "+12V"}),
    Comp("D151", "Device:D_Schottky", "SS14", "Diode_SMD:D_SMA", {"1": "VIN_3V3", "2": "VBUS"}),
    Comp("U160", "Regulator_Switching:AP63203WU", "AP63203WU", "Package_TO_SOT_SMD:TSOT-23-6",
         by_name={"IN": "VIN_3V3", "EN": "VIN_3V3", "GND": "GND", "BST": "BST_3V3", "SW": "SW_3V3", "FB": "+3V3"}),
    C("C160", "10u 25V X7R", "VIN_3V3", fp=FP_C1206),
    C("C161", "100n", "BST_3V3", "SW_3V3"),
    L("L160", "4.7u 3A", "SW_3V3", "+3V3", "Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm"),
    C("C162", "22u 10V", "+3V3", fp=FP_C0805),
    C("C163", "22u 10V", "+3V3", fp=FP_C0805),
])

power.block("1.8 V rail (VL53L8CX CORE_1V8 and IOVDD, all sensors)", [
    Comp("U170", "Regulator_Linear:AP2112K-1.8", "AP2112K-1.8", "Package_TO_SOT_SMD:SOT-23-5",
         by_name={"VIN": "+3V3", "EN": "+3V3", "GND": "GND", "VOUT": "+1V8"}),
    C("C170", "1u", "+3V3"),
    C("C171", "1u", "+1V8"),
], "VL53L8CX needs 1.8 V for CORE_1V8 and IOVDD (IOVDD is 1.2 V or 1.8 V only). Peak ~90 mA per sensor.")

# ================================================================ MCU sheet
mcu = Sheet("MCU", "mcu.kicad_sch", "MCU: RP2354A, Raspberry Pi reference regulator, USB-C, crystal, RM2")
gp = {
    0: "QSPI_CS1", 1: "EXP1", 2: "SERVO1_PWM", 3: "SERVO2_PWM", 4: "SERVO3_PWM", 5: "SERVO4_PWM",
    6: "SERVO5_PWM", 7: "SERVO6_PWM", 8: "CAM_PWM", 9: "CAM_HOME", 10: "EN_A", 11: "EN_B", 12: "EN_5V",
    13: "PG_A", 14: "PG_B", 15: "MAINS_OK", 16: "SDA_3V3", 17: "SCL_3V3", 18: "LPN1", 19: "LPN2",
    20: "LPN3", 21: "EYE_EN", 22: "STATUS_LED", 23: "WL_ON", 24: "WL_DATA", 25: "WL_CS",
    26: "ISENSE", 27: "VSA_SENSE", 28: "VSB_SENSE", 29: "WL_CLK",
}
rp_nets = {}
for (num, name, _t) in RP_PINS:
    if name.startswith("GPIO"):
        rp_nets[num] = gp[int(name.split("/")[0][4:])]
rp_nets.update({
    "1": "+3V3", "11": "+3V3", "20": "+3V3", "30": "+3V3", "38": "+3V3", "45": "+3V3",
    "6": "+1V1", "23": "+1V1", "39": "+1V1",
    "44": "+3V3", "53": "+3V3", "54": "+3V3",
    "46": "VREG_AVDD", "49": "+3V3", "48": "VREG_LX", "50": "+1V1", "47": "GND", "61": "GND",
    "21": "XIN", "22": "XOUT_R", "24": "SWCLK", "25": "SWDIO", "26": "RUN",
    "51": "USB_DM_MCU", "52": "USB_DP_MCU",
    "60": "QSPI_SS", "56": "QSPI_SCLK", "57": "QSPI_SD0", "59": "QSPI_SD1", "58": "QSPI_SD2", "55": "QSPI_SD3",
})
mcu.block("RP2354A (2 MB flash in package)", [Comp("U201", "tentacle:RP2354A", "RP2354A",
                                                   "Package_DFN_QFN:QFN-60-1EP_7x7mm_P0.4mm_EP3.4x3.4mm",
                                                   rp_nets)],
          "GPIO map: see docs/spec/03-main-board.md. GPIO23/24/25/29 match Pico 2 W so the cyw43 driver works unchanged.")

mcu.block("Core regulator: copied from Raspberry Pi 'Hardware design with RP2350' minimal design", [
    L("L201", "3.3u AOTA-B201610S3R3-101-T", "VREG_LX", "+1V1", "tentacle:L_Abracon_AOTA-B201610",
      fields={"MPN": "Abracon AOTA-B201610S3R3-101-T", "Note": "Polarity matters: match the dot to Raspberry Pi's layout"}),
    C("C201", "4.7u X5R 6.3V", "+3V3", fields={"Note": "C6 in RPi design: VREG_VIN input, place right at the pin"}),
    C("C202", "4.7u X5R 6.3V", "+1V1", fields={"Note": "C7 in RPi design: regulator output"}),
    R("R201", "33R 1%", "+3V3", "VREG_AVDD"),
    C("C203", "4.7u X5R 6.3V", "VREG_AVDD"),
], "VREG_PGND returns straight to its own pin. Copy the RPi reference layout for this corner exactly.")

mcu.block("Supply decoupling (100 nF per supply pin, plus bulk)", [
    C("C210", "100n", "+3V3"), C("C211", "100n", "+3V3"), C("C212", "100n", "+3V3"),
    C("C213", "100n", "+3V3"), C("C214", "100n", "+3V3"), C("C215", "100n", "+3V3"),
    C("C216", "100n", "+3V3", fields={"Note": "ADC_AVDD"}),
    C("C217", "100n", "+3V3", fields={"Note": "USB_OTP_VDD"}),
    C("C218", "100n", "+3V3", fields={"Note": "QSPI_IOVDD"}),
    C("C219", "10u 16V", "+3V3", fp=FP_C0805),
    C("C220", "100n", "+1V1"), C("C221", "100n", "+1V1"), C("C222", "100n", "+1V1"),
])

mcu.block("Crystal, reset, BOOTSEL, SWD", [
    Comp("Y201", "Device:Crystal_GND24", "12MHz ABM8-272-T3", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
         {"1": "XIN", "3": "XOUT", "2": "GND", "4": "GND"}),
    C("C230", "15p", "XIN"),
    C("C231", "15p", "XOUT"),
    R("R230", "1k", "XOUT_R", "XOUT"),
    Comp("SW201", "Switch:SW_Push", "RUN", "Button_Switch_SMD:SW_SPST_PTS810", {"1": "RUN", "2": "GND"}),
    Comp("SW202", "Switch:SW_Push", "BOOTSEL", "Button_Switch_SMD:SW_SPST_PTS810", {"1": "BOOTSEL_SW", "2": "GND"}),
    R("R231", "1k", "QSPI_SS", "BOOTSEL_SW"),
    R("R232", "10k", "QSPI_SS", "+3V3", dnp=True),
    Comp("J201", "Connector_Generic:Conn_01x03", "SWD", "Connector_JST:JST_SH_SM03B-SRSS-TB_1x03-1MP_P1.00mm_Horizontal",
         {"1": "SWCLK", "2": "GND", "3": "SWDIO"}),
], "R232 is DNF in the RPi design. SWD pinout matches the Raspberry Pi Debug Probe 3-pin JST-SH.")

mcu.block("USB-C (data + logic power only)", [
    Comp("J202", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
         by_name={"VBUS": "VBUS", "GND": "GND", "SHIELD": "GND", "CC1": "CC1", "CC2": "CC2",
                  "D+": "USB_DP", "D-": "USB_DM"}),
    R("R240", "5.1k", "CC1", "GND"),
    R("R241", "5.1k", "CC2", "GND"),
    R("R242", "27R", "USB_DP", "USB_DP_MCU"),
    R("R243", "27R", "USB_DM", "USB_DM_MCU"),
    Comp("U240", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
         {"1": "USB_DP", "6": "USB_DP", "3": "USB_DM", "4": "USB_DM", "2": "GND", "5": "VBUS"}),
    C("C240", "4.7u 10V", "VBUS", fp=FP_C0805),
])

mcu.block("Optional second flash or PSRAM on QSPI CS1 (DNP)", [
    Comp("U250", "Memory_Flash:W25Q128JVS", "W25Q128JVS (or APS6404L PSRAM)", "Package_SO:SOIC-8_5.23x5.23mm_P1.27mm",
         by_name={"~{CS}": "QSPI_CS1", "CLK": "QSPI_SCLK", "DI(IO0)": "QSPI_SD0", "DO(IO1)": "QSPI_SD1",
                  "IO2": "QSPI_SD2", "IO3": "QSPI_SD3", "VCC": "+3V3", "GND": "GND"}, dnp=True),
    C("C250", "100n", "+3V3", dnp=True),
    R("R250", "10k", "QSPI_CS1", "+3V3"),
], "GPIO0 is XIP_CS1n. Keep R250 fitted: GPIO0 must not float low if U250 is ever fitted.")

mcu.block("Wi-Fi/Bluetooth: Raspberry Pi RM2 (wired like Pico 2 W)", [
    Comp("U260", "tentacle:RM2", "RM2", "tentacle:RaspberryPi_RM2",
         by_name={"VIN": "+3V3", "VDDIO": "+3V3", "WL_ON": "WL_ON", "BT_ON": "WL_ON", "SPI_CLK": "WL_CLK",
                  "SPI_CS": "WL_CS", "SPI_DIN": "WL_DATA", "SPI_DOUT": "WL_DOUT", "~{IRQ}": "WL_IRQ",
                  "GND": "GND"}),
    R("R260", "470R", "WL_DOUT", "WL_DATA"),
    R("R261", "10k", "WL_IRQ", "WL_DATA"),
    C("C260", "10u 10V", "+3V3", fp=FP_C0805),
    C("C261", "100n", "+3V3"),
], "Antenna keep-out: no copper on any layer above RM2 pads 1 and 21; put the antenna end at the board edge.")

mcu.block("Status LED and expansion", [
    R("R270", "1k", "STATUS_LED", "LED_A"),
    Comp("D270", "Device:LED", "green", "LED_SMD:LED_0603_1608Metric", {"2": "LED_A", "1": "GND"}),
    Comp("J270", "Connector_Generic:Conn_01x03", "EXP", "Connector_JST:JST_SH_SM03B-SRSS-TB_1x03-1MP_P1.00mm_Horizontal",
         {"1": "+3V3", "2": "EXP1", "3": "GND"}),
])

# ================================================================ IO sheet
io = Sheet("IO", "io.kicad_sch", "I/O: servo headers, cam switch, LED eye, ToF sensor and satellites")
hdr = []
for i in range(1, 7):
    rail = "VSERVO_A" if i <= 3 else "VSERVO_B"
    hdr += [
        R("R3%02d" % i, "220R", "SERVO%d_PWM" % i, "SERVO%d_SIG" % i),
        Comp("J3%02d" % i, "Connector_Generic:Conn_01x03", "Servo %d" % i,
             "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
             {"1": "SERVO%d_SIG" % i, "2": rail, "3": "GND"}),
        C("C3%02d" % i, "10u 25V", rail, fp=FP_C1206),
    ]
io.block("Tendon servo headers  (1-3 on VSERVO_A, 4-6 on VSERVO_B; pin 1 = signal)", hdr,
         "3.3 V pulses through 220R. HV digital servos accept 3.3 V logic in practice.")
io.block("Cam servo, cocked switch, LED eye", [
    R("R307", "220R", "CAM_PWM", "CAM_SIG"),
    Comp("J307", "Connector_Generic:Conn_01x03", "Cam servo", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
         {"1": "CAM_SIG", "2": "+5V", "3": "GND"}),
    C("C307", "10u 10V", "+5V", fp=FP_C0805),
    Comp("J308", "Connector_Generic:Conn_01x02", "Cam switch", "Connector_JST:JST_SH_SM02B-SRSS-TB_1x02-1MP_P1.00mm_Horizontal",
         {"1": "CAM_SW", "2": "GND"}),
    R("R308", "1k", "CAM_SW", "CAM_HOME"),
    R("R309", "10k", "CAM_HOME", "+3V3"),
    C("C308", "100n", "CAM_HOME"),
    Comp("J309", "Connector_Generic:Conn_01x02", "LED eye", "Connector_JST:JST_SH_SM02B-SRSS-TB_1x02-1MP_P1.00mm_Horizontal",
         {"1": "EYE_A", "2": "EYE_K"}),
    R("R310", "100R", "+5V", "EYE_A", fp="Resistor_SMD:R_0805_2012Metric"),
    Comp("Q301", "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23",
         by_name={"G": "EYE_G", "S": "GND", "D": "EYE_K"}),
    R("R311", "100R", "EYE_EN", "EYE_G"),
    R("R312", "100k", "EYE_G", "GND"),
])
io.block("I2C level shift 3.3 V <-> 1.8 V (all ToF sensors share one bus)", [
    Comp("Q302", "Transistor_FET:BSS138", "BSS138", "Package_TO_SOT_SMD:SOT-23",
         by_name={"G": "+1V8", "S": "SDA_1V8", "D": "SDA_3V3"}),
    Comp("Q303", "Transistor_FET:BSS138", "BSS138", "Package_TO_SOT_SMD:SOT-23",
         by_name={"G": "+1V8", "S": "SCL_1V8", "D": "SCL_3V3"}),
    R("R320", "4.7k", "SDA_3V3", "+3V3"), R("R321", "4.7k", "SCL_3V3", "+3V3"),
    R("R322", "2.2k", "SDA_1V8", "+1V8"), R("R323", "2.2k", "SCL_1V8", "+1V8"),
], "LPn lines are driven open-drain from 3.3 V GPIOs (drive low or float) against 47k pull-ups to 1.8 V.")
io.block("On-board ToF sensor (front)", [
    Comp("U301", "tentacle:VL53L8CX", "VL53L8CX", "tentacle:ST_VL53L8CX_LGA16",
         by_name={"AVDD": "+3V3", "CORE_1V8": "+1V8", "IOVDD": "+1V8", "LPn": "LPN1", "SPI_I2C_N": "TOF1_RST",
                  "NCS": "TOF1_NCS", "SDA/MOSI": "SDA_1V8", "SCL/MCLK": "SCL_1V8", "GPIO1/INT": "TOF1_INT",
                  "GPIO2/SYNC": "TOF1_SYNC", "GND": "GND", "PAD": "GND", "RSVD1": "GND", "RSVD2": "GND",
                  "RSVD3": "GND"}),
    C("C320", "4.7u", "+3V3"), C("C321", "100n", "+3V3"),
    C("C322", "4.7u", "+1V8"), C("C323", "100n", "+1V8"),
    R("R324", "47k", "LPN1", "+1V8"),
    R("R325", "47k", "TOF1_RST", "GND"),
    R("R326", "47k", "TOF1_NCS", "GND"),
    R("R327", "47k", "TOF1_INT", "+1V8"),
    R("R328", "47k", "TOF1_SYNC", "+1V8"),
], "I2C mode. INT is pulled up but not wired to the MCU (1.8 V level); firmware polls. Keep the aperture clear.")
io.block("Satellite ToF connectors (each satellite: VL53L8CX + its own decoupling and 47k pull-ups)", [
    Comp("J310", "Connector_Generic:Conn_01x06", "Satellite L", "Connector_JST:JST_SH_SM06B-SRSS-TB_1x06-1MP_P1.00mm_Horizontal",
         {"1": "+3V3", "2": "+1V8", "3": "GND", "4": "SDA_1V8", "5": "SCL_1V8", "6": "LPN2"}),
    Comp("J311", "Connector_Generic:Conn_01x06", "Satellite R", "Connector_JST:JST_SH_SM06B-SRSS-TB_1x06-1MP_P1.00mm_Horizontal",
         {"1": "+3V3", "2": "+1V8", "3": "GND", "4": "SDA_1V8", "5": "SCL_1V8", "6": "LPN3"}),
])

SHEETS = [power, mcu, io]


# ---------------------------------------------------------------- power flags
def add_power_flags():
    drivers = {}
    loads = {}
    for sh in SHEETS:
        for (_, comps, _) in sh.blocks:
            for c in comps:
                sym = K.get_symbol(c.lib_id)
                for (num, name, et, *_r) in K.symbol_pins(sym):
                    net = c.nets.get(num) or c.by_name.get(name)
                    if not net:
                        continue
                    if et == "power_out":
                        drivers[net] = True
                    if et == "power_in":
                        loads[net] = True
    need = sorted(n for n in loads if n not in drivers)
    flags = [Comp("#FLG%02d" % (i + 1), "power:PWR_FLAG", "PWR_FLAG", "", {"1": n}) for i, n in enumerate(need)]
    power.block("Power flags (ERC only: these nets are driven through passives or connectors)", flags)
    return need


def main():
    flagged = add_power_flags()
    root_tree, root_uuid = K.render_root(
        "menacing-tentacle main board", SHEETS, DATE,
        ["Main board, rev 0.1 schematic.",
         "Power: docs/spec/02-power.md. Board details and GPIO map: docs/spec/03-main-board.md.",
         "Generated net-label schematic: every connection is a global label. Tidy freely.",
         "Footprints named tentacle:* do not exist yet: make them before layout\n"
         "(TPS56637 RPA, VL53L8CX LGA16, RM2, C8 inlet)."])
    K.write(os.path.join(OUT, "menacing-tentacle.kicad_sch"), root_tree)
    allnets = {}
    for i, sh in enumerate(SHEETS):
        tree, nets = K.render_sheet(sh, root_uuid, i + 2, DATE)
        K.write(os.path.join(OUT, sh.filename), tree)
        for n, pins in nets.items():
            allnets.setdefault(n, []).extend(pins)
    single = sorted(n for n, p in allnets.items() if len(p) < 2)
    pro = {
        "meta": {"filename": "menacing-tentacle.kicad_pro", "version": 1},
        "sheets": [[K.uid("root"), "Root"]] + [[sh.uuid, sh.name] for sh in SHEETS],
        "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
        "boards": [], "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
        "text_variables": {},
    }
    with open(os.path.join(OUT, "menacing-tentacle.kicad_pro"), "w") as f:
        json.dump(pro, f, indent=2)
    lib = [K.S("kicad_symbol_lib"), [K.S("version"), 20220914], [K.S("generator"), K.S("kicad_symbol_editor")]]
    for lib_id, sym in K.CUSTOM.items():
        name = lib_id.split(":")[1]
        lib.append([sym[0], name] + sym[2:])
    K.write(os.path.join(OUT, "tentacle.kicad_sym"), lib)
    print("power flags:", flagged)
    print("nets:", len(allnets), "single-pin nets:", single)


if __name__ == "__main__":
    main()
