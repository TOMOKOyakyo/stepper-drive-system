# -*- coding: utf-8 -*-
"""建 BOM：按参考文件（BOM_电子电气实践原理图）的 9 列格式生成"""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter

OUT = r"D:\document\deepseek-harness\default-workspace\电机驱动环境\BOM"
os.makedirs(OUT, exist_ok=True)
PATH = os.path.join(OUT, "BOM_四轴步进驱动系统_2026-12-12.xlsx")

HEAD = ["No.", "Quantity", "Comment", "Designator", "Footprint", "Value",
        "Manufacturer Part", "Manufacturer", "Supplier Part"]
WIDTHS = [4.3, 9.3, 27.0, 40.0, 28.0, 22.0, 24.0, 24.0, 20.0]

# ---------------- 整机 BOM ----------------
SYS = [
    # Comment, Qty, Designator, Footprint, Value, MPN, Manufacturer, Supplier
    ("24V 开关电源", 1, "G1", "MODULE-PSU-S120", "24V/5A 120W", "S-120-24", "明纬(兼容)", "淘宝"),
    ("57 步进电机", 1, "M1", "MOTOR-NEMA23", "2.84A 1.8°", "57BYGH250", "国产", "淘宝"),
    ("28HS30 步进电机", 2, "M2,M3", "MOTOR-28", "0.6A 1.8°", "28HS30-0604A-013", "国产", "淘宝"),
    ("碰撞开关模块", 4, "SQ1,SQ2,SQ3,SQ4", "SW-TH_KY031-3P", "5V/常开", "碰撞开关模块", "国产", "淘宝"),
    ("GX16-4 航空插头", 3, "P1,P2,P3", "CONN-TH_GX16-4", "4 芯", "GX16-4", "国产", "淘宝"),
    ("端子排 UK-2.5B 6 位", 1, "X1", "TERM-TH_UK2.5B-6P", "24A 6 位", "UK-2.5B-6P", "国产", "淘宝"),
    ("端子排 KF2EDG-5.08 2P", 1, "X2", "CONN-TH_KF2EDG-5.08-2P", "2P 5.08", "KF2EDG-5.08-2P", "国产", "淘宝"),
    ("电机线 4×0.5 屏蔽", 3, "W4,W5,W6", "WIRE-4X0.5", "4×0.5mm²", "RVVP 4×0.5", "国产", "淘宝"),
    ("电源线 2×0.75", 2, "W1,W2", "WIRE-2X0.75", "2×0.75mm²", "RVV 2×0.75", "国产", "淘宝"),
    ("接地线 2.5 黄绿", 1, "W3", "WIRE-PE", "2.5mm²", "BVR 2.5 黄绿", "国产", "淘宝"),
    ("光源线 4×0.5", 1, "W7", "WIRE-4X0.5", "4×0.5mm²", "RVVP 4×0.5", "国产", "淘宝"),
    ("信号线 6×0.3 屏蔽", 2, "W8,W9", "WIRE-6X0.3", "6×0.3mm² 屏蔽", "TRVVP 6×0.3", "国产", "淘宝"),
    ("传感器线 3×0.3", 1, "W10", "WIRE-3X0.3", "3×0.3mm²", "RVVP 3×0.3", "国产", "淘宝"),
    ("相机快门线 4×0.3 屏蔽", 1, "W11", "WIRE-4X0.3", "4×0.3mm² 屏蔽", "RVVP 4×0.3", "国产", "淘宝"),
    ("接近开关（转台零点）", 1, "B1", "SW-TH_PROX_Q5MC1", "5mm NPN 常开", "TL-Q5MC1-Z", "国产", "淘宝"),
    ("GX16-6 航空插头（公母对）", 1, "P4", "CONN-TH_GX16-6", "6 芯", "GX16-6", "国产", "淘宝"),
    ("背光源 LC-FL 系列", 1, "L1", "LIGHT-BACKLIGHT-80X68", "白光 80×68 24V 2.7W", "LC-FL6252-W", "国产", "嘉立创"),
    ("同轴光源 LC-CO 系列", 1, "L2", "LIGHT-COAXIAL-90X68X69.5", "白光 90×68×69.5 24V 11.8W", "LC-CO68-W", "国产", "嘉立创"),
]

# ---------------- 底板 BOM（EL-04） ----------------
PCB = [
    # ---- 接插件 ----
    ("KF2EDG-5.08 2P", 2, "J1,J2", "CONN-TH_KF2EDG-5.08-2P", "2P 5.08", "KF2EDG-5.08-2P", "KEFA(科发)", "立创"),
    ("KF2EDG-5.08 4P", 4, "J6,J7,J8,J9", "CONN-TH_KF2EDG-5.08-4P", "4P 5.08", "KF2EDG-5.08-4P", "KEFA(科发)", "立创"),
    ("KF2EDG-3.81 6P", 2, "J10,J11", "CONN-TH_KF2EDG-3.81-6P", "6P 3.81", "KF2EDG-3.81-6P", "KEFA(科发)", "立创"),
    ("KF2EDG-3.81 4P", 1, "J12", "CONN-TH_KF2EDG-3.81-4P", "4P 3.81", "KF2EDG-3.81-4P", "KEFA(科发)", "立创"),
    ("USB-C 16P 母座", 1, "J3", "USB-C-SMD_16P", "USB 2.0", "TYPE-C-16P", "国产", "立创"),
    ("2.54 排针 2x3", 1, "J4", "HDR-TH_6P-P2.54-2R", "ISP", "2.54-2*3P", "BOOMELE(博穆)", "立创"),
    # ---- 电源 ----
    ("贴片保险丝 4A", 1, "F1", "FUSE-SMD-2410", "4A 慢熔", "2410-4A", " Littelfuse/国产", "立创"),
    ("肖特基二极管 SS54", 1, "D1", "SMA_L4.3-W2.6-LS5.2-RD", "40V/5A", "SS54", "MDD(辰达)", "立创"),
    ("TVS SMBJ28A", 1, "D5", "SMB_L4.6-W3.6-LS5.6-RD", "28V 600W", "SMBJ28A", "MDD(辰达)", "立创"),
    ("电解电容 100uF/50V", 2, "C1,C2", "CAP-TH_D6.3-P2.5", "100uF", "50YXJ100M", "RUBYCON(红宝石)", "立创"),
    ("LM2596S-5.0", 1, "U5", "TO-263-5", "5V 3A 固定", "LM2596S-5.0", "TI/国产", "立创"),
    ("功率电感 33uH", 1, "L1", "IND-SMD_10x10", "33uH 3A", "CDRH104-330", "国产", "立创"),
    ("肖特基二极管 SS34", 1, "D6", "SMA_L4.3-W2.6-LS5.2-RD", "40V/3A", "SS34", "MDD(辰达)", "立创"),
    ("电解电容 220uF/16V", 1, "C5", "CAP-TH_D6.3-P2.5", "220uF", "16YXJ220M", "RUBYCON(红宝石)", "立创"),
    ("陶瓷电容 100nF/50V", 1, "C6", "C0603", "100nF", "CL10B104KB8NNNC", "SAMSUNG(三星)", "立创"),
    # ---- USB / 串口 ----
    ("肖特基二极管 SS14", 1, "D4", "SMA_L4.3-W2.6-LS5.2-RD", "40V/1A", "SS14", "MDD(辰达)", "立创"),
    ("陶瓷电容 10uF/16V", 1, "C7", "C0805", "10uF", "CL21A106KAYNNNE", "SAMSUNG(三星)", "立创"),
    ("电阻 5.1k", 2, "R11,R12", "R-SMD_0603", "5.1k 1%", "0603WAF5101T5E", "UNI-ROYAL(厚声)", "立创"),
    ("电阻 22R", 2, "R13,R14", "R-SMD_0603", "22R 1%", "0603WAF220JT5E", "UNI-ROYAL(厚声)", "立创"),
    ("USB 转串口 CH340C", 1, "U8", "SOP-16", "5V 内置晶振", "CH340C", "WCH(沁恒)", "立创"),
    ("陶瓷电容 100nF/50V", 1, "C11", "C0603", "100nF", "CL10B104KB8NNNC", "SAMSUNG(三星)", "立创"),
    # ---- 主控 ----
    ("ATmega328P-AU", 1, "U1", "TQFP-32_7x7mm_P0.8mm", "16MHz 5V 带 bootloader", "ATmega328P-AU", "Microchip", "立创"),
    ("无源晶振 16MHz", 1, "Y1", "XTAL-SMD_3225", "16MHz 20pF", "X322516MLB4SI", "YXC(扬兴)", "立创"),
    ("陶瓷电容 22pF", 2, "C8,C9", "C0603", "22pF", "CL10C220JB8NNNC", "SAMSUNG(三星)", "立创"),
    ("陶瓷电容 100nF/50V", 2, "C12,C13", "C0603", "100nF", "CL10B104KB8NNNC", "SAMSUNG(三星)", "立创"),
    ("电阻 10k", 1, "R7", "R-SMD_0603", "10k 1%", "0603WAF1002T5E", "UNI-ROYAL(厚声)", "立创"),
    ("陶瓷电容 100nF/50V", 1, "C10", "C0603", "100nF", "CL10B104KB8NNNC", "SAMSUNG(三星)", "立创"),
    ("轻触复位按键", 1, "SW1", "SW-SMD_6x3.5", "6×3.5 贴片", "TS-1187A-B-A-B", "XKB(星坤)", "立创"),
    # ---- 步进驱动 ----
    ("TMC2209-LA", 3, "U2,U3,U4", "VQFN-28-1EP_5x5mm_P0.5mm", "4.75~29V 2A RMS", "TMC2209-LA", "ADI(Trinamic)", "立创"),
    ("合金电阻 0.1R 1% 2512", 6, "R20-R25", "R-SMD_2512", "0.1R 1% 1W", "2512-0.1R-1%", "UNI-ROYAL(厚声)", "立创"),
    ("电阻 10k", 4, "R26,R27,R29,R31", "R-SMD_0603", "10k 1%", "0603WAF1002T5E", "UNI-ROYAL(厚声)", "立创"),
    ("电阻 53.6k", 2, "R28,R30", "R-SMD_0603", "53.6k 1%", "0603WAF5362T5E", "UNI-ROYAL(厚声)", "立创"),
    ("陶瓷电容 22nF/50V", 3, "C20-C22", "C0603", "22nF", "CL10B223KB8NNNC", "SAMSUNG(三星)", "立创"),
    ("陶瓷电容 100nF/50V", 3, "C23-C25", "C0603", "100nF", "CL10B104KB8NNNC", "SAMSUNG(三星)", "立创"),
    ("陶瓷电容 2.2uF/16V", 3, "C26-C28", "C0603", "2.2uF", "CL10A225KO8NNNC", "SAMSUNG(三星)", "立创"),
    ("陶瓷电容 100nF/50V", 3, "C29-C31", "C0603", "100nF", "CL10B104KB8NNNC", "SAMSUNG(三星)", "立创"),
    ("陶瓷电容 10uF/50V", 3, "C32-C34", "C0805", "10uF 50V", "CL21A106KBFNNNE", "SAMSUNG(三星)", "立创"),
    ("陶瓷电容 100nF/50V", 3, "C35-C37", "C0603", "100nF", "CL10B104KB8NNNC", "SAMSUNG(三星)", "立创"),
    # ---- 光源驱动 ----
    ("LED 恒流驱动 PT4115", 2, "U6,U7", "SOT-89-5", "6~30V 1.2A", "PT4115", "PowTech(华润矽威)", "立创"),
    ("合金电阻 0.91R 1%", 1, "R4", "R-SMD_1206", "0.91R 1%", "1206W4F9100T5E", "UNI-ROYAL(厚声)", "立创"),
    ("合金电阻 0.20R 1%", 1, "R5", "R-SMD_1206", "0.20R 1%", "1206W4F2000T5E", "UNI-ROYAL(厚声)", "立创"),
    ("电阻 1k", 5, "R6,R7,R32,R33,R34", "R-SMD_0603", "1k 1%", "0603WAF1001T5E", "UNI-ROYAL(厚声)", "立创"),
    ("电阻 10k", 2, "R8,R9", "R-SMD_0603", "10k 1%", "0603WAF1002T5E", "UNI-ROYAL(厚声)", "立创"),
    ("功率电感 47uH", 2, "L3,L4", "IND-SMD_6x6", "47uH 1A", "CDRH6045-470NC", "国产", "立创"),
    ("肖特基二极管 SS34", 2, "D2,D3", "SMA_L4.3-W2.6-LS5.2-RD", "40V/3A", "SS34", "MDD(辰达)", "立创"),
    ("陶瓷电容 10uF/50V", 2, "C3,C4", "C1206", "10uF", "CL31B106KBHNNNE", "SAMSUNG(三星)", "立创"),
    ("电阻 4.7k", 1, "R1", "R-SMD_0603", "4.7k 1%", "0603WAF4701T5E", "UNI-ROYAL(厚声)", "立创"),
    # ---- 相机快门隔离 ----
    ("光耦 PC817", 3, "U9,U10,U11", "SOP-4", "PC817", "PC817C", "SHARP/国产", "立创"),
]


def build_sheet(ws, rows):
    ws.append(HEAD)
    for i, (comment, qty, des, fp, val, mpn, mfr, sup) in enumerate(rows, start=1):
        ws.append([str(i), qty, comment, des, fp, val, mpn, mfr, sup])

    font = Font(name="宋体", size=11)
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=9):
        for c in row:
            c.font = font
            if c.column in (1, 2):
                c.alignment = Alignment(horizontal="center", vertical="center")
            else:
                c.alignment = Alignment(vertical="center")
    for i, w in enumerate(WIDTHS, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


wb = Workbook()
ws1 = wb.active
ws1.title = "BOM_V1.0_四轴步进驱动_2026-12-12"
build_sheet(ws1, SYS)

ws2 = wb.create_sheet("BOM_V1.0_控制底板_2026-12-12")
build_sheet(ws2, PCB)

# ---------------- 说明页 ----------------
ws3 = wb.create_sheet("说明")
notes = [
    ["项目", "内容"],
    ["文件说明", "四轴步进驱动系统（转台 R + 平移 X1/X2）电气 BOM，格式参照 BOM_电子电气实践原理图。"],
    ["页 1", "整机 BOM：采购模块 + 线材 + 限位，用于整机装配。"],
    ["页 2", "控制底板 BOM（rev D，集成版 EL-06）：ATmega328P-AU+CH340C+USB-C、TMC2209-LA x3、PT4115 x2、LM2596S-5.0、接插件等，全部贴片/直插在板上。"],
    ["板载 vs 外购", "页 1 是外购件（模块/电机/光源/线材）；页 2 是必须焊在底板上的件。"],
    ["", ""],
    ["转台零点", "B1 TL-Q5MC1-Z 电感式接近开关（NPN 常开），棕=24V 蓝=0V 黑=OUT → UNO A4"],
    ["", "黑线需 4.7k 上拉到 UNO 5V（R1）；NPN 开集，未触发 HIGH、触发 LOW"],
    ["", "经 P4（GX16-6）转接：1=+24V 2=0V 3=OUT 4=屏蔽 5/6 备用"],
    ["", "挡块用钢/铁质，端面间隙 1.5~2.5mm，每圈一个脉冲"],
    ["光源", "L1 = LC-FL6252-W 底部背光源 80×68 白光；L2 = LC-CO68-W 同轴光源 90×68×69.5 白光"],
    ["", "均为 24V 供电（接 X1-2 / X1-4），单只约 0.2~0.4A，两只合计约 10~15W"],
    ["", "驱动：两颗 PT4115 恒流降压芯片（U6→L1，U7→L2），D5 经 R6 1k 接 DIM 调光"],
    ["", "电流设定：I=0.1/Rs → R4=0.91R（L1≈0.11A,2.7W）、R5=0.20R（L2≈0.49A,11.8W）；L3/L4=47uH；D2/D3=SS34"],
    ["", "两路独立调光：D5→R6 1k→U6 DIM_BG（R8 10k 下拉，背光）；D6→R7 1k→U7 DIM_CO（R9 10k 下拉，同轴光）；固件 LIGHT BG/CO <0-255>"],
    ["", "相机快门：J12 3 路光耦隔离（U9-U11 PC817 + R32-R34 1k）：CH1=D7、CH2=D4、CH3=A5，COM 隔离地；见 EL-07。三轴 TMC2209 ENN 并接 D8，B 轴取消。"],
    ["继电器", "本项目不装 DFR0144（固件 USE_RELAY_SHIELD=0），D4/D6/D7 预留；电容/二极管/电阻在底板 BOM"],
    ["", "加光源后整机峰值约 80W，120W 电源仍有余量"],
    ["限位开关分配", "SQ1 = X1 轴近端 → UNO A0"],
    ["", "SQ2 = X1 轴远端 → UNO A1"],
    ["", "SQ3 = X2 轴近端 → UNO A2"],
    ["", "SQ4 = X2 轴远端 → UNO A3"],
    ["接线方式", "碰撞开关 3 脚：VCC→5V、GND→GND、OUT→对应数字口；常开型用 INPUT_PULLUP，触发为 LOW。"],
    ["固件影响", "Config.h 已按 4 限位更新：BUMP_HOME_X=0，A0~A3 限位，A4 转台零点，D5 光源 PWM。"],
    ["", ""],
    ["与参考 BOM 的差异", "参考为纯 SMT 贴片 BOM（立创 C 编号）；本项目以模块化采购为主，多数件在淘宝，故 Supplier Part 标“淘宝”。"],
    ["Supplier Part", "标“立创”的件可在立创商城按 Manufacturer Part 检索下单，编号未逐一核对，下单前请核对封装。"],
    ["保险选择", "整机峰值 2.2~2.5 A，选 5 A 慢熔；若只调试单轴可先用 3 A。"],
    ["线径依据", "24V 主回路按 2.5A 计算，0.75mm² 足够；电机线按 1A/相选 0.5mm²。"],
    ["变更记录", "2026-12-12 初版；2026-12-14 rev C：TMC2209 x3、PT4115 x2、GX16-6；2026-12-15 rev D：集成化，UNO/TMC/ LM2596 模块改为板上芯片，加 USB-C+CH340C，R4/R5 改 0.91R/0.20R。"],
    ["", ""],
    ["采购链接", "碰撞开关：https://e.tb.cn/h.jHB8GGfT1aTuUGy?tk=uqWd6lx9JZP"],
    ["", "开关电源（24V 多档）：https://e.tb.cn/h.jHbjY2Cvdqqlsqt?tk=QOaf6jR4Ssx"],
    ["选型提醒", "开关电源选 24V/5A（120W）；50W(2.2A) 峰值不够，两轴同时动会掉压。"],
]
for r in notes:
    ws3.append(r)
for row in ws3.iter_rows(min_row=1, max_row=ws3.max_row, max_col=2):
    for c in row:
        c.font = Font(name="宋体", size=11)
        c.alignment = Alignment(vertical="center", wrap_text=True)
ws3.column_dimensions["A"].width = 20
ws3.column_dimensions["B"].width = 90

wb.save(PATH)
print("saved:", PATH)
print("rows:", ws1.max_row - 1, "+", ws2.max_row - 1)
