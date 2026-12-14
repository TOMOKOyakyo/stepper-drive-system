#include "Axis.h"
#include "Config.h"

Axis::Axis(char id_, const char *unitName, float cpu)
  : id(id_), unit(unitName), countsPerUnit(cpu) {}

Axis::~Axis() {
  if (_st) { delete _st; _st = nullptr; }
}

// ---------------------------------------------------------------- 绑定
void Axis::attachStepDir(uint8_t stepPin, uint8_t dirPin, int8_t enPin) {
  if (_st) delete _st;
  _st = new AccelStepper(AccelStepper::DRIVER, stepPin, dirPin);
  _enPin = enPin;
}

void Axis::attach4Wire(uint8_t p1, uint8_t p2, uint8_t p3, uint8_t p4) {
  if (_st) delete _st;
  // 28BYJ-48 + ULN2003：八拍半步驱动
  _st = new AccelStepper(AccelStepper::HALF4WIRE, p1, p2, p3, p4);
  _enPin = -1;                 // ULN2003 没有 EN，断电即释放
}

void Axis::attachLimits(int8_t minPin, int8_t maxPin) {
  _minPin = minPin;
  _maxPin = maxPin;
}

void Axis::attachHome(uint8_t pin) { _homePin = (int8_t)pin; }

void Axis::begin(float maxSpeedUnits, float accelUnits) {
  if (_enPin >= 0) {
    digitalWrite(_enPin, EN_ENABLE_LEVEL);   // 先定电平再切成输出，避免上电抖动
    pinMode(_enPin, OUTPUT);
    _enabled = true;
  }
  if (_minPin >= 0) pinMode(_minPin, INPUT_PULLUP);
  if (_maxPin >= 0) pinMode(_maxPin, INPUT_PULLUP);
  if (_homePin >= 0) pinMode(_homePin, INPUT_PULLUP);

  if (!_st) return;
  setMaxSpeed(maxSpeedUnits);
  setAccel(accelUnits);
  _st->setCurrentPosition(0);
  _st->setSpeed(0);
}

// ---------------------------------------------------------------- 参数
float Axis::maxSpeed() const {
  return _st ? fabsf(_st->maxSpeed() / countsPerUnit) : 0.0f;
}

float Axis::accel() const {
  return _st ? fabsf(_st->acceleration() / countsPerUnit) : 0.0f;
}

void Axis::setMaxSpeed(float unitsPerSec) {
  if (!_st) return;
  float v = fabsf(unitsPerSec) * countsPerUnit;
  if (v < 1.0f) v = 1.0f;                 // AccelStepper 不接受 0
  _st->setMaxSpeed(v);
}

void Axis::setAccel(float unitsPerSec2) {
  if (!_st) return;
  float a = fabsf(unitsPerSec2) * countsPerUnit;
  if (a < 1.0f) a = 1.0f;
  _st->setAcceleration(a);
}

// ---------------------------------------------------------------- 运动
void Axis::moveTo(float u) {
  if (!_st) return;
  _st->moveTo(lround(u * countsPerUnit));
}

void Axis::moveRel(float du) {
  if (!_st) return;
  _st->move(lround(du * countsPerUnit));
}

float Axis::position() const {
  return _st ? (_st->currentPosition() / countsPerUnit) : 0.0f;
}

void Axis::setPosition(float u) {
  if (!_st) return;
  _st->setCurrentPosition(lround(u * countsPerUnit));
}

bool Axis::busy() const { return _st && (_st->distanceToGo() != 0); }

void Axis::halt() {
  if (!_st) return;
  long p = _st->currentPosition();
  _st->setCurrentPosition(p);   // 同时把目标位置清零、速度清零
  _st->setSpeed(0);
}

void Axis::stopSmooth() {
  if (!_st) return;
  _st->stop();
}

void Axis::update() {
  if (!_st) return;
  if (!_homing) {
    long d = _st->distanceToGo();
    if (d < 0 && limitMin())      halt();   // 撞下限位，立刻停
    else if (d > 0 && limitMax()) halt();
  }
  _st->run();
}

void Axis::enable(bool on) {
  _enabled = on;
  if (_enPin < 0) return;
  digitalWrite(_enPin, on ? EN_ENABLE_LEVEL : EN_DISABLE_LEVEL);
}

// ---------------------------------------------------------------- 输入
bool Axis::readActive(int8_t pin) const {
  if (pin < 0) return false;
#if LIMIT_ACTIVE_LOW
  return digitalRead(pin) == LOW;
#else
  return digitalRead(pin) == HIGH;
#endif
}

bool Axis::limitMin() const { return readActive(_minPin); }
bool Axis::limitMax() const { return readActive(_maxPin); }
bool Axis::atHome() const { return readActive(_homePin); }

// ---------------------------------------------------------------- 回零
// 两段式回零：快速逼近 → 退回 backoff → 慢速二次逼近 → 置零
bool Axis::home(int dir, float fastUnits, float backoffUnits, float slowUnits) {
  if (!_st || _homePin < 0) return false;
  if (dir == 0) dir = 1;
  _homing = true;

  float fast = dir * fastUnits * countsPerUnit;     // 步/秒（带符号）
  float slow = dir * slowUnits * countsPerUnit;

  bool ok = seekHome(fast);
  halt();

  if (ok) {
    long n = (long)(fabsf(backoffUnits) * countsPerUnit + 0.5f);
    runSteps(n, -fast * 0.4f);                      // 反向退回
    ok = seekHome(slow);
    halt();
  }

  _homing = false;
  if (ok) {
    _st->setCurrentPosition(0);
    _st->setSpeed(0);
  }
  return ok;
}

// 以恒定速度朝一个方向走，直到原点开关触发
bool Axis::seekHome(float stepsPerSec) {
  if (fabsf(stepsPerSec) < 1.0f) stepsPerSec = (stepsPerSec < 0 ? -1.0f : 1.0f);
  _st->setSpeed(stepsPerSec);
  uint32_t t0 = millis();
  while (!atHome()) {
    _st->runSpeed();
    if (millis() - t0 > HOME_TIMEOUT_MS) return false;
  }
  return true;
}

// 恒速走固定步数（用于回退）
void Axis::runSteps(long n, float stepsPerSec) {
  if (!_st || n <= 0) return;
  if (fabsf(stepsPerSec) < 1.0f) stepsPerSec = (stepsPerSec < 0 ? -1.0f : 1.0f);
  _st->setSpeed(stepsPerSec);
  long start = _st->currentPosition();
  uint32_t t0 = millis();
  while (labs(_st->currentPosition() - start) < n) {
    _st->runSpeed();                 // 内部按节拍出步，未到时间会立即返回
    if (millis() - t0 > HOME_TIMEOUT_MS) break;
  }
}
