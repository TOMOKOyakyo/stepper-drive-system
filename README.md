# 四轴步进驱动系统 · 控制底板与光源驱动

> **[薄片拍摄 · 整盘采集与 R01 控制板交接入口](review/geoslide-r01/)**
> 下文为原系统。R01 使用 D4 作为急停反馈，原固件 v1.3 将它配置为相机快门输出。请勿混用。R01 尚未布线，禁止投板。

> 机械概念设计课程项目（2024 级机械设计，学号 022401106）
>
> **集成版（EL-06 rev A）**：UNO、TMC2209 模块、LM2596 模块已替换为板载芯片（ATmega328P-AU + CH340C + USB-C、TMC2209-LA ×3、LM2596S-5.0），预计控制板约 95×75 mm（接插件仍用 KF2EDG）。

三轴运动控制 + 两路机器视觉光源：
- **R 轴**：57 步进电动转台（分度）
- **X1 / X2 轴**：2 × 28HS30 平移滑台（偏振片移入/移出）
- **光源**：背光源 LC-FL6252-W + 同轴光源 LC-CO68-W
- **限位**：X1/X2 各 2 个碰撞限位（共 4 个）+ 转台零点接近开关

控制器：Arduino UNO R3；驱动：3 × **TMC2209**（全部步进轴）；光源恒流：2 × **PT4115**。

![控制底板原理图 EL-05 rev D](diagrams/控制底板_原理图_EL-05.png)

---

## 1. 当前版本

| 文件 | 版本 | 日期 |
|---|---|---|
| 控制底板原理图 EL-05 | rev D | 2026-12-14 |
| 系统接线图 EL-01 | rev G | 2026-12-27 |
| 接线对照表 EL-03 | rev F | 2026-12-27 |
| 集成控制板原理图 EL-06 | rev C | 2026-12-15 |
| 相机快门接口 EL-07 | rev A | 2026-12-15 |
| BOM | rev F | 2026-12-27 |
| 固件 StepperDrive | v1.3 | 2026-12-15 |

---

## 2. 硬件配置（BOM 摘要）

| 位号 | 型号 | 说明 |
|---|---|---|
| G1 | 24 V / 5 A（120 W，S-120-24） | 系统电源 |
| F1 / D1 | 5 A 保险 / SS34 | 24 V 输入保护 |
| C1 / C2 | 100 µF / 50 V | 母线滤波 |
| U1 | ATmega328P-AU（TQFP-32，16 MHz，UNO bootloader） | 主控，引脚映射同 UNO；配 U8 CH340C + J3 USB-C 下载 |
| U5 | LM2596S-5.0（TO-263-5） | 24 V → 5 V；USB 5 V 经 D4 二极管 OR |
| U2 / U3 / U4 | TMC2209-LA（QFN-28 5×5） | 直焊；U2=转台 R（1.9 A RMS，VREF 2.5 V），U3=X1、U4=X2（0.6 A RMS，53.6 k/10 k）；Rs=0.1 Ω；三轴 ENN 并接 D8 |
| U6 / U7 | PT4115（SOT-89-5） | L1 / L2 恒流驱动 |
| R4 / R5 | 0.91 Ω / 0.20 Ω | 按灯实际参数：I = 0.1 V / Rs → 0.11 A（L1 2.7 W）/ 0.49 A（L2 11.8 W） |
| L3 / L4 | 47 µH | PT4115 储能电感 |
| D2 / D3 | SS34 | 续流二极管 |
| C3 / C4 | 10 µF / 50 V | 光源驱动输入去耦 |
| R6 / R7 | 1 kΩ | D5→U6 DIM_BG、D6→U7 DIM_CO 串联电阻 |
| R8 / R9 | 10 kΩ | DIM_BG / DIM_CO 下拉，保证上电默认关灯 |
| U9~U11 / R32~R34 / J12 | PC817 ×3 / 1 kΩ ×3 / 4P | 相机快门 3 路隔离输出（J12：CH1/CH2/CH3/COM）；见 EL-07 |
| R1 | 4.7 kΩ | 转台零点信号上拉到 5 V |
| M1 | 57 步进（57BYGH250，2.84 A） | 转台 |
| M2 / M3 | 28HS30（0.6 A） | X1 / X2 平移滑台 |
| SQ1~SQ4 | 碰撞开关模块 | 4 路限位 |
| B1 / P4 | TL-Q5MC1-Z / GX16-6 | 转台零点接近开关（NPN 常开，经六芯航空头） |
| L1 / L2 | LC-FL6252-W / LC-CO68-W | 24 V 白光背光源 / 同轴光源 |

完整清单见 [BOM/BOM_四轴步进驱动系统_2026-12-12.xlsx](BOM/BOM_四轴步进驱动系统_2026-12-12.xlsx)（整机 20 项 + 底板 18 项 + 说明页）。

---

## 3. 引脚分配（主控 U1：ATmega328P-AU，映射同 UNO）

| 引脚 | 网络 | 功能 |
|---|---|---|
| D2 / D3 | PUL / DIR_R | U2 TMC2209（转台 R） |
| D9 / D10 | STEP1 / DIR1 | U3 TMC2209（X1） |
| D11 | — | 空闲（原 EN1） |
| D12 / D13 | STEP2 / DIR2 | U4 TMC2209（X2） |
| D8 | EN_ALL | 三轴 TMC2209 ENN 并接，共用使能 |
| A0 ~ A3 | SQ1 ~ SQ4 | X1 近/远端、X2 近/远端限位 |
| A4 | IDX | 转台零点（J11 经 P4 六芯航空头） |
| D5 | LIGHT_BG | → R6 1 kΩ → U6 DIM（L1 背光调光）；R8 10 kΩ 下拉 |
| D6 | LIGHT_CO | → R7 1 kΩ → U7 DIM（L2 同轴光调光）；R9 10 kΩ 下拉 |
| D7 / D4 / A5 | CAM1 / CAM2 / CAM3 | 相机快门 3 路光耦隔离输出（J12，EL-07）；D4/D7 原 B 轴，B 轴取消 |
| 5 V / GND | — | 逻辑电源（D0/D1 留给 USB 串口） |

**TMC2209 设置**：standalone 模式，1/4 细分（MS1=0，MS2=1）；VIO 接 +5 V；CLK→0 V、PDN_UART→0 V（自动待机降流）、SPREAD 悬空；DIAG/INDEX 未用。

**连接器**
- J1：24 V 输入；J2：24 V 备用输出
- J6 / J7 / J8：电机 4P（1=1A 2=1B 3=2A 4=2B）→ M1 / M2 / M3
- J9：光源 4P（1=L1+ 2=L1- 3=L2+ 4=L2-）
- J10：限位 6P（1=+5V 2=GND 3~6=SQ1~SQ4）
- J11：转台传感器 6P（1=+24V 2=0V 3=OUT 4=PE 5/6=NC）→ P4 GX16-6
- J12：相机快门 3 路光耦隔离（1=CH1 2=CH2 3=CH3 4=COM），W11 相机快门线 4×0.3 屏蔽，见 EL-07

> ⚠ 下单/焊接前**对照 TMC2209 模块丝印确认 VIO / VCC_IO 脚**（不同厂家有差异，个别模块已内部接好）。
> 光源电流按实际灯板额定电流调整 R4 / R5；偏大会过流、偏小会偏暗。

---

## 4. 仓库结构

```
├── README.md                    本文件
├── .gitignore
├── BOM/                         物料清单（xlsx，JLC 格式三页）
├── diagrams/                    当前图纸
│   ├── 接线图_EL-01.dxf / .png          系统接线图 rev E
│   ├── 相机快门接口_EL-07.dxf / .png    相机快门隔离接口 rev A
│   ├── 接线对照表_EL-03.dxf / .png      线束/端子/引脚/光源驱动表 rev D
│   ├── 控制底板_原理图_EL-05.dxf / .png  原理图 rev D（A4 嘉立创风格，模块版）
│   └── 控制底板_原理图_EL-06.dxf / .png  集成版原理图 rev A（A3，芯片直焊）
├── docs/                        设计/调试文档 01~09（部分写于 rev B 时期，见文档头提示）
├── firmware/
│   ├── README.md                固件说明、串口命令表
│   ├── StepperDrive/            四轴固件（UNO，AccelStepper）
│   └── SlideBench/              单轴滑台调试固件
├── tools/                       图纸/BOM 生成脚本（Python + Pillow/openpyxl）
│   ├── cadscene.py              Scene → DXF(R12, GBK) + PNG 渲染
│   ├── fig14_wiring_dxf.py      EL-01
│   ├── fig17_wiretable.py       EL-03
│   ├── fig20_jlceda.py          EL-05
│   ├── make_bom.py              BOM xlsx
│   ├── flash.bat                arduino-cli 烧录脚本
│   └── serial-cmd.bat / .ps1    串口命令小工具
└── legacy/                      历史文件（rev B 时期的图/旧硬件文档/参考截图）
```

**没有放进仓库**：`tools/arduino-cli/`（本地编译工具链，约 37 MB，已在 .gitignore 中）。

---

## 5. 固件

```bash
# 编译（需安装 arduino:avr core）
arduino-cli compile --fqbn arduino:avr:uno firmware/StepperDrive
# 烧录
arduino-cli upload -p COMx --fqbn arduino:avr:uno firmware/StepperDrive
```

- 依赖库：**AccelStepper**（1.64）
- 编译结果：Flash **18890 B (58%)**，RAM **462 B (22%)**
- 串口 115200，命令见 [firmware/README.md](firmware/README.md)，常用：
  `?` / `HELP` / `PARAM` / `IO` / `MOVE R 90` / `HOME R` / `HOME ALL` / `LIGHT BG 200` / `LIGHT CO 150` / `CAM 1 ON` / `PULSE 1 100` / `SHUTTER 100`…

---

## 6. 快速上手（上电顺序）

1. 断电检查：24 V 与 0 V、5 V 与 24 V 之间不短路；限位、传感器接线按 EL-03。
2. 先断 24 V，用 USB 给 UNO，打开串口 115200，`?` 应回 `POS ...`。
3. 接上 24 V，用 `LIGHT BG 200` / `LIGHT CO 150` 分别试两路光源（`LIGHT 0` 全关）；`IO` 看限位/零点电平。
4. 逐轴 `MOVE` 小角度/小位移，确认方向后 `HOME R` / `HOME X`。
5. 详细验收流程见 [docs/03-调试与验收.md](docs/03-调试与验收.md)（部分步骤按新方案调整）。

---

## 7. 已知事项 / 待办

- EL-02 线束走向图、EL-04 控制底板 PCB 定义目前仍是 **rev B 旧版**（对应 DM542/DRV8825），已归入 `legacy/diagrams/`，待按 rev D 重绘。
- `docs/` 中 01/02/04/05/07/08/09 写于 rev B 阶段（文首有提示），接线与驱动器参数请以 EL-05 / EL-03 / BOM 为准。
- 固件 **B 轴已取消**（原 D4/D7 让给相机 CH2/CH1）；当前物理轴为 R、X（X1）、A（X2）。
- 相机型号未定，J12 为 3 路通用光耦隔离预留；确定后可能需按相机接口换端子（2.5mm TRS / 工业 I/O）。
- 串口下载需 CH340 驱动（板载 USB 转串口）。

---

## 8. 变更记录

| 日期 | 变更 |
|---|---|
| 2026-12-12 | 初版：4 碰撞限位、光源、控制底板 |
| 2026-12-14 | rev C：三轴全部改 TMC2209 ×3；转台传感器改 GX16-6；光源改为 2 × PT4115 恒流驱动（补 Rs/电感/续流/电容/DIM 限流）；BOM 同步；rev D/rev E 整理图纸 |
