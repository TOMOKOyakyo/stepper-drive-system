# -*- coding: utf-8 -*-
"""fig17_wiretable.py —— EL-03 接线表 rev F（集成版 EL-06 rev C + 相机 J12）"""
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
s.text(TX + 3, TY + 50, "四轴步进驱动系统  接线表", 4.4, layer="TITLE")
s.text(TX + 3, TY + 46, "WIRING SCHEDULE", 1.7, layer="NOTE")
s.text(TX + 3, TY + 40, "设计", 2.0, layer="NOTE")
s.text(TX + 33, TY + 40, "制图", 2.0, layer="NOTE")
s.text(TX + 63, TY + 40, "审核", 2.0, layer="NOTE")
s.text(TX + 93, TY + 40, "批准", 2.0, layer="NOTE")
s.text(TX + 123, TY + 40, "日期", 2.0, layer="NOTE")
s.text(TX + 153, TY + 40, "2026-12-27", 1.8, layer="NOTE")
s.text(TX + 3, TY + 30, "图号", 2.0, layer="NOTE")
s.text(TX + 33, TY + 30, "EL-03", 2.3, layer="NOTE")
s.text(TX + 63, TY + 30, "版本", 2.0, layer="NOTE")
s.text(TX + 93, TY + 30, "rev F", 2.1, layer="NOTE")
s.text(TX + 123, TY + 30, "比例", 2.0, layer="NOTE")
s.text(TX + 153, TY + 30, "—", 2.1, layer="NOTE")
s.text(TX + 3, TY + 19, "共 1 张   第 1 张", 2.0, layer="NOTE")
s.text(TX + 3, TY + 8, "配合 EL-01 接线图 / EL-06 原理图", 1.6, layer="NOTE")


def table(x, y_top, cols, rows, head, fh=2.3, fb=2.1, rh=4.6, hh=5.4):
    tw = sum(cols)
    s.rect(x, y_top, tw, hh, layer="SYM", width=0.45)
    cx = x
    for i, h in enumerate(head):
        s.text(cx + 1.4, y_top + 1.7, h, fh)
        cx += cols[i]
    yy = y_top
    for r in rows:
        yy -= rh
        s.line(x, yy, x + tw, yy, layer="SYM", width=0.2)
        cx = x
        for i, cell in enumerate(r):
            s.text(cx + 1.4, yy + 1.4, cell, fb)
            cx += cols[i]
    s.rect(x, yy, tw, y_top + hh - yy, layer="SYM", width=0.45)
    cx = x
    for i in range(len(cols) - 1):
        cx += cols[i]
        s.line(cx, yy, cx, y_top + hh, layer="SYM", width=0.2)


# ================= 表 A 线束表 =================
s.text(30, 290, "表 A　线束表（与 EL-01 线号一致）", 3.4)
A_cols = [12, 30, 52, 40, 70]
A_rows = [
    ("W1", "-G1 +V", "-J1-1", "2×0.75 红", "24V 输入"),
    ("W2", "-G1 -V", "-J1-2", "0.75 黑", "0V 输入"),
    ("W3", "-G1 PE", "机壳 PE", "2.5 黄绿", "保护接地，单点"),
    ("W4", "-J6-1..4", "-M1", "4×0.5", "转台电机（TMC2209 U2）"),
    ("W5", "-J7-1..4", "-M2", "4×0.5", "28HS30 #1（U3）"),
    ("W6", "-J8-1..4", "-M3", "4×0.5", "28HS30 #2（U4）"),
    ("W7", "-J9-1..4", "-L1 / -L2", "4×0.5", "光源：1=L1+ 2=L1- 3=L2+ 4=L2-"),
    ("W8", "-J10-1..6", "-SQ1~-SQ4", "6×0.3", "4 个限位"),
    ("W9", "-J11-1..4", "-P4", "6×0.3 屏蔽", "转台传感器（GX16-6，4 芯用）"),
    ("W10", "-P4-1..3", "-B1 棕/蓝/黑", "3×0.3", "24V / 0V / OUT"),
    ("W11", "-J12-1..4", "-CAM", "4×0.3 屏蔽", "相机快门：1=CH1 2=CH2 3=CH3 4=COM"),
]
table(30, 282, A_cols, A_rows, ["线号", "起点", "终点", "规格", "说明"])

# ================= 表 B 端子定义 =================
s.text(30, 222, "表 B　连接器引脚定义（板上端子）", 3.4)
B_cols = [22, 182]
B_rows = [
    ("-J1", "1=+24V  2=0V"),
    ("-J2", "1=+24V  2=0V（备用）"),
    ("-J6", "1=1A 2=1B 3=2A 4=2B（M1 转台 57 电机）"),
    ("-J7", "1=1A 2=1B 3=2A 4=2B（M2 28HS30）"),
    ("-J8", "1=1A 2=1B 3=2A 4=2B（M3 28HS30）"),
    ("-J9", "1=L1+ 2=L1- 3=L2+ 4=L2-（PT4115 驱动输出）"),
    ("-J10", "1=+5V 2=0V 3=SQ1 4=SQ2 5=SQ3 6=SQ4"),
    ("-J11", "1=+24V 2=0V 3=OUT 4=PE 5/6=NC（GX16-6 对接）"),
    ("-P4", "1=+24V 2=0V 3=OUT 4=PE 5/6=备用（航空六芯）"),
    ("-J12", "1=CH1 2=CH2 3=CH3 4=COM（相机快门，3 路 PC817 隔离）"),
]
table(30, 214, B_cols, B_rows, ["连接器", "引脚定义"], rh=4.2, fb=2.0)

# ================= 表 C UNO 引脚分配 =================
s.text(30, 160, "表 C　主控 U1（ATmega328P-AU，映射同 UNO）引脚分配", 3.4)
C_cols = [26, 46, 76]
C_rows = [
    ("D2", "PUL", "转台 U2 STEP"),
    ("D3", "DIR_R", "转台 U2 DIR"),
    ("D4", "CAM2", "相机 CH2（原 B 轴 STEP）"),
    ("D5", "LIGHT_BG", "L1 背光 U6 DIM（R6 1k，R8 10k 下拉）"),
    ("D6", "LIGHT_CO", "L2 同轴 U7 DIM（R7 1k，R9 10k 下拉）"),
    ("D7", "CAM1", "相机 CH1（原 B 轴 DIR）"),
    ("D8", "EN_ALL", "三轴 TMC2209 ENN 并接"),
    ("D9", "STEP1", "X1 U3 STEP"),
    ("D10", "DIR1", "X1 U3 DIR"),
    ("D11", "—", "空闲（原 EN1）"),
    ("D12", "STEP2", "X2 U4 STEP"),
    ("D13", "DIR2", "X2 U4 DIR"),
    ("A0", "SQ1", "X1 近端限位"),
    ("A1", "SQ2", "X1 远端限位"),
    ("A2", "SQ3", "X2 近端限位"),
    ("A3", "SQ4", "X2 远端限位"),
    ("A4", "IDX", "转台零点（R1 上拉 4.7k）"),
    ("A5", "CAM3", "相机 CH3（原 EN2）"),
    ("5V / GND", "—", "逻辑电源"),
]
table(30, 152, C_cols, C_rows, ["引脚", "网络", "功能"], fb=1.75, rh=3.8, hh=5.0)

# ================= 表 D 光源驱动 =================
s.text(250, 222, "表 D　光源恒流驱动（PT4115）", 3.4)
D_cols = [22, 130]
D_rows = [
    ("U6/L1", "背光源 LC-FL6252-W 2.7W，R4 0.91Ω → 约 0.11A"),
    ("U7/L2", "同轴光源 LC-CO68-W 11.8W，R5 0.20Ω → 约 0.49A"),
    ("L3/L4", "47uH 绕线电感，接 SW 与光源 −"),
    ("D2/D3", "SS34 续流二极管（SW 到 +24V）"),
    ("R6/R7", "1k，D5→U6 DIM_BG，D6→U7 DIM_CO"),
    ("R8/R9", "10k 下拉，上电默认关断"),
    ("C3/C4", "10uF/50V，输入去耦"),
]
table(250, 214, D_cols, D_rows, ["位号", "说明"])

# ================= 说明 =================
s.text(30, 70, "说明：", 2.3)
s.text(30, 64, "1. 线号 W1~W11 与 EL-01 一一对应；引脚定义与 EL-06 rev C / EL-07 原理图一致。", 1.8)
s.text(30, 58, "2. 位号按 GB/T 5094：-G 电源、-U 电子单元、-M 电机、-B 传感器、-J 连接器、-P 插头、-SQ 限位。", 1.8)
s.text(30, 52, "3. 三轴 TMC2209-LA：ENN 并接 D8；1/4 细分 MS1=0 MS2=1；CLK→0V，PDN_UART→0V（待机降流），SPREAD 悬空。", 1.8)
s.text(30, 46, "4. 光源 PT4115 恒流：R4=0.91Ω→0.11A，R5=0.20Ω→0.49A；D5/D6 两路独立 PWM 调光。相机快门 J12（3 路光耦）见 EL-07。", 1.8)
s.text(30, 40, "5. 相机 J12：CH1=D7、CH2=D4、CH3=A5（与 COM 构成无源开关）；W11 为 J12→相机快门线（4 芯屏蔽）。", 1.8)

s.to_dxf(os.path.join(OUT, "接线对照表_EL-03.dxf"))
s.to_png(os.path.join(OUT, "接线对照表_EL-03.png"), dpi=200)
print("ok")
