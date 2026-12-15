# -*- coding: utf-8 -*-
"""fig20_jlceda.py —— EL-05 控制底板原理图 rev D（嘉立创 EDA 风格 A4）
   - 修正光源网络：+24V→Rs→CSN，SW→L→灯−，续流二极管，输入电容，DIM 限流
   - 直线走线、按线束分区：电源 / UNO / 驱动(电机线束) / 光源线束 / 限位传感器线束
"""
import math
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadscene import Scene

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "diagrams")
W, H = 297.0, 210.0
s = Scene(W, H)

# =====================================================================
# 图框 + 分区
# =====================================================================
s.rect(5, 5, W - 10, H - 10, layer="FRAME", width=0.5)
s.rect(9, 9, W - 18, H - 18, layer="FRAME", width=0.35)
for i in range(6):
    x0 = 9 + i * (W - 18) / 6.0
    x1 = 9 + (i + 1) * (W - 18) / 6.0
    xc = (x0 + x1) / 2
    s.text(xc, H - 8, str(i + 1), 2.0, layer="FRAME", align="center")
    s.text(xc, 6.2, str(i + 1), 2.0, layer="FRAME", align="center")
    if i:
        s.line(x0, 9, x0, 5, layer="FRAME", width=0.25)
        s.line(x0, H - 9, x0, H - 5, layer="FRAME", width=0.25)
for i in range(4):
    y0 = 9 + i * (H - 18) / 4.0
    y1 = 9 + (i + 1) * (H - 18) / 4.0
    yc = (y0 + y1) / 2
    ch = "ABCD"[3 - i]
    s.text(7, yc, ch, 2.0, layer="FRAME", align="center")
    s.text(W - 7, yc, ch, 2.0, layer="FRAME", align="center")
    if i:
        s.line(5, y0, 9, y0, layer="FRAME", width=0.25)
        s.line(W - 9, y0, W - 5, y0, layer="FRAME", width=0.25)

# =====================================================================
# 标题栏
# =====================================================================
BX0, BX1 = 198.0, W - 9.0
s.line(BX0, 9, BX1, 9, layer="TITLE", width=0.4)
s.line(BX0, 58, BX1, 58, layer="TITLE", width=0.4)
s.line(BX0, 9, BX0, 58, layer="TITLE", width=0.4)
s.line(BX1, 9, BX1, 58, layer="TITLE", width=0.4)
for y in (50, 42, 34, 26, 20, 14):
    s.line(BX0, y, BX1, y, layer="TITLE", width=0.25)
s.line(BX0 + 16, 14, BX0 + 16, 58, layer="TITLE", width=0.25)
s.line(236, 26, 236, 58, layer="TITLE", width=0.25)
s.line(264, 26, 264, 58, layer="TITLE", width=0.25)
s.line(240, 9, 240, 14, layer="TITLE", width=0.25)

T = lambda x, y, t, sz=2.0, al="left": s.text(x, y, t, sz, layer="TEXT", align=al)
T(BX0 + 2, 53.5, "原理图", 2.3)
T(BX0 + 18, 53.8, "控制底板原理图", 2.1)
T(238, 53.5, "创建日期", 1.8)
T(266, 53.5, "2026-12-14", 1.8)
T(BX0 + 2, 45.5, "板子", 2.3)
T(BX0 + 18, 45.5, "V1.3 rev D", 2.1)
T(238, 45.5, "更新日期", 1.8)
T(266, 45.5, "2026-12-14", 1.8)
T(BX0 + 2, 37.5, "图页", 2.3)
T(BX0 + 18, 37.5, "P1", 2.1)
T(238, 37.5, "版本", 1.9)
T(266, 37.5, "rev D", 2.0)
T(BX0 + 2, 29.5, "绘制", 2.3)
T(238, 29.5, "尺寸", 1.9)
T(266, 29.5, "A4", 2.0)
T(BX0 + 2, 22.5, "审阅", 2.3)
T(BX0 + 18, 16.2, "四轴步进驱动系统", 2.9)
T(BX0 + 2, 10.8, "嘉立创 EDA 风格", 1.7)
T(242, 10.8, "页 1 共 1", 1.9)


# =====================================================================
# 符号
# =====================================================================
def res_h(x, y, w=10.0):
    s.rect(x - w / 2, y - 1.6, w, 3.2, layer="SYM", width=0.28)
    s.line(x - w / 2, y, x - w / 2 - 3, y, layer="WIRE")
    s.line(x + w / 2, y, x + w / 2 + 3, y, layer="WIRE")


def cap_rail(x, ytop, ybot):
    ym = (ytop + ybot) / 2
    s.line(x, ytop, x, ym + 1.6, layer="WIRE")
    s.line(x - 2.4, ym + 1.6, x + 2.4, ym + 1.6, layer="SYM", width=0.32)
    s.line(x - 2.4, ym - 1.6, x + 2.4, ym - 1.6, layer="SYM", width=0.32)
    s.line(x, ym - 1.6, x, ybot, layer="WIRE")


def cap_h(x, y):
    s.line(x - 8, y, x - 1.0, y, layer="WIRE")
    s.line(x - 1.0, y - 2.2, x - 1.0, y + 2.2, layer="SYM", width=0.32)
    s.line(x + 1.0, y - 2.2, x + 1.0, y + 2.2, layer="SYM", width=0.32)
    s.line(x + 1.0, y, x + 8, y, layer="WIRE")


def ind_h(x, y):
    pts = []
    for i in range(4):
        cx = x - 8 + 2 + i * 4
        for j in range(9):
            ang = math.pi - math.pi * j / 8
            pts.append((cx + 2 * math.cos(ang), y + 2 * math.sin(ang)))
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


def conn(x, y, w, h, ref, pins):
    s.rect(x, y, w, h, layer="SYM", width=0.32)
    s.text(x + w / 2, y + h + 1.6, ref, 1.8, layer="NET", align="center")
    n = len(pins)
    st = h / (n + 1)
    for i, (no, pn, net) in enumerate(pins):
        py = y + h - (i + 1) * st
        s.text(x + 1.2, py - 0.55, no, 1.25, layer="TEXT")
        s.text(x + w - 1.2, py - 0.55, pn, 1.25, layer="TEXT", align="right")
        s.line(x + w, py, x + w + 6, py, layer="WIRE")
        if net:
            s.text(x + w + 7, py - 0.55, net, 1.35, layer="NET")


def lbl(x, y, t, sz=1.25, al="left"):
    s.text(x, y, t, sz, layer="NET", align=al)


# =====================================================================
# 1 电源输入（左上）
# =====================================================================
conn(14, 168, 14, 24, "J1", [("1", "24V+", ""), ("2", "0V", "")])
s.line(28, 184, 32, 184, layer="WIRE")
fuse_h(40, 184)
s.line(48, 184, 51, 184, layer="WIRE")
s.line(51, 184, 51, 184, layer="WIRE")
# 二极管手工画（避免与文字压）
s.line(51, 184, 54, 184, layer="WIRE")
s.poly([(54, 186.6), (60.4, 184), (54, 181.4)], layer="SYM", width=0.28)
s.line(60.4, 186.6, 60.4, 181.4, layer="SYM", width=0.32)
s.line(60.4, 184, 84, 184, layer="WIRE")
lbl(86, 182.8, "+24V", 1.7)
s.text(39, 187.2, "F1 5A", 1.3, layer="NET")
s.text(56, 189.0, "D1 SS34", 1.3, layer="NET")
s.line(28, 176, 84, 176, layer="WIRE")
lbl(86, 174.8, "0V", 1.7)
cap_rail(70, 184, 176)
s.text(72.6, 182.2, "C1", 1.2, layer="NET")
s.text(72.6, 179.6, "100u", 1.1, layer="NET")
cap_rail(78, 184, 176)
s.text(80.6, 182.2, "C2", 1.2, layer="NET")
s.text(80.6, 179.6, "100u", 1.1, layer="NET")

# ---- 5V 降压模块 U5 ----
s.rect(150, 176, 40, 22, layer="SYM", width=0.4)
s.text(170, 193, "U5 LM2596", 1.7, layer="NET", align="center")
s.text(170, 188, "24V -> 5V 2A", 1.2, layer="NET", align="center")
s.line(150, 191, 145, 191, layer="WIRE"); lbl(144, 190.2, "+24V", 1.3, al="right")
s.line(150, 181, 145, 181, layer="WIRE"); lbl(144, 180.2, "0V", 1.3, al="right")
s.line(190, 191, 195, 191, layer="WIRE"); lbl(196, 190.2, "+5V", 1.3)
s.line(190, 181, 195, 181, layer="WIRE"); lbl(196, 180.2, "0V", 1.3)

# ---- J2 24V 输出 ----
conn(150, 154, 14, 16, "J2", [("1", "24V+", "+24V"), ("2", "0V", "0V")])

# =====================================================================
# 2 UNO 插座（左）
# =====================================================================
s.rect(14, 64, 40, 92, layer="SYM", width=0.4)
s.text(15, 158.5, "U1", 2.0, layer="NET")
s.text(22, 158.5, "Arduino UNO R3", 1.7, layer="NET")
UNO = [("5V", "+5V"), ("GND", "0V"), ("D2", "PUL"), ("D3", "DIR_R"), ("D8", "ENA_R"),
       ("D9", "STEP1"), ("D10", "DIR1"), ("D11", "EN1"), ("D12", "STEP2"), ("D13", "DIR2"),
       ("A5", "EN2"), ("A0", "SQ1"), ("A1", "SQ2"), ("A2", "SQ3"), ("A3", "SQ4"),
       ("A4", "IDX"), ("D5", "LIGHT_PWM")]
y0 = 152.0
st = 5.25
for i, (pn, net) in enumerate(UNO):
    py = y0 - i * st
    s.text(52, py - 0.55, pn, 1.4, layer="TEXT", align="right")
    s.line(54, py, 59, py, layer="WIRE")
    lbl(60, py - 0.55, net, 1.35)

# =====================================================================
# 3 TMC2209 x3（中）
# =====================================================================
TMC_LEFT = ["EN", "MS1", "MS2", "PDN", "CLK", "STEP", "DIR", "VIO"]
TMC_RIGHT = ["VMOT", "GND", "B2", "B1", "A1", "A2", "DIAG", "INDEX"]


def tmc(bx, by, ref, nets):
    s.rect(bx, by, 30, 38, layer="SYM", width=0.4)
    s.text(bx, by + 40.0, ref, 1.8, layer="NET")
    s.text(bx + 8.5, by + 40.0, "TMC2209", 1.4, layer="NET")
    n = 8
    stp = 38.0 / (n + 1)
    for i, pn in enumerate(TMC_LEFT):
        py = by + 38 - (i + 1) * stp
        s.text(bx + 1.2, py - 0.55, pn, 1.25, layer="TEXT")
        s.line(bx, py, bx - 6, py, layer="WIRE")
        if nets.get(pn):
            lbl(bx - 7, py - 0.55, nets[pn], 1.35, al="right")
    for i, pn in enumerate(TMC_RIGHT):
        py = by + 38 - (i + 1) * stp
        s.text(bx + 28.8, py - 0.55, pn, 1.25, layer="TEXT", align="right")
        s.line(bx + 30, py, bx + 36, py, layer="WIRE")
        if nets.get(pn):
            lbl(bx + 37, py - 0.55, nets[pn], 1.35)


tmc(92, 152, "U2", dict(EN="ENA_R", MS1="0V", MS2="+5V", STEP="PUL", DIR="DIR_R",
                        VIO="+5V", VMOT="+24V", GND="0V",
                        B2="M1B-", B1="M1B+", A1="M1A+", A2="M1A-"))
tmc(92, 106, "U3", dict(EN="EN1", MS1="0V", MS2="+5V", STEP="STEP1", DIR="DIR1",
                        VIO="+5V", VMOT="+24V", GND="0V",
                        B2="M2B-", B1="M2B+", A1="M2A+", A2="M2A-"))
tmc(92, 64, "U4", dict(EN="EN2", MS1="0V", MS2="+5V", STEP="STEP2", DIR="DIR2",
                       VIO="+5V", VMOT="+24V", GND="0V",
                       B2="M3B-", B1="M3B+", A1="M3A+", A2="M3A-"))

# =====================================================================
# 4 电机（右）
# =====================================================================
conn(216, 170, 16, 22, "J6", [("1", "1A", "M1A+"), ("2", "1B", "M1A-"),
                              ("3", "2A", "M1B+"), ("4", "2B", "M1B-")])
conn(216, 140, 16, 22, "J7", [("1", "1A", "M2A+"), ("2", "1B", "M2A-"),
                              ("3", "2A", "M2B+"), ("4", "2B", "M2B-")])
conn(216, 110, 16, 22, "J8", [("1", "1A", "M3A+"), ("2", "1B", "M3A-"),
                              ("3", "2A", "M3B+"), ("4", "2B", "M3B-")])
s.text(216, 197.5, "J6=M1 57(转台)  J7=M2  J8=M3 28HS30", 1.3, layer="NOTE")

# 限位 / 传感器
conn(258, 138, 16, 26, "J10", [("1", "+5V", "+5V"), ("2", "GND", "0V"), ("3", "SQ1", "SQ1"),
                               ("4", "SQ2", "SQ2"), ("5", "SQ3", "SQ3"), ("6", "SQ4", "SQ4")])
s.text(258, 166, "限位线束 W8", 1.3, layer="NOTE")
conn(258, 96, 16, 30, "J11", [("1", "+24V", "+24V"), ("2", "0V", "0V"), ("3", "OUT", "IDX"),
                              ("4", "PE", "PE"), ("5", "NC", ""), ("6", "NC", "")])
s.text(258, 128, "传感器线束 W9（P4 GX16-6）", 1.3, layer="NOTE")

# R1 上拉（接 IDX，经 4.7k 到 +5V）
res_h(205, 82)
lbl(194, 81.2, "IDX", 1.25, al="right")
lbl(216, 81.2, "+5V", 1.25)
s.text(205, 86.4, "R1 4.7k", 1.15, layer="NET", align="center")

# =====================================================================
# 5 光源恒流驱动（PT4115 x2）
# =====================================================================
def pt_block(bx, by, ref):
    s.rect(bx, by, 24, 16, layer="SYM", width=0.4)
    s.text(bx + 1.2, by + 13.2, ref, 1.5, layer="NET")
    s.text(bx + 7.0, by + 13.2, "PT4115", 1.4, layer="NET")
    for pn, dy in (("CSN", 11.0), ("VIN", 7.2), ("GND", 3.4)):
        s.text(bx + 1.2, by + dy - 0.4, pn, 1.15, layer="TEXT")
        s.line(bx, by + dy, bx - 5, by + dy, layer="WIRE")
    for pn, dy in (("SW", 11.0), ("DIM", 4.0)):
        s.text(bx + 22.8, by + dy - 0.4, pn, 1.15, layer="TEXT", align="right")
        s.line(bx + 24, by + dy, bx + 29, by + dy, layer="WIRE")


def led_channel(y, u_ref, r_ref, r_val, l_ref, l_val, d_ref, c_ref, plus_net, minus_net, sw_net):
    """y = CSN/SW 行"""
    res_h(148, y)
    lbl(139, y - 0.8, "+24V", 1.25, al="right")
    s.text(148, y + 3.8, f"{r_ref} {r_val}", 1.1, layer="NET", align="center")
    s.line(156, y, 157, y, layer="WIRE")
    lbl(158, y + 1.4, plus_net, 1.15)
    pt_block(162, y - 11, u_ref)
    lbl(156, y - 2.6, "+24V", 1.15, al="right")
    lbl(156, y - 6.4, "0V", 1.15, al="right")
    s.line(191, y, 194, y, layer="WIRE")
    ind_h(202, y)
    lbl(211, y - 0.8, minus_net, 1.25)
    s.text(202, y + 4.6, f"{l_ref} 47uH", 1.1, layer="NET", align="center")
    lbl(193, y + 1.6, sw_net, 1.1)
    s.line(191, y, 191, y - 13, layer="WIRE")
    s.line(191, y - 13, 194, y - 13, layer="WIRE")
    diode_h(202, y - 13)
    lbl(211, y - 13.8, "+24V", 1.25)
    s.text(202, y - 18.0, d_ref, 1.1, layer="NET", align="center")
    lbl(192, y - 7.6, "DIM", 1.2)
    cap_h(148, y - 17)
    lbl(139, y - 17.8, "+24V", 1.25, al="right")
    lbl(157, y - 17.8, "0V", 1.25)
    s.text(148, y - 13.4, f"{c_ref} 10u", 1.1, layer="NET", align="center")


led_channel(145, "U6", "R4", "0.91R", "L3", "L3", "D2 SS34", "C3", "L1P", "L1N", "SW1")
led_channel(107, "U7", "R5", "0.20R", "L4", "L4", "D3 SS34", "C4", "L2P", "L2N", "SW2")

# R6（DIM 限流）
res_h(148, 120)
lbl(139, 119.2, "LIGHT_PWM", 1.25, al="right")
lbl(157, 119.2, "DIM", 1.25)
s.text(148, 124.2, "R6 1k", 1.1, layer="NET", align="center")

# J9 光源线束插头
conn(16, 20, 14, 22, "J9", [("1", "L1+", "L1P"), ("2", "L1-", "L1N"),
                            ("3", "L2+", "L2P"), ("4", "L2-", "L2N")])
s.text(16, 18, "光源线束 W7", 1.2, layer="NOTE")


def light(x, y, ref, name, mpn, plus_net, minus_net):
    s.rect(x, y, 44, 16, layer="SYM", width=0.32)
    s.text(x + 2, y + 10.6, ref, 1.5, layer="NET")
    s.text(x + 8, y + 10.6, name, 1.5, layer="NET")
    s.text(x + 2, y + 4.0, mpn, 1.2, layer="NET")
    s.line(x, y + 11, x - 6, y + 11, layer="WIRE")
    lbl(x - 7, y + 10.4, plus_net, 1.3, al="right")
    s.line(x, y + 5, x - 6, y + 5, layer="WIRE")
    lbl(x - 7, y + 4.4, minus_net, 1.3, al="right")


light(56, 28, "L1", "背光源", "LC-FL6252-W", "L1P", "L1N")
light(112, 28, "L2", "同轴光源", "LC-CO68-W", "L2P", "L2N")

# =====================================================================
# 说明
# =====================================================================
s.text(14, 61, "1. TMC2209（U2=R 转台，U3=X1，U4=X2，插在 J3/J4/J5 2x8 母座）：1/4 细分 MS1=0 MS2=1；VIO 接 +5V；PDN/CLK/DIAG/INDEX 悬空。", 1.3, layer="NOTE")
s.text(14, 56.5, "2. 光源：U6/U7 = PT4115 恒流驱动，I=0.1V/Rs → R4=0.91Ω≈0.11A(L1)，R5=0.20Ω≈0.49A(L2)；D5→R6(1k)→DIM 调光。", 1.3, layer="NOTE")
s.text(14, 52, "3. +24V 经 J1→F1→D1 送 U2/U3/U4 VMOT、U5、J2、J11、U6/U7；+5V 由 U5 提供（USB 调试时不接 U5 输出）。", 1.3, layer="NOTE")
s.text(14, 47.5, "4. 同网络标号即电气连接。J9=四芯光源插头，J11 对接 P4（GX16-6，1~4 有效）。", 1.3, layer="NOTE")

s.to_dxf(os.path.join(OUT, "控制底板_原理图_EL-05.dxf"))
s.to_png(os.path.join(OUT, "控制底板_原理图_EL-05.png"), dpi=250)
print("ok")
