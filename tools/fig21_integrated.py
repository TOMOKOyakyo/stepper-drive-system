# -*- coding: utf-8 -*-
"""fig21_integrated.py —— EL-06 集成控制底板原理图 rev A（A3）
   ATmega328P-AU + CH340C + USB-C；3x TMC2209-LA 直焊；2x PT4115；LM2596S-5.0
"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadscene import Scene

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "diagrams")
W, H = 420.0, 297.0
s = Scene(W, H)
s.rect(25, 5, 390, 287, layer="FRAME", width=0.7)
TL = "TITLE"

# =====================================================================
# 标题栏
# =====================================================================
TX, TY, TW, TH = 235.0, 5.0, 180.0, 56.0
s.rect(TX, TY, TW, TH, layer=TL, width=0.7)
for y in (TY + 14, TY + 24, TY + 34, TY + 44):
    s.line(TX, y, TX + TW, y, layer=TL, width=0.4)
for x in (TX + 30, TX + 60, TX + 90, TX + 120, TX + 150):
    s.line(x, TY, x, TY + 44, layer=TL, width=0.4)
s.text(TX + 3, TY + 50, "控制底板原理图（集成版）", 4.4, layer=TL)
s.text(TX + 3, TY + 46, "INTEGRATED DRIVER BOARD  /  24V -> 5V  /  3x TMC2209-LA  /  2x PT4115", 1.5, layer="NOTE")
s.text(TX + 3, TY + 40, "设计", 2.0, layer="NOTE")
s.text(TX + 33, TY + 40, "制图", 2.0, layer="NOTE")
s.text(TX + 63, TY + 40, "审核", 2.0, layer="NOTE")
s.text(TX + 93, TY + 40, "批准", 2.0, layer="NOTE")
s.text(TX + 123, TY + 40, "日期", 2.0, layer="NOTE")
s.text(TX + 153, TY + 40, "2026-12-15", 1.8, layer="NOTE")
s.text(TX + 3, TY + 30, "图号", 2.0, layer="NOTE")
s.text(TX + 33, TY + 30, "EL-06", 2.3, layer="NOTE")
s.text(TX + 63, TY + 30, "版本", 2.0, layer="NOTE")
s.text(TX + 93, TY + 30, "rev C", 2.1, layer="NOTE")
s.text(TX + 123, TY + 30, "尺寸", 2.0, layer="NOTE")
s.text(TX + 153, TY + 30, "A3", 2.1, layer="NOTE")
s.text(TX + 3, TY + 19, "共 1 张   第 1 张", 2.0, layer="NOTE")
s.text(TX + 3, TY + 8, "集成版 rev C：三轴 ENN 并接 D8；D7/D4/A5 预留给相机 J12（EL-07）；光源两路独立 DIM（D5/D6）", 1.4, layer="NOTE")


# =====================================================================
# 符号
# =====================================================================
def res_h(x, y, w=10.0):
    s.rect(x - w / 2, y - 1.6, w, 3.2, layer="SYM", width=0.28)
    s.line(x - w / 2, y, x - w / 2 - 3, y, layer="WIRE")
    s.line(x + w / 2, y, x + w / 2 + 3, y, layer="WIRE")


def res_v(x, y, h=9.0):
    s.rect(x - 1.6, y - h / 2, 3.2, h, layer="SYM", width=0.28)
    s.line(x, y + h / 2, x, y + h / 2 + 3, layer="WIRE")
    s.line(x, y - h / 2, x, y - h / 2 - 3, layer="WIRE")


def cap_h(x, y):
    s.line(x - 8, y, x - 1.0, y, layer="WIRE")
    s.line(x - 1.0, y - 2.2, x - 1.0, y + 2.2, layer="SYM", width=0.32)
    s.line(x + 1.0, y - 2.2, x + 1.0, y + 2.2, layer="SYM", width=0.32)
    s.line(x + 1.0, y, x + 8, y, layer="WIRE")


def cap_rail(x, ytop, ybot):
    ym = (ytop + ybot) / 2
    s.line(x, ytop, x, ym + 1.6, layer="WIRE")
    s.line(x - 2.4, ym + 1.6, x + 2.4, ym + 1.6, layer="SYM", width=0.32)
    s.line(x - 2.4, ym - 1.6, x + 2.4, ym - 1.6, layer="SYM", width=0.32)
    s.line(x, ym - 1.6, x, ybot, layer="WIRE")


def ind_h(x, y, width=16.0, n=4):
    pts = []
    r = width / (2.0 * n)
    for i in range(n):
        cx = x - width / 2 + r + i * 2 * r
        for j in range(9):
            ang = math.pi - math.pi * j / 8
            pts.append((cx + r * math.cos(ang), y + r * math.sin(ang)))
    for k in range(len(pts) - 1):
        s.line(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], layer="SYM", width=0.28)


def diode_h(x, y):
    s.line(x - 8, y, x - 3.2, y, layer="WIRE")
    s.poly([(x - 3.2, y + 2.6), (x + 3.2, y), (x - 3.2, y - 2.6)], layer="SYM", width=0.28)
    s.line(x + 3.2, y + 2.6, x + 3.2, y - 2.6, layer="SYM", width=0.32)
    s.line(x + 3.2, y + 2.6, x + 1.9, y + 2.6, layer="SYM", width=0.28)
    s.line(x + 3.2, y - 2.6, x + 4.5, y - 2.6, layer="SYM", width=0.28)
    s.line(x + 3.2, y, x + 8, y, layer="WIRE")


def fuse_h(x, y):
    s.line(x - 8, y, x - 5, y, layer="WIRE")
    s.rect(x - 5, y - 1.8, 10, 3.6, layer="SYM", width=0.28)
    s.line(x - 5, y, x + 5, y, layer="SYM", width=0.22)
    s.line(x + 5, y, x + 8, y, layer="WIRE")


def conn(x, y, w, h, ref, pins, ref_top=True):
    s.rect(x, y, w, h, layer="SYM", width=0.32)
    if ref_top:
        s.text(x + w / 2, y + h + 1.6, ref, 1.7, layer="NET", align="center")
    else:
        s.text(x - 2.0, y + h / 2 - 0.8, ref, 1.7, layer="NET", align="right")
    n = len(pins)
    st = h / (n + 1)
    for i, (no, pn, net) in enumerate(pins):
        py = y + h - (i + 1) * st
        s.text(x + 1.1, py - 0.55, no, 1.1, layer="TEXT")
        s.text(x + w - 1.1, py - 0.55, pn, 1.1, layer="TEXT", align="right")
        s.line(x + w, py, x + w + 4.5, py, layer="WIRE")
        if net:
            s.text(x + w + 5.5, py - 0.55, net, 1.2, layer="NET")


def ic_box(x, y, w, h, ref, name, left, right):
    s.rect(x, y, w, h, layer="SYM", width=0.4)
    s.text(x + 1.0, y + h + 1.6, ref, 1.7, layer="NET")
    s.text(x + 7.0, y + h + 1.6, name, 1.35, layer="NET")
    for side, pins in (("L", left), ("R", right)):
        n = len(pins)
        st = h / (n + 1)
        for i, (no, pn, net) in enumerate(pins):
            py = y + h - (i + 1) * st
            if side == "L":
                s.text(x + 0.9, py - 0.45, str(no), 0.9, layer="TEXT")
                s.text(x + 3.6, py - 0.5, pn, 1.02, layer="TEXT")
                s.line(x, py, x - 4.5, py, layer="WIRE")
                if net:
                    s.text(x - 5.5, py - 0.5, net, 1.15, layer="NET", align="right")
            else:
                s.text(x + w - 0.9, py - 0.45, str(no), 0.9, layer="TEXT", align="right")
                s.text(x + w - 3.6, py - 0.5, pn, 1.02, layer="TEXT", align="right")
                s.line(x + w, py, x + w + 4.5, py, layer="WIRE")
                if net:
                    s.text(x + w + 5.5, py - 0.5, net, 1.15, layer="NET")


def lbl(x, y, t, sz=1.2, al="left", layer="NET"):
    s.text(x, y, t, sz, layer=layer, align=al)


# =====================================================================
# A 电源输入 + 5V 降压
# =====================================================================
s.text(28, 283, "A  24V 输入 / 5V 降压", 3.0)

conn(30, 248, 14, 24, "J1", [("1", "+24V", ""), ("2", "0V", "")])
s.line(44, 264, 52, 264, layer="WIRE")
fuse_h(60, 264)
s.line(68, 264, 72, 264, layer="WIRE")
diode_h(80, 264)
s.line(88, 264, 100, 264, layer="WIRE")
lbl(101, 263.2, "+24V", 1.5)
s.text(56, 267.4, "F1 4A", 1.15)
s.text(78, 267.4, "D1 SS54", 1.15)
s.line(44, 256, 100, 256, layer="WIRE")
lbl(101, 255.2, "0V", 1.5)
cap_rail(110, 264, 256)
s.text(112.4, 262.0, "C1", 1.1)
s.text(112.4, 259.6, "100u", 1.0)
cap_rail(120, 264, 256)
s.text(122.4, 262.0, "C2", 1.1)
s.text(122.4, 259.6, "100u", 1.0)
# TVS
s.line(134, 264, 140, 264, layer="WIRE")
s.line(140, 264, 140, 260, layer="WIRE")
s.rect(137.4, 255.4, 5.2, 4.6, layer="SYM", width=0.28)
s.line(140, 255.4, 140, 256, layer="WIRE")
s.text(143, 261.4, "D5", 1.05, layer="NET")
s.text(143, 258.8, "SMBJ28A", 0.95, layer="NET")

# U5 LM2596S-5.0
ic_box(40, 210, 42, 30, "U5", "LM2596S-5.0",
       [(1, "VIN", "+24V"), (5, "ON/OFF", "0V"), (3, "GND", "0V")],
       [(2, "OUT", "SW5"), (4, "FB", "+5V")])
ind_h(100, 232)
lbl(92, 231.2, "SW5", 1.2, al="right")
lbl(110, 231.2, "+5V", 1.2)
s.text(100, 236.0, "L1 33uH", 1.05, align="center")
diode_h(100, 218)
lbl(92, 217.2, "0V", 1.2, al="right")
lbl(110, 217.2, "SW5", 1.2)
s.text(100, 213.8, "D6 SS34", 1.05, align="center")
cap_h(144, 232)
lbl(136, 231.2, "+5V", 1.2, al="right")
lbl(154, 231.2, "0V", 1.2)
s.text(144, 235.4, "C5 220u", 1.05, align="center")
cap_h(144, 218)
lbl(136, 217.2, "+5V", 1.2, al="right")
lbl(154, 217.2, "0V", 1.2)
s.text(144, 221.4, "C6 100n", 1.05, align="center")

# =====================================================================
# B USB-C / CH340C
# =====================================================================
s.text(176, 283, "B  USB-C / CH340C 下载", 3.0)
conn(180, 240, 14, 26, "J3", [
    ("A4", "VBUS", "VBUS"), ("A5", "CC1", "CC1"), ("B5", "CC2", "CC2"),
    ("A6", "D+", "UD+"), ("A7", "D-", "UD-"), ("A1", "GND", "0V")])
diode_h(240, 270)
lbl(232, 269.2, "VBUS", 1.2, al="right")
lbl(248, 269.2, "+5V", 1.2)
s.text(240, 274.0, "D4 SS14", 1.05, align="center")
cap_h(268, 270)
lbl(260, 269.2, "+5V", 1.2, al="right")
lbl(276, 269.2, "0V", 1.2)
s.text(268, 274.0, "C7 10u", 1.05, align="center")
res_h(240, 256)
lbl(232, 255.2, "CC1", 1.2, al="right")
lbl(248, 255.2, "0V", 1.2)
s.text(240, 252.0, "R11 5.1k", 1.0, align="center")
res_h(240, 246)
lbl(232, 245.2, "CC2", 1.2, al="right")
lbl(248, 245.2, "0V", 1.2)
s.text(240, 242.0, "R12 5.1k", 1.0, align="center")
res_h(240, 236)
lbl(232, 235.2, "UD+", 1.2, al="right")
lbl(248, 235.2, "DP_22", 1.2)
s.text(240, 232.0, "R13 22R", 1.0, align="center")
res_h(240, 226)
lbl(232, 225.2, "UD-", 1.2, al="right")
lbl(248, 225.2, "DM_22", 1.2)
s.text(240, 222.0, "R14 22R", 1.0, align="center")
ic_box(186, 196, 30, 36, "U8", "CH340C",
       [(16, "VCC", "+5V"), (4, "V3", "V3"), (1, "GND", "0V"),
        (2, "TXD", "CH_TX"), (3, "RXD", "CH_RX"), (13, "DTR", "CH_DTR")],
       [(5, "UD+", "DP_22"), (6, "UD-", "DM_22")])
cap_h(266, 218)
lbl(258, 217.2, "V3", 1.2, al="right")
lbl(274, 217.2, "0V", 1.2)
s.text(266, 222.0, "C11 100n", 1.0, align="center")

# =====================================================================
# C 主控 ATmega328P-AU
# =====================================================================
s.text(300, 283, "C  ATmega328P-AU（U1，引脚映射同 UNO）", 3.0)
LEFT = [
    (4, "VCC", "+5V"), (6, "VCC", "+5V"), (18, "AVCC", "+5V"), (20, "AREF", "AREF"),
    (3, "GND", "0V"), (5, "GND", "0V"), (21, "GND", "0V"), (29, "RESET", "RESET"),
    (7, "XTAL1", "XTAL1"), (8, "XTAL2", "XTAL2"),
    (30, "PD0", "CH_TX"), (31, "PD1", "CH_RX"),
    (32, "PD2", "PUL"), (1, "PD3", "DIR_R"), (2, "PD4", "CAM2"), (9, "PD5", "LIGHT_BG"),
]
RIGHT = [
    (10, "PD6", "LIGHT_CO"), (11, "PD7", "CAM1"),
    (12, "PB0", "EN_ALL"), (13, "PB1", "STEP1"), (14, "PB2", "DIR1"),
    (15, "PB3", "SPARE"), (16, "PB4", "STEP2"), (17, "PB5", "DIR2"),
    (23, "PC0", "SQ1"), (24, "PC1", "SQ2"), (25, "PC2", "SQ3"), (26, "PC3", "SQ4"),
    (27, "PC4", "IDX"), (28, "PC5", "CAM3"),
    (19, "ADC6", "NC"), (22, "ADC7", "NC"),
]
ic_box(308, 206, 34, 74, "U1", "ATmega328P-AU", LEFT, RIGHT)
cap_h(344, 196)
lbl(336, 195.2, "+5V", 1.2, al="right")
lbl(352, 195.2, "0V", 1.2)
s.text(344, 192.0, "C12 100n", 1.0, align="center")
cap_h(344, 186)
lbl(336, 185.2, "AREF", 1.2, al="right")
lbl(352, 185.2, "0V", 1.2)
s.text(344, 182.0, "C13 100n", 1.0, align="center")
# 晶振
s.rect(392, 258, 12, 6, layer="SYM", width=0.3)
s.text(398, 261.0, "Y1 16M", 1.0, align="center")
lbl(392, 261.0, "XTAL1", 1.15, al="right")
lbl(404, 261.0, "XTAL2", 1.15)
cap_h(392, 248)
lbl(384, 247.2, "XTAL1", 1.15, al="right")
lbl(400, 247.2, "0V", 1.15)
s.text(392, 244.0, "C8 22p", 1.0, align="center")
cap_h(392, 272)
lbl(384, 271.2, "XTAL2", 1.15, al="right")
lbl(400, 271.2, "0V", 1.15)
s.text(392, 276.0, "C9 22p", 1.0, align="center")
# RESET 上拉 / 自动复位
res_h(392, 236)
lbl(384, 235.2, "+5V", 1.2, al="right")
lbl(400, 235.2, "RESET", 1.2)
s.text(392, 240.0, "R7 10k", 1.0, align="center")
cap_h(392, 226)
lbl(384, 225.2, "CH_DTR", 1.15, al="right")
lbl(400, 225.2, "RESET", 1.2)
s.text(392, 230.0, "C10 100n", 1.0, align="center")
s.rect(392, 208, 12, 6, layer="SYM", width=0.3)
s.text(398, 210.6, "SW1", 1.0, align="center")
lbl(390, 212.0, "RESET", 1.15, al="right")
lbl(406, 210.0, "0V", 1.15)
# ISP
conn(360, 206, 14, 18, "J4", [("1", "MISO", "STEP2"), ("2", "VCC", "+5V"), ("3", "SCK", "DIR2"),
                              ("4", "MOSI", "EN1"), ("5", "RST", "RESET"), ("6", "GND", "0V")])
s.text(360, 202, "ISP", 1.0, layer="NOTE")

# =====================================================================
# D TMC2209 x3
# =====================================================================
s.text(28, 173, "D  三轴步进驱动  TMC2209-LA x3（QFN28，1/4 细分，MS1=0 MS2=1）", 3.0)


def tmc(x0, ref, step, dirn, enn, a_net, b_net, vref_top, vref_bot):
    vref_net = "VREF_" + ref[1:]
    bra_net = "BRA_" + ref[1:]
    brb_net = "BRB_" + ref[1:]
    left = [(2, "ENN", enn), (16, "STEP", step), (19, "DIR", dirn),
            (15, "VCC_IO", "+5V"), (17, "VREF", vref_net), (9, "MS1", "0V"),
            (10, "MS2", "+5V"), (13, "CLK", "0V"), (14, "PDN", "0V"), (7, "SPREAD", "")]
    right = [(22, "VS", "+24V"), (3, "GND", "0V"), (23, "BRA", bra_net),
             (27, "BRB", brb_net), (24, "OA1", a_net + "+"), (21, "OA2", a_net + "-"),
             (26, "OB1", b_net + "+"), (1, "OB2", b_net + "-")]
    ic_box(x0 + 14, 102, 34, 46, ref, "TMC2209-LA", left, right)
    # VREF 分压
    res_v(x0 + 64, 136)
    s.text(x0 + 67, 138, vref_top, 0.95)
    lbl(x0 + 64, 143, "+5V", 1.1, al="center")
    lbl(x0 + 64, 128, vref_net, 1.0, al="center")
    res_v(x0 + 64, 120)
    s.text(x0 + 67, 122, vref_bot, 0.95)
    lbl(x0 + 64, 113, "0V", 1.1, al="center")
    # 采样电阻
    res_h(x0 + 16, 94)
    lbl(x0 + 7, 93.2, bra_net, 1.0, al="right")
    lbl(x0 + 26, 93.2, "0V", 1.1)
    s.text(x0 + 16, 90, "Rs 0.1R", 1.0, align="center")
    res_h(x0 + 46, 94)
    lbl(x0 + 37, 93.2, brb_net, 1.0, al="right")
    lbl(x0 + 56, 93.2, "0V", 1.1)
    s.text(x0 + 46, 90, "Rs 0.1R", 1.0, align="center")
    s.text(x0 + 14, 84, "CPO-CPI 22nF · VCP-VS 100nF · 5VOUT 2.2uF · VCC_IO 100nF · VS 10uF+100nF", 0.9, layer="NOTE")
    s.text(x0 + 14, 80, "CLK→0V · PDN_UART→0V（待机降流） · SPREAD 悬空 · NC(25)→0V · EP(29)→0V · MS1=0 MS2=1 → 1/4", 0.9, layer="NOTE")


tmc(28, "U2", "PUL", "DIR_R", "EN_ALL", "M1A", "M1B", "10k", "10k")
tmc(110, "U3", "STEP1", "DIR1", "EN_ALL", "M2A", "M2B", "53.6k", "10k")
tmc(192, "U4", "STEP2", "DIR2", "EN_ALL", "M3A", "M3B", "53.6k", "10k")

# =====================================================================
# E PT4115 x2
# =====================================================================
s.text(288, 173, "E  光源恒流驱动  PT4115 x2（R4=0.91R / R5=0.20R）", 3.0)


def led_channel(y, ref, rref, rval, lref, dref, cref, plus_net, minus_net, sw_net, dim_net):
    res_h(304, y + 11)
    lbl(296, y + 10.2, "+24V", 1.15, al="right")
    lbl(314, y + 10.2, plus_net, 1.15)
    s.text(304, y + 14.6, rref + " " + rval, 1.0, align="center")
    ic_box(334, y, 26, 18, ref, "PT4115",
           [(4, "CSN", plus_net), (5, "VIN", "+24V"), (2, "GND", "0V")],
           [(1, "SW", sw_net), (3, "DIM", dim_net)])
    ind_h(388, y + 11)
    lbl(380, y + 10.2, sw_net, 1.15, al="right")
    lbl(398, y + 10.2, minus_net, 1.15)
    s.text(388, y + 14.6, lref + " 47uH", 1.0, align="center")
    diode_h(388, y + 1)
    lbl(380, y + 0.2, sw_net, 1.15, al="right")
    lbl(398, y + 0.2, "+24V", 1.15)
    s.text(388, y - 3.6, dref + " SS34", 1.0, align="center")
    cap_h(304, y + 1)
    lbl(296, y + 0.2, "+24V", 1.15, al="right")
    lbl(314, y + 0.2, "0V", 1.15)
    s.text(304, y - 3.6, cref + " 10u", 1.0, align="center")


led_channel(140, "U6", "R4", "0.91R", "L3", "D2", "C3", "L1P", "L1N", "SW1", "DIM_BG")
led_channel(108, "U7", "R5", "0.20R", "L4", "D3", "C4", "L2P", "L2N", "SW2", "DIM_CO")
res_h(334, 92)
lbl(326, 91.2, "LIGHT_BG", 1.15, al="right")
lbl(344, 91.2, "DIM_BG", 1.15)
s.text(334, 96.0, "R6 1k", 1.0, align="center")
res_h(372, 92)
lbl(364, 91.2, "DIM_BG", 1.15, al="right")
lbl(382, 91.2, "0V", 1.15)
s.text(372, 96.0, "R8 10k", 1.0, align="center")
res_h(334, 82)
lbl(326, 81.2, "LIGHT_CO", 1.15, al="right")
lbl(344, 81.2, "DIM_CO", 1.15)
s.text(334, 86.0, "R7 1k", 1.0, align="center")
res_h(372, 82)
lbl(364, 81.2, "DIM_CO", 1.15, al="right")
lbl(382, 81.2, "0V", 1.15)
s.text(372, 86.0, "R9 10k", 1.0, align="center")

# =====================================================================
# F 接插件
# =====================================================================
s.text(28, 70, "F  接插件（与 EL-01 / EL-03 相同）", 2.6)
conn(28, 38, 14, 20, "J6", [("1", "1A", "M1A+"), ("2", "1B", "M1A-"),
                            ("3", "2A", "M1B+"), ("4", "2B", "M1B-")])
conn(52, 38, 14, 20, "J7", [("1", "1A", "M2A+"), ("2", "1B", "M2A-"),
                            ("3", "2A", "M2B+"), ("4", "2B", "M2B-")])
conn(76, 38, 14, 20, "J8", [("1", "1A", "M3A+"), ("2", "1B", "M3A-"),
                            ("3", "2A", "M3B+"), ("4", "2B", "M3B-")])
conn(100, 38, 14, 20, "J9", [("1", "L1+", "L1P"), ("2", "L1-", "L1N"),
                             ("3", "L2+", "L2P"), ("4", "L2-", "L2N")])
conn(126, 38, 14, 24, "J10", [("1", "+5V", "+5V"), ("2", "GND", "0V"), ("3", "SQ1", "SQ1"),
                              ("4", "SQ2", "SQ2"), ("5", "SQ3", "SQ3"), ("6", "SQ4", "SQ4")])
conn(152, 38, 14, 24, "J11", [("1", "+24V", "+24V"), ("2", "0V", "0V"), ("3", "OUT", "IDX"),
                              ("4", "PE", "PE"), ("5", "NC", ""), ("6", "NC", "")])
conn(210, 38, 14, 24, "J2", [("1", "+24V", "+24V"), ("2", "0V", "0V")])
res_h(186, 52)
lbl(178, 51.2, "IDX", 1.15, al="right")
lbl(194, 51.2, "+5V", 1.15)
s.text(186, 56.0, "R1 4.7k", 1.0, align="center")

# =====================================================================
# 备注
# =====================================================================
notes = [
    "同网络标号即相连。TMC2209：MS1=0、MS2=1 → 1/4 细分（R_PPR=800）；Rs=0.1R。U2（57 电机）VREF=+5V/2→2.5V→约 1.9A RMS；U3/U4（28HS30）VREF=5V×10/(53.6+10)≈0.79V→约 0.6A RMS。",
    "光源：L1 2.7W→0.11A（R4=0.91R，D5→R6 1k→DIM_BG，R8 10k 下拉）；L2 11.8W→0.49A（R5=0.20R，D6→R7 1k→DIM_CO，R9 10k 下拉）；两路可独立开关/调光。J9：1=L1+ 2=L1- 3=L2+ 4=L2-。",
    "+5V 由 U5（LM2596S-5.0）提供，USB 5V 经 D4（SS14）并联；两者同时供电时板载 5V 略高。",
    "ISP 烧录时 PB4/PB5 会翻转（STEP2/DIR2），请断开电机或先烧好 Optiboot（Arduino Uno）bootloader 后改用 USB 上传。U1 需预置 bootloader。",
    "三轴 TMC2209 ENN 并接 EN_ALL（D8）；D7/D4/A5 预留给相机 3 路隔离输出（J12，见 EL-07）；原 B 轴取消。本图未做 ERC，打板前按 EL-03/EL-07 逐网核对。",
]
for i, line in enumerate(notes):
    s.text(28, 31 - i * 4.0, line, 1.05, layer="NOTE")
s.text(28, 35.2, "注：", 1.5, layer="NOTE")

s.to_dxf(os.path.join(OUT, "控制底板_原理图_EL-06.dxf"))
s.to_png(os.path.join(OUT, "控制底板_原理图_EL-06.png"), dpi=200)
print("ok")
