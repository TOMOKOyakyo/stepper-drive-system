# -*- coding: utf-8 -*-
"""fig14_wiring_dxf.py —— EL-01 系统接线图 rev G（A3）
   分区：左电源线束+相机 / 中控制底板（EL-06 rev C） / 右负载线束
   走线：全部水平或垂直，线号 W1~W11 与 EL-03 一致
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadscene import Scene

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "diagrams")
s = Scene(420.0, 297.0)
s.rect(25, 5, 390, 287, layer="FRAME", width=0.7)

# ---------------- 标题栏 ----------------
TX, TY, TW, TH = 235.0, 5.0, 180.0, 56.0
s.rect(TX, TY, TW, TH, layer="TITLE", width=0.7)
for y in (TY + 14, TY + 24, TY + 34, TY + 44):
    s.line(TX, y, TX + TW, y, layer="TITLE", width=0.4)
for x in (TX + 30, TX + 60, TX + 90, TX + 120, TX + 150):
    s.line(x, TY, x, TY + 44, layer="TITLE", width=0.4)
s.text(TX + 3, TY + 50, "四轴步进驱动系统  系统接线图", 4.4, layer="TITLE")
s.text(TX + 3, TY + 46, "SYSTEM WIRING DIAGRAM", 1.7, layer="NOTE")
s.text(TX + 3, TY + 40, "设计", 2.0, layer="NOTE")
s.text(TX + 33, TY + 40, "制图", 2.0, layer="NOTE")
s.text(TX + 63, TY + 40, "审核", 2.0, layer="NOTE")
s.text(TX + 93, TY + 40, "批准", 2.0, layer="NOTE")
s.text(TX + 123, TY + 40, "日期", 2.0, layer="NOTE")
s.text(TX + 153, TY + 40, "2026-12-27", 1.8, layer="NOTE")
s.text(TX + 3, TY + 30, "图号", 2.0, layer="NOTE")
s.text(TX + 33, TY + 30, "EL-01", 2.3, layer="NOTE")
s.text(TX + 63, TY + 30, "版本", 2.0, layer="NOTE")
s.text(TX + 93, TY + 30, "rev G", 2.1, layer="NOTE")
s.text(TX + 123, TY + 30, "比例", 2.0, layer="NOTE")
s.text(TX + 153, TY + 30, "1:1", 2.1, layer="NOTE")
s.text(TX + 3, TY + 19, "共 1 张   第 1 张", 2.0, layer="NOTE")
s.text(TX + 3, TY + 8, "依据 GB/T 6988.3 接线图 · GB/T 5094 项目代号", 1.6, layer="NOTE")


def conn(x, y, w, h, ref, pins, refloc="top"):
    """连接器：小矩形 + 引脚号 + 引脚名"""
    s.rect(x, y, w, h, layer="SYM", width=0.35)
    if refloc == "left":
        s.text(x - 2.0, y + h / 2 - 0.8, ref, 1.9, layer="NET", align="right")
    else:
        s.text(x + w / 2, y + h + 1.8, ref, 1.9, layer="NET", align="center")
    n = len(pins)
    st = h / (n + 1)
    for i, (no, pn) in enumerate(pins):
        py = y + h - (i + 1) * st
        s.text(x + 1.3, py - 0.6, no, 1.3, layer="TEXT")
        s.text(x + w - 1.3, py - 0.6, pn, 1.3, layer="TEXT", align="right")


def dev(x, y, w, h, tag, name, sub=""):
    s.rect(x, y, w, h, layer="SYM", width=0.45)
    if sub:
        s.text(x + w / 2, y + h / 2 + 1.6, f"{tag}  {name}", 2.1, layer="TEXT", align="center")
        s.text(x + w / 2, y + h / 2 - 3.4, sub, 1.6, layer="NOTE", align="center")
    else:
        s.text(x + w / 2, y + h / 2 + 0.4, f"{tag}  {name}", 2.1, layer="TEXT", align="center")


def wire(x1, y1, x2, y2, label="", lx=None):
    s.line(x1, y1, x2, y2, layer="WIRE", width=0.9)
    if label:
        xx = (x1 + x2) / 2 if lx is None else lx
        s.text(xx, max(y1, y2) + 2.4, label, 1.7, layer="NOTE", align="center")


# =====================================================================
# 控制底板（中）
# =====================================================================
s.rect(150, 62, 120, 190, layer="SYM", width=0.6)
s.text(210, 246, "-A1  控制底板（EL-06 rev C）", 3.0, layer="NET", align="center")
s.text(210, 239.5, "U1 ATmega328P · U2/U3/U4 TMC2209-LA · U6/U7 PT4115", 1.6, layer="NOTE", align="center")
s.text(160, 228, "内部：", 1.6, layer="NOTE")
s.text(160, 222, "U1 ATmega328P-AU + USB-C/CH340C", 1.5, layer="NOTE")
s.text(160, 216, "U5 LM2596  +24V → +5V", 1.5, layer="NOTE")
s.text(160, 210, "U2/U3/U4 TMC2209-LA（板上直焊）", 1.5, layer="NOTE")
s.text(160, 204, "U6/U7 PT4115 → J9 光源", 1.5, layer="NOTE")
s.text(160, 198, "U9~U11 PC817 → J12 相机快门", 1.5, layer="NOTE")

# 左侧连接器 J1 / J2
conn(132, 212, 18, 28, "-J1", [("1", "+24V"), ("2", "0V")])
conn(132, 176, 18, 24, "-J2", [("1", "+24V"), ("2", "0V")])
s.text(128, 186, "备用", 1.5, layer="NOTE", align="right")
conn(132, 70, 18, 26, "-J12", [("1", "CH1"), ("2", "CH2"), ("3", "CH3"), ("4", "COM")])


# 右侧连接器 J6~J11
conn(270, 222, 18, 22, "-J6", [("1", "1A"), ("2", "1B"), ("3", "2A"), ("4", "2B")] , refloc="left")
conn(270, 190, 18, 22, "-J7", [("1", "1A"), ("2", "1B"), ("3", "2A"), ("4", "2B")] , refloc="left")
conn(270, 158, 18, 22, "-J8", [("1", "1A"), ("2", "1B"), ("3", "2A"), ("4", "2B")] , refloc="left")
conn(270, 127, 18, 22, "-J9", [("1", "L1+"), ("2", "L1-"), ("3", "L2+"), ("4", "L2-")] , refloc="left")
conn(270, 96, 18, 26, "-J10", [("1", "+5V"), ("2", "GND"), ("3", "SQ1"),
                               ("4", "SQ2"), ("5", "SQ3"), ("6", "SQ4")], refloc="left")
conn(270, 64, 18, 26, "-J11", [("1", "+24V"), ("2", "0V"), ("3", "OUT"), ("4", "PE"),
                               ("5", "NC"), ("6", "NC")], refloc="left")

# =====================================================================
# 左：开关电源
# =====================================================================
dev(36, 206, 78, 42, "-G1", "开关电源 24V/5A")
dev(36, 68, 78, 30, "-CAM", "相机快门", "J12：3 路光耦隔离")
s.line(114, 83, 132, 83, layer="WIRE", width=0.9)
s.text(123, 85.4, "W11 4×0.3 屏蔽", 1.7, layer="NOTE", align="center")
s.text(112, 230.0, "+V", 1.6, layer="TEXT", align="right")
s.text(112, 220.6, "-V", 1.6, layer="TEXT", align="right")
s.text(112, 212.4, "PE", 1.6, layer="TEXT", align="right")
s.line(114, 230.67, 132, 230.67, layer="WIRE", width=0.9)
s.line(114, 221.33, 132, 221.33, layer="WIRE", width=0.9)
s.text(123, 233.1, "W1", 1.7, layer="NOTE", align="center")
s.text(123, 223.7, "W2", 1.7, layer="NOTE", align="center")
# PE 保护接地
s.line(114, 213, 124, 213, layer="WIRE", width=0.9)
s.line(124, 213, 124, 205, layer="WIRE", width=0.9)
for i, w in enumerate((7, 5, 3)):
    s.line(124 - w / 2, 205 - i * 1.6, 124 + w / 2, 205 - i * 1.6, layer="SYM", width=0.4)
s.text(126, 201, "W3", 1.7, layer="NOTE")

# =====================================================================
# 右：负载
# =====================================================================
dev(320, 220, 76, 26, "-M1", "57 步进电机", "转台 R")
dev(320, 188, 76, 26, "-M2", "28HS30", "X1 平移滑台")
dev(320, 156, 76, 26, "-M3", "28HS30", "X2 平移滑台")
dev(320, 124, 76, 28, "-L1/-L2", "光源", "L1 背光源 · L2 同轴光源")
dev(320, 94, 76, 30, "-SQ1~4", "碰撞限位", "X1 / X2 各 2 个")
dev(320, 62, 34, 30, "-P4", "GX16-6")
dev(370, 62, 40, 30, "-B1", "接近开关", "TL-Q5MC1-Z")

wire(288, 233, 320, 233, "W4  4×0.5")
wire(288, 201, 320, 201, "W5  4×0.5")
wire(288, 169, 320, 169, "W6  4×0.5")
wire(288, 138, 320, 138, "W7  4×0.5")
wire(288, 109, 320, 109, "W8  6×0.3")
wire(288, 77, 320, 77, "W9  6×0.3 屏蔽")
wire(354, 77, 370, 77, "W10 3×0.3")

# =====================================================================
# 说明
# =====================================================================
s.text(32, 150, "说明：", 2.2)
s.text(32, 144, "1. 线号 W1~W11 与 EL-03 接线表一一对应；粗线为线束（多芯）。", 1.8)
s.text(32, 138, "2. 接插件引脚定义见 EL-03 表 B；UNO 引脚分配见 EL-03 表 C。", 1.8)
s.text(32, 132, "3. 线束分配：W1~W3 电源 · W4~W6 电机 · W7 光源 · W8 限位 · W9~W10 传感器 · W11 相机。", 1.8)
s.text(32, 126, "4. 三轴驱动均为 TMC2209-LA（U2/U3/U4），直焊在底板上。", 1.8)
s.text(32, 120, "5. 转台零点 B1 经 P4（GX16-6 六芯航空头）→ J11，芯位 1~4 有效，5/6 备用。", 1.8)
s.text(32, 114, "6. 光源由底板 U6/U7 = PT4115 恒流驱动，经 J9 四芯输出：1=L1+ 2=L1- 3=L2+ 4=L2-。", 1.8)
s.text(32, 108, "7. -J2 为 +24V 备用输出，本配置未接负载。", 1.8)
s.text(32, 102, "8. 相机快门由 J12（三路光耦隔离 CH1/CH2/CH3+COM）→ W11 接 -CAM，详见 EL-07。", 1.8)

s.to_dxf(os.path.join(OUT, "接线图_EL-01.dxf"))
s.to_png(os.path.join(OUT, "接线图_EL-01.png"), dpi=200)
print("ok")
