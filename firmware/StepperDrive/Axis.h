/* =====================================================================
 *  Axis.h  ——  单轴对象：封装 AccelStepper + 使能 + 限位 + 回零
 *
 *  一个 Axis 可以是：
 *    · STEP/DIR 型（DM542、TB6600、A4988、DRV8825、TMC2209…）
 *    · 四线直接型（28BYJ-48 + ULN2003，半步驱动）
 *  两者对上层命令接口完全一致。
 * ===================================================================== */
#pragma once
#include <Arduino.h>
#include <AccelStepper.h>

class Axis {
public:
  Axis(char id, const char *unitName, float countsPerUnit);
  ~Axis();

  // 绑定硬件
  void attachStepDir(uint8_t stepPin, uint8_t dirPin, int8_t enPin);
  void attach4Wire(uint8_t p1, uint8_t p2, uint8_t p3, uint8_t p4);
  void attachLimits(int8_t minPin, int8_t maxPin);
  void attachHome(uint8_t pin);
  void begin(float maxSpeedUnits, float accelUnits);

  // 标识
  char        id;
  const char *unit;          // "deg" 或 "mm"
  float       countsPerUnit; // 脉冲当量的倒数：每单位多少个脉冲

  bool  ready() const { return _st != nullptr; }
  float maxSpeed() const;
  float accel() const;
  void  setMaxSpeed(float unitsPerSec);
  void  setAccel(float unitsPerSec2);

  // 运动控制（单位：度 / mm）
  void  moveTo(float u);
  void  moveRel(float du);
  float position() const;
  void  setPosition(float u);
  bool  busy() const;
  void  halt();          // 立刻停（急停）
  void  stopSmooth();    // 按加速度平滑停
  void  update();        // 必须每 loop 调用

  // 使能
  void enable(bool on);
  bool enabled() const { return _enabled; }

  // 回零：dir = +1 / -1，找到原点开关后把该点置 0
  bool home(int dir, float fastUnits, float backoffUnits, float slowUnits);

  bool limitMin() const;
  bool limitMax() const;
  bool atHome() const;

private:
  AccelStepper *_st     = nullptr;
  int8_t        _enPin  = -1;
  int8_t        _minPin = -1;
  int8_t        _maxPin = -1;
  int8_t        _homePin = -1;
  bool          _homing = false;
  bool          _enabled = true;

  bool readActive(int8_t pin) const;
  bool seekHome(float stepsPerSec);
  void runSteps(long n, float stepsPerSec);
};
