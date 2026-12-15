/* =====================================================================
 *  Config.h  ——  四轴步进驱动环境 · 配置表
 *  工程：机械概念设计（转台分度 + 直线滑台 + 2×2830 步进）
 *
 *  改机器：只需要改本文件里的「引脚」和「机械参数」。
 *  改完记得：Arduino IDE → 验证（编译）→ 上传。
 * ===================================================================== */
#pragma once
#include <Arduino.h>

// =====================================================================
//  1. 2830 电机的驱动形式（二选一）
//      1 = 四线双极（TMC2209 模块，STEP+DIR+EN 三线）
//      0 = 五线单极 28BYJ-48（ULN2003 达林顿板，每个电机 4 根控制线）
//    选 0 时 IO 不够用，必须拔掉 DFR0144 继电器板，占用 D4~D7。
// =====================================================================
#ifndef MOTOR2830_BIPOLAR
#define MOTOR2830_BIPOLAR 1
#endif

// =====================================================================
//  2. 引脚分配
//     避让：D0/D1 = USB 串口（绝不能占）
//           D4~D7 = DFR0144 继电器板（继电器 1~4）
// =====================================================================
// ---- 轴 R：57 步进 + TMC2209（U2，电动转台 / 分度盘）----
#define PIN_R_STEP    2
#define PIN_R_DIR     3
#define PIN_R_EN      8

// ---- 轴 X：28HS30 + TMC2209（U3，X1 平移滑台）----
#define PIN_X_STEP    9
#define PIN_X_DIR    10
#define PIN_X_EN      8        // 三轴 ENN 并接，共用 D8（EL-06 rev C）

// ---- 轴 A / B：28HS30 步进（TMC2209 U4 = X2 滑台；B 轴预留，D6/D7）----
#if MOTOR2830_BIPOLAR
  #define PIN_A_STEP   12
  #define PIN_A_DIR    13
  #define PIN_SMALL_EN  8         // 与 PIN_R_EN / PIN_X_EN 同一脚（三轴 ENN 并接）
#else
  // 单极 28BYJ-48：ULN2003 的 IN1~IN4
  #define PIN_A_IN1    12
  #define PIN_A_IN2    13
  #define PIN_A_IN3    A0
  #define PIN_A_IN4    A1
  #define PIN_B_IN1     4         // ← 需要拔掉继电器板
  #define PIN_B_IN2     5
  #define PIN_B_IN3     6
  #define PIN_B_IN4     7
#endif

// ---- 输入：限位 / 原点 ----
//   X1 滑台（J10 的 SQ1/SQ2）、X2 滑台（SQ3/SQ4）、转台零点（B1 经 J11，A4）
#define PIN_X_LIM_MIN A0        // SQ1  X1 近端（常开接 GND，内部上拉）
#define PIN_X_LIM_MAX A1        // SQ2  X1 远端
#define PIN_A_LIM_MIN A2        // SQ3  X2 近端
#define PIN_A_LIM_MAX A3        // SQ4  X2 远端
#define PIN_R_HOME    A4        // 转台零点（B1 经 R1 上拉）

// ---- 继电器 1~4（DFR0144）----
//   本项目不装继电器板：D5/D6 用作光源 PWM，D4 给 B 轴 STEP，D7 空
//   要用继电器板时把下面改成 1（注意与 PIN_LIGHT_BG/CO 冲突，需换脚）
#ifndef USE_RELAY_SHIELD
#define USE_RELAY_SHIELD 0
#endif
#if USE_RELAY_SHIELD
  #define PIN_RELAY1 4
  #define PIN_RELAY2 5
  #define PIN_RELAY3 6
  #define PIN_RELAY4 7
#endif

// ---- 光源调光：两路独立（PT4115 DIM；DIM 加 10k 下拉保证上电关断）----
//   L1 背光  ：D5（PWM）→ R6 1k → U6 DIM（R8 10k 下拉）
//   L2 同轴光：D6（PWM）→ R7 1k → U7 DIM（R9 10k 下拉）
//   亮度 0~255；D5/D6 为 Timer0 PWM（980 Hz），不影响 millis() 与 AccelStepper
//   D6 原为 B 轴 STEP；B 轴无机械，已把 PIN_B_STEP 改到 D4
#define PIN_LIGHT_BG    5
#define PIN_LIGHT_CO    6
#define LIGHT_OFF       0
#define LIGHT_FULL      255
#define LIGHT_DEFAULT_BG 0      // 上电默认：背光关
#define LIGHT_DEFAULT_CO 0      // 上电默认：同轴光关

// ---- 相机快门隔离输出（3 路，J12，EL-07）----
//   每路 = PC817 光耦无源开关：CH<->COM
//   CH1 = D7，CH2 = D4，CH3 = A5（D4/D7 原 B 轴，B 轴已取消；A5 原 EN2，三轴 EN 并接 D8）
#define PIN_CAM1      7
#define PIN_CAM2      4
#define PIN_CAM3      A5
#define CAM_SHUTTER_MS 100UL    // SHUTTER 缺省脉宽（ms）

// 开关有效电平（常开触点接 GND + INPUT_PULLUP → 触发时为 LOW）
#define LIMIT_ACTIVE_LOW  1

// 驱动器使能电平：低电平 = 使能（TMC2209 模块默认）
// 上电后如果电机可以自由转动，说明你的驱动器极性相反，把下面改成 HIGH
#define EN_ENABLE_LEVEL   LOW
#define EN_DISABLE_LEVEL  HIGH

// =====================================================================
//  3. 机械参数（脉冲当量）
//     pulses_per_rev = 驱动器细分
//     R 轴：counts/deg = pulses_per_rev × 减速比 ÷ 360
//     X 轴：counts/mm  = pulses_per_rev ÷ 丝杆导程
// =====================================================================
// ---- R 轴：57 电机直驱转台 ----
#define R_PPR           800.0f   // TMC2209 1/4 细分（MS1=0 MS2=1）→ 800 脉冲/转
#define R_RATIO           1.0f   // 转台减速比，直驱填 1.0；若 1:10 就填 10.0
#define R_COUNTS_PER_DEG (R_PPR * R_RATIO / 360.0f)

// ---- X 轴：42 电机 + T6 丝杆 ----
#define X_PPR           800.0f   // TMC2209 1/4 细分（MS1=0 MS2=1）→ 800 脉冲/转
#define X_LEAD_MM         1.0f   // 丝杆导程：T601=1 / T602=2 / T604=4 / T606=6
#define X_COUNTS_PER_MM  (X_PPR / X_LEAD_MM)

// ---- A / B 轴：2830 电机 ----
#if MOTOR2830_BIPOLAR
  #define S2830_PPR      800.0f  // 28HS30：TMC2209 1/4 细分 → 800 脉冲/转
  #define S2830_CPD     (S2830_PPR / 360.0f)
#else
  #define S2830_PPR     4096.0f  // 28BYJ-48 内部 1:64 减速，HALF4WIRE 半步 → 4096 半步/圈
  #define S2830_CPD     (S2830_PPR / 360.0f)
#endif

// ---- 行程 / 软限位（单位：度 / mm）----
#define R_TRAVEL_MIN   (-360.0f)
#define R_TRAVEL_MAX   ( 360.0f)
#define X_TRAVEL_MIN   (   0.0f)
#define X_TRAVEL_MAX   (  50.0f)

// =====================================================================
//  4. 速度与加速度默认值（单位：度/秒、mm/秒）
//     UNO + AccelStepper 实测 4 轴同时运动时，单轴 ≲ 4 kHz 脉冲才稳
// =====================================================================
#define R_MAX_SPEED    180.0f    // °/s   （800 细分 → 400 步/s）
#define R_ACCEL        720.0f    // °/s²
#define X_MAX_SPEED      3.0f    // mm/s  （1600 步/mm → 4800 步/s，留出余量）
#define X_ACCEL         40.0f    // mm/s²
#define S2830_MAX_SPEED 90.0f    // °/s
#define S2830_ACCEL    300.0f    // °/s²

// 回零参数
#define R_HOME_FAST     60.0f    // °/s   快速找开关
#define R_HOME_SLOW      5.0f    // °/s   二次慢速逼近
#define R_HOME_BACKOFF   3.0f    // °     离开开关的距离
#define X_HOME_FAST      3.0f    // mm/s
#define X_HOME_SLOW      0.3f    // mm/s
#define X_HOME_BACKOFF   1.0f    // mm
#define HOME_TIMEOUT_MS 30000UL  // 回零超时保护

#define SERIAL_BAUD     115200UL

// =====================================================================
//  5. 两点定位（偏振片移入 / 移出）—— 已确定用「撞停归零」，不装霍尔
//     A 端 = 机械挡块（原点），B 端 = 由步数决定
//     命令：POS A / POS B / TOGGLE / BUMPHOME
// =====================================================================
#define POS_A_MM            0.5f    // A 点 = 挡块位置 0 再退开 0.5 mm（别长期顶在挡块上）
#define POS_B_MM           45.0f    // B 点坐标（按实际行程改）

// 归零方式
//   1 = 无传感器「撞停归零」：低速顶到刚性挡块，靠失步对齐（本项目采用）
//   0 = 用原点开关/霍尔（接到 PIN_X_LIM_MIN，也就是 A2）
#ifndef BUMP_HOME_X
#define BUMP_HOME_X         0     // 已装 4 个限位开关 → 用限位归零，不用撞停
#endif

#define BUMP_EXTRA_MM       3.0f    // 撞停时多顶进去的行程（保证失步到位）
#define BUMP_SPEED_MM       1.5f    // 撞停速度，越慢越不伤挡块
#define BUMP_TIMEOUT_MS    15000UL  // 撞停超时保护（单程 45 mm 约 30 s，按需改）

// 上电自动回零（1 = 开机自己先找 A 点，适合封装后无人值守）
#ifndef AUTO_HOME_ON_BOOT
#define AUTO_HOME_ON_BOOT   0
#endif

// 每 N 次往复回一次零（0 = 不做）。开环会丢步，定期校零最保险
#ifndef REHOME_EVERY_CYCLES
#define REHOME_EVERY_CYCLES 0
#endif



