/* =====================================================================
 *  SlideBench.ino —— 单台滑台单体调试程序（GX28 + 28HS30 + DRV8825）
 *
 *  只接三根信号线：D9=STEP  D10=DIR  D11=EN
 *  UNO 用 USB 供电 → 5 V 从 UNO 的 5V 引脚取，给 DRV8825 的 MS2/RST/SLP
 *  归零方式：撞停（低速顶挡块 → 失步对齐 → 清零 → 退开 0.5 mm）
 *
 *  串口 115200，命令：
 *    ?          状态
 *    H          撞停回零
 *    A / B      去 A 点 / B 点
 *    T          A↔B 来回一次（测重复性）
 *    J <mm>     点动（正负号定方向，如 J 5 / J -5）
 *    S          平滑停      !  立即停
 *    V <mm/s>   改速度      AC <mm/s2>  改加速度
 *    P          打印参数
 * ===================================================================== */
#include <AccelStepper.h>

// ---------------- 硬件 ----------------
#define PIN_STEP   9
#define PIN_DIR   10
#define PIN_EN    11

// ---------------- 机械 ----------------
#define PPR          800.0f          // DRV8825 1/4 细分（MS1=L, MS2=H, MS3=L）
#define LEAD_MM        1.0f          // 丝杆导程，T602 就改 2.0
#define COUNTS_PER_MM (PPR / LEAD_MM)
#define TRAVEL_MM     50.0f          // 有效行程

#define POS_A_MM       0.5f          // A 点（挡块 0 退开 0.5 mm）
#define POS_B_MM      45.0f          // B 点

// ---------------- 运动 ----------------
#define MAX_SPEED_MM   5.0f
#define ACCEL_MM       20.0f

// ---------------- 撞停 ----------------
#define BUMP_SPEED_MM  1.5f
#define BUMP_EXTRA_MM  3.0f
#define BUMP_TIMEOUT   20000UL

AccelStepper st(AccelStepper::DRIVER, PIN_STEP, PIN_DIR);
String rx;
bool homed = false;

// ---------------- 工具 ----------------
long steps(float mm) { return lround(mm * COUNTS_PER_MM); }
float posMM() { return st.currentPosition() / COUNTS_PER_MM; }

void haltNow() {
  long p = st.currentPosition();
  st.setCurrentPosition(p);
  st.setSpeed(0);
}

bool waitIdle(uint32_t timeoutMs) {
  uint32_t t0 = millis();
  while (st.distanceToGo() != 0) {
    st.run();
    if (millis() - t0 > timeoutMs) return false;
  }
  return true;
}

// ---------------- 撞停回零 ----------------
bool bumpHome() {
#ifndef PIN_EN
#endif
  digitalWrite(PIN_EN, LOW);              // 使能
  float sps = st.maxSpeed(), acc = st.acceleration();
  st.setMaxSpeed(BUMP_SPEED_MM * COUNTS_PER_MM);
  st.setAcceleration(BUMP_SPEED_MM * COUNTS_PER_MM * 5.0f);

  Serial.println(F("BUMP-HOMING ..."));
  st.moveTo(steps(-BUMP_EXTRA_MM));       // 顶到挡块再走 3 mm
  if (!waitIdle(BUMP_TIMEOUT)) Serial.println(F("WARN: timeout"));
  haltNow();
  st.setCurrentPosition(0);               // 挡块 = 0

  st.moveTo(steps(POS_A_MM));             // 退开，别长期顶住
  waitIdle(BUMP_TIMEOUT);
  haltNow();

  st.setMaxSpeed(sps);
  st.setAcceleration(acc);
  homed = true;
  Serial.print(F("DONE  pos="));
  Serial.println(posMM(), 2);
  return true;
}

void goTo(float mm, const __FlashStringHelper *tag) {
  if (mm < 0 || mm > TRAVEL_MM) { Serial.println(F("ERR:RANGE")); return; }
  digitalWrite(PIN_EN, LOW);
  st.moveTo(steps(mm));
  Serial.print(F("OK ")); Serial.print(tag); Serial.print(' ');
  Serial.print(mm, 2); Serial.println(F(" mm"));
}

void status() {
  Serial.print(F("POS ")); Serial.print(posMM(), 2);
  Serial.print(F(" mm   TGT ")); Serial.print(st.targetPosition() / COUNTS_PER_MM, 2);
  Serial.print(F("   SPD ")); Serial.print(st.maxSpeed() / COUNTS_PER_MM, 1);
  Serial.print(F(" mm/s   "));
  Serial.print(st.distanceToGo() == 0 ? F("IDLE") : F("BUSY"));
  Serial.println(homed ? F("   HOMED") : F("   NOT-HOMED"));
}

// ---------------- 命令 ----------------
void handle(String s) {
  s.trim();
  if (!s.length()) return;
  s.toUpperCase();
  int sp = s.indexOf(' ');
  String cmd = (sp < 0) ? s : s.substring(0, sp);
  float arg = (sp < 0) ? 0 : s.substring(sp + 1).toFloat();

  if (cmd == "?") { status(); return; }
  if (cmd == "P") {
    Serial.print(F("PPR ")); Serial.print(PPR, 0);
    Serial.print(F("  lead ")); Serial.print(LEAD_MM, 2);
    Serial.print(F(" mm  -> ")); Serial.print(COUNTS_PER_MM, 0);
    Serial.print(F(" pul/mm   A=")); Serial.print(POS_A_MM, 2);
    Serial.print(F("  B=")); Serial.print(POS_B_MM, 2);
    Serial.print(F("  travel ")); Serial.print(TRAVEL_MM, 0);
    Serial.println(F(" mm"));
    return;
  }
  if (cmd == "H") { bumpHome(); status(); return; }
  if (cmd == "A") { goTo(POS_A_MM, F("A")); return; }
  if (cmd == "B") { goTo(POS_B_MM, F("B")); return; }
  if (cmd == "T") {
    Serial.println(F("CYCLE A->B->A"));
    goTo(POS_B_MM, F("B")); waitIdle(BUMP_TIMEOUT);
    goTo(POS_A_MM, F("A")); waitIdle(BUMP_TIMEOUT);
    status();
    return;
  }
  if (cmd == "J") {
    float t = posMM() + arg;
    if (t < -1 || t > TRAVEL_MM + 1) { Serial.println(F("ERR:RANGE")); return; }
    digitalWrite(PIN_EN, LOW);
    st.move(steps(arg));
    Serial.print(F("OK JOG ")); Serial.print(arg, 2); Serial.println(F(" mm"));
    return;
  }
  if (cmd == "S") { st.stop(); Serial.println(F("OK STOP")); return; }
  if (cmd == "!") { haltNow(); Serial.println(F("OK ESTOP")); return; }
  if (cmd == "V") {
    if (arg <= 0 || arg > 20) { Serial.println(F("ERR:VALUE 0.1~20")); return; }
    st.setMaxSpeed(arg * COUNTS_PER_MM);
    Serial.print(F("OK V ")); Serial.println(arg, 2);
    return;
  }
  if (cmd == "AC") {
    if (arg <= 0) { Serial.println(F("ERR:VALUE")); return; }
    st.setAcceleration(arg * COUNTS_PER_MM);
    Serial.print(F("OK ACC ")); Serial.println(arg, 2);
    return;
  }
  Serial.println(F("ERR:UNKNOWN   (H A B T J S ! V AC P ?)"));
}

void setup() {
  pinMode(PIN_EN, OUTPUT);
  digitalWrite(PIN_EN, LOW);              // 低电平使能
  st.setMaxSpeed(MAX_SPEED_MM * COUNTS_PER_MM);
  st.setAcceleration(ACCEL_MM * COUNTS_PER_MM);
  st.setCurrentPosition(0);

  Serial.begin(115200);
  Serial.println();
  Serial.println(F("SlideBench v1.0  (28HS30 + DRV8825)"));
  Serial.println(F("commands: H=bump home  A/B=goto  T=cycle  J<mm>=jog  ?=status"));
  Serial.println(F("NOT HOMED yet, send H first."));
}

void loop() {
  st.run();
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\r') continue;
    if (c == '\n') { handle(rx); rx = ""; }
    else if (rx.length() < 40) rx += c;
  }
}
