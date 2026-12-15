# 固件说明 · StepperDrive v1.0

> 4 轴步进控制固件，Arduino UNO R3。
> 已用 `arduino-cli 1.5.2` + `arduino:avr@1.8.8` 实际编译通过：**Flash 20680 B (64%)，RAM 475 B (23%)**，无警告。

---

## 1. 依赖

只有一个库：**AccelStepper**（Mike McCauley）。

Arduino IDE → 工具 → 管理库 → 搜索 `AccelStepper` → 安装（1.64 已验证）。

---

## 2. 编译上传

1. Arduino IDE 打开 `firmware/StepperDrive/StepperDrive.ino`
   （必须整个文件夹一起打开，`.h`/`.cpp` 不能单独打开）
2. 开发板：**Arduino Uno**
3. 端口：选 UNO 的 COM 口
4. 点「验证 → 上传」
5. 打开串口监视器，波特率 **115200**，行结束符选「换行 (LF)」

> 命令行方式（可选）：
> `arduino-cli compile --fqbn arduino:avr:uno firmware/StepperDrive`
> `arduino-cli upload -p COM3 --fqbn arduino:avr:uno firmware/StepperDrive`

---

## 3. 文件结构

| 文件 | 内容 |
|---|---|
| `StepperDrive.ino` | 主程序：串口命令解析、状态输出、setup/loop |
| `Config.h` | **只改这个文件**：引脚、细分、导程、速度、限位 |
| `Axis.h` / `Axis.cpp` | 单轴对象：封装 AccelStepper + 使能 + 限位 + 两段式回零 |

---

## 4. 串口命令表

命令不区分大小写，**每行一条，回车结束**。

| 命令 | 说明 | 示例 |
|---|---|---|
| `?` | 打印四轴位置、限位、使能、忙闲 | `?` |
| `HELP` | 打印命令帮助 | `HELP` |
| `PARAM` | 打印机械参数（脉冲当量、行程） | `PARAM` |
| `IO` | 打印输入输出状态 | `IO` |
| `G90` / `G91` | 绝对 / 相对坐标模式 | `G91` |
| `MOVE <轴> <值>` | 绝对定位（deg 或 mm） | `MOVE R 90` |
| `MOVR <轴> <值>` | 相对移动 | `MOVR X 10` |
| `JOG <轴> <速度>` | 连续走，符号为方向；`STOP` 停止 | `JOG X 2` / `JOG X -2` |
| `HOME <轴>` / `HOME ALL` | 回零（R、X、A 有限位；B 无） | `HOME R` |
| `STOP` | 平滑减速停 | `STOP` |
| `!` | 立即停（急停） | `!` |
| `ENABLE <轴\|ALL>` | 使能（锁轴） | `ENABLE ALL` |
| `LIMP <轴\|ALL>` | 释放（可手转） | `LIMP R` |
| `SPD <轴> <值>` | 设最大速度（°/s 或 mm/s） | `SPD R 180` |
| `ACC <轴> <值>` | 设加速度 | `ACC R 600` |
| `ZERO <轴>` | 当前位置置 0 | `ZERO X` |
| `POS <A\|B>` | 两点定位：走到 A（0）或 B（45 mm） | `POS B` |
| `TOGGLE` | A↔B 来回切，自动计数 | `TOGGLE` |
| `BUMPHOME` | 撞停归零（无传感器方案） | `BUMPHOME` |
| `RLY <1-4> ON\|OFF` | 继电器（仅 USE_RELAY_SHIELD=1 时存在） | `RLY 1 ON` |
| `LIGHT <0-255>` | 两灯同时 PWM（PT4115 DIM） | `LIGHT 200` |
| `LIGHT BG <0-255>` / `LIGHT CO <0-255>` | 背光 L1（D5）/ 同轴光 L2（D6）独立 PWM；0=关 | `LIGHT BG 200`、`LIGHT CO 120` |
| `CAM <1-3> ON\|OFF` | 相机光耦输出电平（CH1=D7/CH2=D4/CH3=A5） | `CAM 1 ON` |
| `PULSE <1-3> [ms]` | 相机输出打一个脉宽（缺省 100ms） | `PULSE 2 50` |
| `SHUTTER [ms]` | CH1 快门脉冲（缺省 100ms） | `SHUTTER 100` |
| `WAIT` | 阻塞等待运动结束（最长 60 s） | `WAIT` |

**轴号**：`R` 转台 · `X` 滑台 X1 · `A` 滑台 X2（2830）。B 轴已取消（原 D4/D7 让给相机输出）。三轴 ENN 并接共用 D8。

**典型回显**

```
? 
POS R=90.000 X=10.000 A=0.000 B=0.000
LIM X-=0 X+=0 R0=1 EN R/X/A/B=1/1/1/1
MODE ABS IDLE
```

---

## 5. 上手三步

```
PARAM              ← 确认参数跟自己机器一致
IO                 ← 确认限位/原点电平（按下变 0）
MOVE R 10          ← 转 10°，观察方向与角度
```

然后：

```
HOME ALL
MOVE R 45
WAIT
MOVE R 0
```

---

## 6. 常用修改（全部在 `Config.h`）

| 我要改 | 改哪个宏 | 说明 |
|---|---|---|
| 驱动板换了细分 | `R_PPR` / `X_PPR` / `S2830_PPR` | 改成实际「脉冲/转」 |
| 转台有减速比 | `R_RATIO` | 直驱填 1.0，1:10 填 10.0 |
| 丝杆导程不是 1 mm | `X_LEAD_MM` | T602 填 2.0 |
| 速度/加速度 | `R_MAX_SPEED` `X_MAX_SPEED` `S2830_MAX_SPEED` 等 | 单位 °/s、mm/s |
| 行程 | `X_TRAVEL_MIN/MAX`、`R_TRAVEL_MIN/MAX` | 影响 `MOVE` 的范围检查 |
| 引脚 | `PIN_*` | 改完要同步改接线 |
| 使能极性反 | `EN_ENABLE_LEVEL` | 电机能自由转时，LOW↔HIGH 互换 |
| 限位极性反 | `LIMIT_ACTIVE_LOW` | 1 = 低电平触发 |
| 2830 是单极 | `MOTOR2830_BIPOLAR 0` | 同时拔掉继电器板 |
| 相机快门脉宽 | `CAM_SHUTTER_MS` | SHUTTER 缺省脉宽（ms） |
| 光源默认亮度 | `LIGHT_DEFAULT_BG` / `LIGHT_DEFAULT_CO` | 0=上电关灯 |
| X 撞停归零 | `BUMP_HOME_X 1` | 缺省 0（已装 4 限位）；无传感器时改 1，见 docs/07 |
| 上电自动回零 | `AUTO_HOME_ON_BOOT 1` | 封装后无人值守 |
| A/B 两点坐标 | `POS_A_MM` / `POS_B_MM` | 单位 mm |
| 定期重校零 | `REHOME_EVERY_CYCLES` | 0 = 关闭 |

---

## 7. 代码怎么工作（写报告可以引）

1. **脉冲生成**：`loop()` 里每轮调用 4 个轴的 `update()`，内部是 `AccelStepper::run()`，按加速度曲线计算下一步时间并在需要时翻转 STEP 脚。这是「软件定时」方式，所以频率上限约 5 kHz（单轴）。
2. **加减速**：`AccelStepper` 内部梯形速度曲线，`setMaxSpeed()` + `setAcceleration()` 就够，不需要自己写斜坡。
3. **回零**：两段式——快速朝开关走（`R_HOME_FAST`）→ 碰到后反向退 `R_HOME_BACKOFF` → 慢速（`R_HOME_SLOW`）二次逼近 → 触发点置 0。二次逼近把开关动作点的离散误差压到最小。
4. **限位保护**：`update()` 里先判断运动方向是否正撞向限位，是则立刻 `halt()`（把目标位置设为当前位置，速度清零），再执行 `run()`。
5. **使能**：`ENABLE/LIMP` 控制 ENA 脚；A、B 两轴共用一根 EN（`PIN_SMALL_EN`），所以代码里对任一轴操作会同时作用到两轴。
6. **阻塞点**：`HOME`、`WAIT` 是阻塞的，执行期间其它轴不动。这是为了代码可读性做的取舍，演示够用；要四轴联动需改成状态机。

---

## 8. 常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| 上传报错 `avrdude: stk500_recv()` | 串口被占 / 板子没选 UNO | 关掉串口监视器再传 |
| 串口没回显 | 波特率不是 115200 / 行结束符不是 LF | 改设置 |
| 命令发出无动作 | 轴号写错（小写也行）/ 该轴没使能 | 先 `?` 看状态 |
| `MOVE` 回 `ERR:RANGE` | 超出软限位（X 0~50 mm） | 先 `HOME X`，或改 `X_TRAVEL_MAX` |
| 动一下就停 | 限位一直处于触发状态 | `IO` 看是不是 0，检查开关接线 |
| 四轴同动时卡顿 | 脉冲频率超出 UNO 能力 | 降 `SPD`（见 02 文档第 5 节） |
| 编译报 `AccelStepper.h: No such file` | 库没装 | 库管理器装 AccelStepper |

---

## 9. 版本与验证

| 项 | 值 |
|---|---|
| 版本 | v1.3（2026-12，TMC2209 x3 / PT4115 x2 两路独立 / 相机 3 路隔离输出） |
| 编译环境 | arduino-cli 1.5.2 / AVR core 1.8.8 / AccelStepper 1.64 |
| 目标板 | Arduino Uno（ATmega328P） |
| Flash / RAM | 20 680 B (64%) / 475 B (23%) |
| 双极分支 | ✅ 编译通过 |
| 单极分支（`-DMOTOR2830_BIPOLAR=0`） | ✅ 编译通过 |
| 撞停归零分支（`-DBUMP_HOME_X=1`） | ✅ 编译通过 |

