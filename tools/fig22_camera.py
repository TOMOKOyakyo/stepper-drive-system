# -*- coding: utf-8 -*-
"""fig22_camera_shutter.py —— EL-07 相机快门隔离输出接口 rev A（A4）
   3 路 PC817 光耦无源开关：CAM1/CAM2/CAM3 -> J12(CH1/CH2/CH3 + COM)
"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cadscene import Scene

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "diagrams")
W, H = 297.0, 210.0
s = Scene(W, H)
s.rect(5, 5, 287, 200, layer="FRAME", width=0.5)
s.rect(9, 9, 279, 192, layer="FRAME", width=0.35)

# ---------------- 标题栏 ----------------
BX0, BX1 = 198.0, 288.0
s.rect(BX0, 9, BX1 - BX0, 49, layer="TITLE", width=0.5)
for y in (50, 42, 34, 26, 20, 14):
    s.line(BX0, y, BX1, y, layer="TITLE", width=0.25)
s.line(BX0 + 16, 14, BX0 + 16, 58, layer="TITLE", width=0.25)
s.line(236, 26, 236, 58, layer="TITLE", width=0.25)
s.line(264, 26, 264, 58, layer="TITLE", width=0.25)
s.text(BX0 + 2, 53.5, "原理图", 2.2)
s.text(BX0 + 18, 53.8, "相机快门隔离输出接口", 2.0)
s.text(238, 53.5, "日期", 1.7)
s.text(266, 53.5, "2026-12-15", 1.7)
s.text(BX0 + 2, 45.5, "板子", 2.2)
s.text(BX0 + 18, 45.5, "V1.0 rev A", 2.0)
s.text(238, 45.5, "图号", 1.7)
s.text(266, 45.5, "EL-07", 1.9)
s.text(BX0 + 2, 37.5, "图页", 2.2)
s.text(BX0 + 18, 37.5, "P1", 2.0)
s.text(238, 37.5, "版本", 1.7)
s.text(266, 37.5, "rev A", 1.9)
s.text(BX0 + 2, 29.5, "绘制", 2.2)
s.text(238, 29.5, "尺寸", 1.7)
s.text(266, 29.5, "A4", 1.9)
s.text(BX0 + 2, 22.5, "审阅", 2.2)
s.text(BX0 + 18, 16.2, "四轴步进驱动系统", 2.6)
s.text(BX0 + 2, 10.8, "JLCEDA 风格", 1.5)
s.text(242, 10.8, "页 1 共 1", 1.7)


def res_h(x, y, w=10.0):
    s.rect(x - w / 2, y - 1.5, w, 3.0, layer="SYM", width=0.28)
    s.line(x - w / 2, y, x - w / 2 - 3, y, layer="WIRE")
    s.line(x + w / 2, y, x + w / 2 + 3, y, layer="WIRE")


def ic_box(x, y, w, h, ref, name, left, right):
    s.rect(x, y, w, h, layer="SYM", width=0.4)
    s.text(x + 1.0, y + h + 1.5, ref, 1.6, layer="NET")
    s.text(x + 7.0, y + h + 1.5, name, 1.3, layer="NET")
    for side, pins in (("L", left), ("R", right)):
        n = len(pins)
        st = h / (n + 1)
        for i, (no, pn, net) in enumerate(pins):
            py = y + h - (i + 1) * st
            if side == "L":
                s.text(x + 0.9, py - 0.45, str(no), 0.85, layer="TEXT")
                s.text(x + 3.4, py - 0.5, pn, 1.0, layer="TEXT")
                s.line(x, py, x - 4.5, py, layer="WIRE")
                if net:
                    s.text(x - 5.5, py - 0.5, net, 1.15, layer="NET", align="right")
            else:
                s.text(x + w - 0.9, py - 0.45, str(no), 0.85, layer="TEXT", align="right")
                s.text(x + w - 3.4, py - 0.5, pn, 1.0, layer="TEXT", align="right")
                s.line(x + w, py, x + w + 4.5, py, layer="WIRE")
                if net:
                    s.text(x + w + 5.5, py - 0.5, net, 1.15, layer="NET")


def conn(x, y, w, h, ref, pins):
    s.rect(x, y, w, h, layer="SYM", width=0.32)
    s.text(x + w / 2, y + h + 1.6, ref, 1.8, layer="NET", align="center")
    n = len(pins)
    st = h / (n + 1)
    for i, (no, pn, net) in enumerate(pins):
        py = y + h - (i + 1) * st
        s.text(x + 1.1, py - 0.55, no, 1.15, layer="TEXT")
        s.text(x + w - 1.1, py - 0.55, pn, 1.15, layer="TEXT", align="right")
        s.line(x + w, py, x + w + 4.5, py, layer="WIRE")
        if net:
            s.text(x + w + 5.5, py - 0.55, net, 1.2, layer="NET")


def table(x, y_top, cols, rows, head, rh=4.4, hh=5.2):
    tw = sum(cols)
    s.rect(x, y_top, tw, hh, layer="SYM", width=0.4)
    cx = x
    for i, h in enumerate(head):
        s.text(cx + 1.4, y_top + 1.6, h, 2.1)
        cx += cols[i]
    yy = y_top
    for r in rows:
        yy -= rh
        s.line(x, yy, x + tw, yy, layer="SYM", width=0.18)
        cx = x
        for i, cell in enumerate(r):
            s.text(cx + 1.4, yy + 1.3, cell, 1.9)
            cx += cols[i]
    s.rect(x, yy, tw, y_top + hh - yy, layer="SYM", width=0.4)
    cx = x
    for i in range(len(cols) - 1):
        cx += cols[i]
        s.line(cx, yy, cx, y_top + hh, layer="SYM", width=0.18)


s.text(16, 195, "相机快门隔离输出（3 路，PC817）", 3.4)
s.text(16, 189, "MCU 侧 5V 与相机侧完全隔离；每路 = 一个无源开关（CHx <-> COM）", 1.7, layer="NOTE")

channels = [
    ("CH1", "CAM1", "R32", "U9", "LED1", 165),
    ("CH2", "CAM2", "R33", "U10", "LED2", 135),
    ("CH3", "CAM3", "R34", "U11", "LED3", 105),
]
for ch, cam, rref, uref, lednet, y in channels:
    s.text(16, y - 0.7, cam, 1.7, layer="NET")
    s.line(30, y, 31, y, layer="WIRE")
    res_h(39, y)
    s.text(39, y + 4.2, rref + " 1k", 1.3, layer="NET", align="center")
    s.text(48.5, y - 0.7, lednet, 1.6, layer="NET")
    ic_box(66, y - 9, 22, 18, uref, "PC817",
           [(1, "A", lednet), (2, "K", "0V")],
           [(3, "C", ch), (4, "E", "COM")])
    s.text(102, y + 1.2, f"CH{ch[-1]}", 1.6, layer="NET")
    s.text(102, y - 4.0, "COM", 1.6, layer="NET")
    s.line(98, y + 1.5, 101, y + 1.5, layer="WIRE")
    s.line(98, y - 3.7, 101, y - 3.7, layer="WIRE")

# J12
conn(140, 126, 14, 28, "J12", [("1", "CH1", "CH1"), ("2", "CH2", "CH2"),
                               ("3", "CH3", "CH3"), ("4", "COM", "COM")])
s.text(145, 160, "相机接口（预留）", 1.5, layer="NOTE", align="center")

# 映射表
table(14, 80, [22, 22, 22, 80], [
    ("1", "CH1", "D7", "CAM1（可配 FOCUS 或 SHUTTER）"),
    ("2", "CH2", "D4", "CAM2（可配 SHUTTER 或 FOCUS）"),
    ("3", "CH3", "A5", "CAM3（备用/闪光同步）"),
    ("4", "COM", "—", "隔离公共端（相机端 GND / SLEEVE）"),
], ["J12 脚", "网络", "MCU", "建议用途"])

# 说明
notes = [
    "1. 每路 PC817 光耦：MCU 输出高 → LED 亮 → 光敏管导通（CHx–COM 短接）；默认上电低，断开。",
    "2. 普通相机快门线（2.5/3.5mm TRS）：SLEEVE→COM，FOCUS→CHx，SHUTTER→CHy；不用半按对焦时只接 SHUTTER。",
    "3. 工业相机光耦触发输入（5–24V）：TRIG+ 经限流电阻（按相机手册，常 1k–4.7k）→ CHx，TRIG− → COM；COM 与板 0V 隔离，勿共地。",
    "4. 软件：CAM 1|2|3 ON/OFF 设电平；PULSE 1|2|3 [ms] 打脉宽；SHUTTER [ms] 默认 CH1 脉冲（缺省 100ms）。",
    "5. 引脚：CH1=D7、CH2=D4、CH3=A5；D4/D7 原 B 轴（B 轴取消），A5 原 EN2（三轴 TMC2209 ENN 已并接 D8）。",
    "6. 相机型号/快门线未定，J12 为通用 4P 端子预留；确认后可按实物换成 2.5mm TRS 座或对应插头。",
    "7. 注意：光耦开关仅用于小信号触发，不要直接切电机/大电流；需要与光源同步时可用 PULSE 后用 LIGHT 指令或改固件联动。",
]
for i, line in enumerate(notes):
    s.text(14, 48 - i * 4.3, line, 1.35, layer="NOTE")

s.to_dxf(os.path.join(OUT, "相机快门接口_EL-07.dxf"))
s.to_png(os.path.join(OUT, "相机快门接口_EL-07.png"), dpi=220)
print("ok")
