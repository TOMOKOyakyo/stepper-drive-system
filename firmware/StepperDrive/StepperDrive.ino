/* =====================================================================
 *  StepperDrive.ino  ——  四轴步进驱动环境 · 主程序
 *
 *  硬件（控制底板 EL-05 rev D）：
 *    Arduino UNO R3
 *    轴 R ：TMC2209（U2）+ 57 步进（电动转台/分度盘）
 *    轴 X ：TMC2209（U3）+ 28HS30（平移滑台 X1）
 *    轴 A ：TMC2209（U4）+ 28HS30（平移滑台 X2），轴 B 预留
 *    4 个碰撞限位 A0~A3，转台零点接近开关经 GX16-6 接 A4
 *    两路光源由 PT4115（U6/U7）驱动，DIM 经 R6 接 D5
 *
 *  串口 115200，命令见 HELP（ASCII，避免中文乱码）
 * ===================================================================== */
#include <AccelStepper.h>
#include "Config.h"
#include "Axis.h"

// ---------------------------------------------------------------- 轴对象
Axis axR('R', "deg", R_COUNTS_PER_DEG);   // 转台：单位 度
Axis axX('X', "mm",  X_COUNTS_PER_MM);    // 滑台：单位 毫米
Axis axA('A', "deg", S2830_CPD);          // 28HS30（X2 滑台）：单位 度

Axis *const axes[] = { &axR, &axX, &axA };
const uint8_t NAXIS = 3;

#if USE_RELAY_SHIELD
const uint8_t relayPins[4] = { PIN_RELAY1, PIN_RELAY2, PIN_RELAY3, PIN_RELAY4 };
#endif

uint8_t lightBG = LIGHT_DEFAULT_BG;
uint8_t lightCO = LIGHT_DEFAULT_CO;
const uint8_t camPins[3] = { PIN_CAM1, PIN_CAM2, PIN_CAM3 };

void camWrite(uint8_t ch, bool on) {
  if (ch < 1 || ch > 3) return;
  digitalWrite(camPins[ch - 1], on ? HIGH : LOW);
}

void camPulse(uint8_t ch, uint16_t ms) {
  camWrite(ch, true);
  delay(ms);
  camWrite(ch, false);
}

bool     absoluteMode = true;
String   rxLine;
uint32_t cycleCount = 0;
bool     bootHomed  = false;

// ---------------------------------------------------------------- 工具
Axis *findAxis(char c) {
  for (uint8_t i = 0; i < NAXIS; i++)
    if (axes[i]->id == c) return axes[i];
  return nullptr;
}

bool anyBusy() {
  for (uint8_t i = 0; i < NAXIS; i++)
    if (axes[i]->busy()) return true;
  return false;
}

void applyEnable(Axis *a, bool on) {
  (void)a;
  // EL-06 rev C：三个 TMC2209 的 ENN 并接共用 D8，任何使能操作都会同时作用到三轴
  axR.enable(on);
  axX.enable(on);
  axA.enable(on);
}

void printHelp() {
  Serial.println(F("--- COMMANDS (case insensitive) ---"));
  Serial.println(F("  ?                status"));
  Serial.println(F("  MOVE <axis> <v>  absolute position (deg/mm)"));
  Serial.println(F("  MOVR <axis> <v>  relative move"));
  Serial.println(F("  JOG  <axis> <v>  continuous, sign=direction, v=speed(0=default)"));
  Serial.println(F("  HOME <axis|ALL>  two-pass homing (R,X,A)"));
  Serial.println(F("  STOP             smooth stop all"));
  Serial.println(F("  !                immediate stop all"));
  Serial.println(F("  ENABLE/LIMP <axis|ALL>   enable / free motor"));
  Serial.println(F("  SPD <axis> <v>   max speed (deg/s or mm/s)"));
  Serial.println(F("  ACC <axis> <v>   acceleration"));
  Serial.println(F("  ZERO <axis>      set position 0"));
  Serial.println(F("  POS <A|B>        goto 2-position stage end"));
  Serial.println(F("  TOGGLE           A<->B toggle"));
  Serial.println(F("  BUMPHOME         X bump-homing (no sensor)"));
#if USE_RELAY_SHIELD
  Serial.println(F("  RLY <1-4> <ON|OFF>"));
#endif
  Serial.println(F("  LIGHT <0-255>    both lights PWM"));
  Serial.println(F("  LIGHT BG|CO <0-255>  backlight (L1) / coaxial (L2) PWM"));
  Serial.println(F("  CAM <1-3> ON|OFF   camera isolated output level"));
  Serial.println(F("  PULSE <1-3> [ms]   pulse camera output (default 100ms)"));
  Serial.println(F("  SHUTTER [ms]       pulse CAM1 (camera shutter)"));
  Serial.println(F("  IO               print inputs / outputs"));
  Serial.println(F("  PARAM            print machine parameters"));
  Serial.println(F("  WAIT             block until motion done"));
  Serial.println(F("  G90 / G91        absolute / relative mode"));
}

void reportStatus() {
  Serial.print(F("POS"));
  for (uint8_t i = 0; i < NAXIS; i++) {
    Serial.print(' ');
    Serial.print(axes[i]->id);
    Serial.print('=');
    Serial.print(axes[i]->position(), 3);
  }
  Serial.println();

  Serial.print(F("LIM X-=")); Serial.print(axX.limitMin());
  Serial.print(F(" X+="));    Serial.print(axX.limitMax());
  Serial.print(F(" R0="));    Serial.print(axR.atHome());
  Serial.print(F(" EN R/X/A=")); Serial.print(axR.enabled());
  Serial.print('/'); Serial.print(axX.enabled());
  Serial.print('/'); Serial.println(axA.enabled());
  Serial.print(F("MODE ")); Serial.print(absoluteMode ? F("ABS") : F("REL"));
  Serial.print(' '); Serial.println(anyBusy() ? F("BUSY") : F("IDLE"));
}

void printIO() {
  Serial.print(F("IN  A0(X1-)= ")); Serial.print(axX.limitMin());
  Serial.print(F("  A1(X1+)= "));   Serial.print(axX.limitMax());
  Serial.print(F("  A2(X2-)= "));   Serial.print(axA.limitMin());
  Serial.print(F("  A3(X2+)= "));   Serial.print(axA.limitMax());
  Serial.print(F("  A4(R0)= "));   Serial.println(axR.atHome());
#if USE_RELAY_SHIELD
  Serial.print(F("OUT RLY= "));
  for (uint8_t i = 0; i < 4; i++) Serial.print(digitalRead(relayPins[i]));
  Serial.println();
#endif
  Serial.print(F("OUT LIGHT BG=")); Serial.print(lightBG);
  Serial.print(F(" CO=")); Serial.println(lightCO);
  Serial.print(F("OUT CAM1/2/3= "));
  for (uint8_t i = 0; i < 3; i++) {
    Serial.print(digitalRead(camPins[i]));
    if (i < 2) Serial.print('/');
  }
  Serial.println();
}

void printParam() {
  Serial.println(F("--- PARAMETERS ---"));
  Serial.print(F("R: ")); Serial.print(R_PPR, 0); Serial.print(F(" pulse/rev, ratio "));
  Serial.print(R_RATIO, 2); Serial.print(F(", ")); Serial.print(R_COUNTS_PER_DEG, 3);
  Serial.println(F(" pul/deg"));
  Serial.print(F("X: ")); Serial.print(X_PPR, 0); Serial.print(F(" pulse/rev, lead "));
  Serial.print(X_LEAD_MM, 2); Serial.print(F(" mm, ")); Serial.print(X_COUNTS_PER_MM, 2);
  Serial.println(F(" pul/mm"));
#if MOTOR2830_BIPOLAR
  Serial.print(F("A/B: bipolar (STEP/DIR), ")); Serial.print(S2830_PPR, 0); Serial.println(F(" pulse/rev"));
#else
  Serial.println(F("A/B: unipolar 28BYJ-48 + ULN2003 (HALF4WIRE)"));
#endif
  Serial.print(F("limits: X ")); Serial.print(X_TRAVEL_MIN); Serial.print(F(".."));
  Serial.print(X_TRAVEL_MAX); Serial.print(F(" mm, R ")); Serial.print(R_TRAVEL_MIN);
  Serial.print(F("..")); Serial.print(R_TRAVEL_MAX); Serial.println(F(" deg"));
}

bool doHome(Axis *a) {
  if (a == &axR) {
    Serial.println(F("HOMING R ..."));
    bool ok = a->home(-1, R_HOME_FAST, R_HOME_BACKOFF, R_HOME_SLOW);
    Serial.println(ok ? F("DONE R") : F("ERR:HOME-TIMEOUT"));
    return ok;
  }
  if (a == &axX) {
#if BUMP_HOME_X
    return bumpHomeX();            // 无传感器：撞停归零
#else
    Serial.println(F("HOMING X ..."));
    bool ok = a->home(-1, X_HOME_FAST, X_HOME_BACKOFF, X_HOME_SLOW);
    Serial.println(ok ? F("DONE X") : F("ERR:HOME-TIMEOUT"));
    return ok;
#endif
  }
  if (a == &axA) {
    Serial.println(F("HOMING A ..."));
    bool ok = a->home(-1, X_HOME_FAST, X_HOME_BACKOFF, X_HOME_SLOW);
    Serial.println(ok ? F("DONE A") : F("ERR:HOME-TIMEOUT"));
    return ok;
  }
  Serial.println(F("ERR:NO-HOME-SWITCH"));
  return false;
}

// ---------------------------------------------------------------- 撞停归零
// 低速朝负向走，多走 BUMP_EXTRA_MM，靠电机在挡块上失步把位置「对齐」到机械端点。
// 适合高度受限、装不下传感器的场合；重复性约 ±0.05 mm（取决于挡块刚度和速度）。
bool bumpHomeX() {
  if (!axX.ready()) return false;
  float sps = axX.maxSpeed();
  float acc = axX.accel();

  Serial.println(F("BUMP-HOMING X (hard stop) ..."));
  axX.setMaxSpeed(BUMP_SPEED_MM);
  axX.setAccel(BUMP_SPEED_MM * 5.0f);
  axX.enable(true);
  axX.moveTo(X_TRAVEL_MIN - BUMP_EXTRA_MM);

  uint32_t t0 = millis();
  while (axX.busy()) {
    axX.update();
    if (millis() - t0 > BUMP_TIMEOUT_MS) { Serial.println(F("ERR:BUMP-TIMEOUT")); break; }
  }
  axX.halt();
  axX.setPosition(0.0f);            // 挡块位置定义为 0

  // 退开一点，避免长期顶在挡块上（预紧会让挡块垫片慢慢被压塌）
  if (POS_A_MM > 0.05f) {
    axX.moveTo(POS_A_MM);
    t0 = millis();
    while (axX.busy()) {
      axX.update();
      if (millis() - t0 > BUMP_TIMEOUT_MS) break;
    }
    axX.halt();
  }

  axX.setMaxSpeed(sps);
  axX.setAccel(acc);
  Serial.print(F("DONE BUMP  pos="));
  Serial.println(POS_A_MM, 2);
  return true;
}

// ---------------------------------------------------------------- 命令解析
void handleLine(String s) {
  s.trim();
  if (s.length() == 0) return;
  s.toUpperCase();

  String cmd, rest;
  int sp = s.indexOf(' ');
  if (sp < 0) { cmd = s; rest = ""; }
  else        { cmd = s.substring(0, sp); rest = s.substring(sp + 1); rest.trim(); }

  if (cmd == "?" || cmd == "STATUS") { reportStatus(); return; }
  if (cmd == "HELP")   { printHelp();    return; }
  if (cmd == "PARAM")  { printParam();   return; }
  if (cmd == "IO")     { printIO();      return; }
  if (cmd == "G90")    { absoluteMode = true;  Serial.println(F("OK ABS")); return; }
  if (cmd == "G91")    { absoluteMode = false; Serial.println(F("OK REL")); return; }

  if (cmd == "STOP") {
    for (uint8_t i = 0; i < NAXIS; i++) axes[i]->stopSmooth();
    Serial.println(F("OK STOP"));
    return;
  }
  if (cmd == "!" || cmd == "ESTOP") {
    for (uint8_t i = 0; i < NAXIS; i++) axes[i]->halt();
    Serial.println(F("OK ESTOP"));
    return;
  }
  if (cmd == "WAIT") {
    uint32_t t0 = millis();
    while (anyBusy()) {
      for (uint8_t i = 0; i < NAXIS; i++) axes[i]->update();
      if (millis() - t0 > 60000UL) { Serial.println(F("ERR:WAIT-TIMEOUT")); return; }
    }
    Serial.println(F("DONE"));
    return;
  }

#if USE_RELAY_SHIELD
  if (cmd == "RLY") {
    // 注意：RLY 的第一个参数是继电器号，不是轴号，必须放在轴号解析之前
    int n = rest.charAt(0) - '0';
    if (n < 1 || n > 4) { Serial.println(F("ERR:RLY 1-4")); return; }
    bool on = rest.indexOf("ON") >= 0;
    digitalWrite(relayPins[n - 1], on ? HIGH : LOW);
    Serial.println(on ? F("OK RLY ON") : F("OK RLY OFF"));
    return;
  }
#endif

  // ---- 光源：背光 BG（L1）/ 同轴光 CO（L2），两路独立 ----
  if (cmd == "LIGHT") {
    String a = rest; a.trim();
    if (a.length() == 0) {
      Serial.print(F("LIGHT BG=")); Serial.print(lightBG);
      Serial.print(F(" CO=")); Serial.println(lightCO);
      return;
    }
    String ch = "";
    String vs = a;
    int sp = a.indexOf(' ');
    if (sp > 0) { ch = a.substring(0, sp); ch.toUpperCase(); vs = a.substring(sp + 1); }
    vs.trim();
    if (vs.length() == 0) { Serial.println(F("ERR:LIGHT")); return; }
    int v = vs.toInt();
    if (v < 0) v = 0;
    if (v > 255) v = 255;
    if (ch == "BG") {
      lightBG = (uint8_t)v; analogWrite(PIN_LIGHT_BG, lightBG);
      Serial.print(F("OK LIGHT BG ")); Serial.println(lightBG); return;
    }
    if (ch == "CO") {
      lightCO = (uint8_t)v; analogWrite(PIN_LIGHT_CO, lightCO);
      Serial.print(F("OK LIGHT CO ")); Serial.println(lightCO); return;
    }
    if (ch.length() == 0) {
      lightBG = lightCO = (uint8_t)v;
      analogWrite(PIN_LIGHT_BG, lightBG);
      analogWrite(PIN_LIGHT_CO, lightCO);
      Serial.print(F("OK LIGHT ")); Serial.println(v); return;
    }
    Serial.println(F("ERR:LIGHT (BG|CO)"));
    return;
  }

  // ---- 相机快门隔离输出（CH1/2/3）----
  if (cmd == "CAM") {
    String a = rest; a.trim();
    if (a.length() == 0) {
      Serial.print(F("CAM1/2/3="));
      for (uint8_t i = 0; i < 3; i++) {
        Serial.print(digitalRead(camPins[i]));
        if (i < 2) Serial.print('/');
      }
      Serial.println();
      return;
    }
    int ch = a.substring(0, 1).toInt();
    if (ch < 1 || ch > 3) { Serial.println(F("ERR:CAM 1-3 ON|OFF")); return; }
    bool on = (a.indexOf("ON") >= 0) || (a.indexOf("1") >= 0);
    camWrite((uint8_t)ch, on);
    Serial.print(F("OK CAM")); Serial.print(ch); Serial.println(on ? F(" ON") : F(" OFF"));
    return;
  }
  if (cmd == "PULSE") {
    int sp2 = rest.indexOf(' ');
    int ch = (sp2 > 0 ? rest.substring(0, sp2) : rest).toInt();
    int ms = (sp2 > 0) ? rest.substring(sp2 + 1).toInt() : (int)CAM_SHUTTER_MS;
    if (ch < 1 || ch > 3) { Serial.println(F("ERR:PULSE 1-3 [ms]")); return; }
    if (ms <= 0) ms = (int)CAM_SHUTTER_MS;
    camPulse((uint8_t)ch, (uint16_t)ms);
    Serial.print(F("OK PULSE ")); Serial.print(ch); Serial.print(' '); Serial.println(ms);
    return;
  }
  if (cmd == "SHUTTER") {
    int ms = (rest.length() ? rest.toInt() : 0);
    if (ms <= 0) ms = (int)CAM_SHUTTER_MS;
    camPulse(1, (uint16_t)ms);
    Serial.print(F("OK SHUTTER ")); Serial.println(ms);
    return;
  }

  // ---- 两点定位：偏振片移入 / 移出 ----
  if (cmd == "POS" || cmd == "TOGGLE" || cmd == "BUMPHOME") {
    if (cmd == "BUMPHOME") {
      bumpHomeX();
      return;
    }
    float target;
    if (cmd == "TOGGLE") {
      // 离哪端近就往另一端走
      float p = axX.position();
      target = (fabsf(p - POS_A_MM) <= fabsf(p - POS_B_MM)) ? POS_B_MM : POS_A_MM;
      cycleCount++;
    } else {
      if (rest == "A")      target = POS_A_MM;
      else if (rest == "B") target = POS_B_MM;
      else { Serial.println(F("ERR:POS A|B")); return; }
    }
    axX.enable(true);
    axX.moveTo(target);
    Serial.print(F("OK POS "));
    Serial.print(target, 2);
    Serial.print(F("mm  cycle="));
    Serial.println(cycleCount);
    return;
  }

  // ---- 以下命令第一个参数都是轴号 ----
  Axis *a = findAxis(rest.charAt(0));
  if (!a) { Serial.println(F("ERR:AXIS (use R X A B)")); return; }

  if (cmd == "MOVE" || cmd == "MOVR") {
    float v = rest.substring(1).toFloat();
    bool relative = (cmd == "MOVR") || !absoluteMode;
    if (!relative) {
      if (a == &axX && (v < X_TRAVEL_MIN || v > X_TRAVEL_MAX)) {
        Serial.print(F("ERR:RANGE X ")); Serial.print(X_TRAVEL_MIN);
        Serial.print(F("..")); Serial.println(X_TRAVEL_MAX);
        return;
      }
      if (a == &axR && (v < R_TRAVEL_MIN || v > R_TRAVEL_MAX)) {
        Serial.println(F("ERR:RANGE R"));
        return;
      }
    }
    if (relative) a->moveRel(v); else a->moveTo(v);
    Serial.print(F("OK ")); Serial.print(a->id); Serial.print(' ');
    Serial.println(v, 3);
    return;
  }

  if (cmd == "JOG") {
    float v = rest.substring(1).toFloat();
    int dir = (v < 0) ? -1 : 1;
    if (fabs(v) > 0.001f) a->setMaxSpeed(fabs(v));
    float far = (a == &axX) ? (X_TRAVEL_MAX - X_TRAVEL_MIN + 5.0f) : 720.0f;
    a->moveTo(a->position() + dir * far);
    Serial.print(F("OK JOG ")); Serial.print(a->id);
    Serial.print(dir > 0 ? F(" +") : F(" -")); Serial.println();
    return;
  }

  if (cmd == "HOME") {
    if (rest == "ALL") {
      doHome(&axX);          // 先回滑台，避免干涉
      doHome(&axR);
      Serial.println(F("OK HOME ALL"));
    } else {
      doHome(a);
    }
    return;
  }

  if (cmd == "ENABLE" || cmd == "LIMP" || cmd == "DISABLE") {
    bool on = (cmd == "ENABLE");
    if (rest == "ALL") {
      for (uint8_t i = 0; i < NAXIS; i++) applyEnable(axes[i], on);
    } else {
      applyEnable(a, on);
    }
    Serial.println(on ? F("OK ENABLED") : F("OK LIMP"));
    return;
  }

  if (cmd == "SPD" || cmd == "SPEED" || cmd == "ACC") {
    float v = rest.substring(1).toFloat();
    if (v <= 0.0f) { Serial.println(F("ERR:VALUE")); return; }
    if (cmd == "ACC") a->setAccel(v); else a->setMaxSpeed(v);
    Serial.print(F("OK ")); Serial.print(cmd); Serial.print(' ');
    Serial.print(a->id); Serial.print(' '); Serial.println(v, 3);
    return;
  }

  if (cmd == "ZERO") {
    a->setPosition(0);
    Serial.print(F("OK ZERO ")); Serial.println(a->id);
    return;
  }

  Serial.println(F("ERR:UNKNOWN (HELP)"));
}

// ---------------------------------------------------------------- 主流程
void setup() {
#if USE_RELAY_SHIELD
  for (uint8_t i = 0; i < 4; i++) {
    digitalWrite(relayPins[i], LOW);
    pinMode(relayPins[i], OUTPUT);
  }
#endif
  pinMode(PIN_LIGHT_BG, OUTPUT);
  pinMode(PIN_LIGHT_CO, OUTPUT);
  analogWrite(PIN_LIGHT_BG, lightBG);
  analogWrite(PIN_LIGHT_CO, lightCO);
  for (uint8_t i = 0; i < 3; i++) {
    pinMode(camPins[i], OUTPUT);
    digitalWrite(camPins[i], LOW);
  }

  axR.attachStepDir(PIN_R_STEP, PIN_R_DIR, PIN_R_EN);
  axR.attachHome(PIN_R_HOME);
  axR.begin(R_MAX_SPEED, R_ACCEL);

  axX.attachStepDir(PIN_X_STEP, PIN_X_DIR, PIN_X_EN);
  axX.attachLimits(PIN_X_LIM_MIN, PIN_X_LIM_MAX);
  axA.attachLimits(PIN_A_LIM_MIN, PIN_A_LIM_MAX);
  axX.attachHome(PIN_X_LIM_MIN);          // 滑台用负向限位当原点开关
  axX.begin(X_MAX_SPEED, X_ACCEL);

#if MOTOR2830_BIPOLAR
  axA.attachStepDir(PIN_A_STEP, PIN_A_DIR, PIN_SMALL_EN);
#else
  axA.attach4Wire(PIN_A_IN1, PIN_A_IN2, PIN_A_IN3, PIN_A_IN4);
#endif
  axA.begin(S2830_MAX_SPEED, S2830_ACCEL);

  Serial.begin(SERIAL_BAUD);
  Serial.println();
  Serial.println(F("READY  StepperDrive v1.3  (3 axes: R X A + 3x CAM)"));
  Serial.println(F("baud 115200 | send HELP"));
#if AUTO_HOME_ON_BOOT
  Serial.println(F("AUTO-HOME on boot (X) ..."));
  bootHomed = doHome(&axX);
  Serial.println(bootHomed ? F("BOOT HOME OK") : F("BOOT HOME FAIL"));
#endif
}

void loop() {
  // 1) 让每个轴按节拍出脉冲（必须高频调用）
  for (uint8_t i = 0; i < NAXIS; i++) axes[i]->update();

  // 2) 收串口命令（换行结尾）
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      handleLine(rxLine);
      rxLine = "";
    } else if (rxLine.length() < 48) {
      rxLine += c;
    }
  }
}


