/*
 * =====================================================================================
 *  ELYSSA DRONE - flight controller for a small brushed quadcopter
 * =====================================================================================
 *
 *  Board:  Tools > Board > Moovma > Elyssa
 *  Fly:    on your phone, join the Wi-Fi "Elyssa-Drone", open http://192.168.4.1
 *  Files:  config.h    = every setting (pins, limits, starting PID values, Wi-Fi)
 *          web_page.h  = the phone page (joysticks + tuning sliders)
 *          TUNING.md   = how to tune, START_HERE.md = how to bring it up step by step
 *
 *  HOW A QUADCOPTER STAYS IN THE AIR (the big picture)
 *  ---------------------------------------------------
 *  A quadcopter has no wings and is naturally unstable: left alone it tips over in less
 *  than a second. A computer must correct it hundreds of times per second. Every
 *  1 millisecond (1000 times per second) this program does the same 5 steps:
 *
 *     1. MEASURE   read the IMU (motion sensor): how fast the drone is rotating (gyroscope)
 *                  and which way gravity points (accelerometer).
 *     2. ESTIMATE  combine both into the drone's tilt angles: roll and pitch.
 *     3. COMPARE   the pilot's sticks say which angle we WANT. The difference between
 *                  wanted and measured is the "error".
 *     4. CORRECT   a PID controller turns the error into a correction strength.
 *     5. MIX       share throttle + corrections between the 4 motors and drive them.
 *
 *  THE AXES (seen from above, antenna = front)
 *  -------------------------------------------
 *           front (antenna, +Y)
 *        M2 (CW)        M1 (CCW)
 *            \          /
 *             \  ____  /
 *              |Elyssa|        +X = right (header side), +Z = up
 *             /  ----  \
 *            /          \
 *        M3 (CCW)       M4 (CW)
 *
 *   ROLL  = tilting left/right.   Positive = right side DOWN.
 *   PITCH = tilting nose up/down. Positive = nose UP.
 *   YAW   = turning flat, like a compass needle. Positive = nose turns RIGHT.
 *
 *  Diagonal motors spin the same way, so their turning forces cancel and the drone
 *  does not spin on itself. Making one diagonal pair faster than the other turns it (yaw).
 */

#include <WiFi.h>         // Elyssa creates its own Wi-Fi network (access point)
#include <WebServer.h>    // small web server that serves the phone page and receives the sticks
#include <Preferences.h>  // stores the tuned values in flash memory, kept after power off
#include "config.h"       // all the settings
#include "web_page.h"     // the HTML page, stored as text

// =====================================================================================
//  PART 1 - TUNABLE VALUES
//  These numbers change how the drone behaves. They start with the values written in
//  config.h, can be changed live from the phone (TUNE button) and saved in flash.
// =====================================================================================

struct Params {
  // Rate PID for roll and pitch (P = push back against the error, I = remove slow drift,
  // D = brake fast movements). Explained in detail in PART 7.
  float rp_kp = RATE_RP_KP;
  float rp_ki = RATE_RP_KI;
  float rp_kd = RATE_RP_KD;
  // Rate PID for yaw (no D: yaw is slow and smooth on a small quad)
  float y_kp = RATE_Y_KP;
  float y_ki = RATE_Y_KI;
  float ang_kp  = ANGLE_KP;        // how strongly an angle error asks for rotation
  float max_ang = MAX_ANGLE_DEG;   // tilt reached with the stick fully over
  float idle  = MOTOR_IDLE;        // motor power when armed with throttle at zero
  float hover = 0.45f;             // motor power that just holds the drone in the air
  float trim_r = 0;                // small angle corrections if it always drifts one way
  float trim_p = 0;
};

Params P;                // the values in use
const Params DEFAULTS;   // a copy of the starting values, for the DEFAULTS button

// A table that links each value to its name, so the phone page and the serial monitor
// can read and change any of them by name (for example "rp_kp").
struct Field {
  const char *name;
  float *value;
};
Field FIELDS[] = {
  {"rp_kp", &P.rp_kp}, {"rp_ki", &P.rp_ki}, {"rp_kd", &P.rp_kd},
  {"y_kp", &P.y_kp},   {"y_ki", &P.y_ki},
  {"ang_kp", &P.ang_kp}, {"max_ang", &P.max_ang},
  {"idle", &P.idle}, {"hover", &P.hover},
  {"trim_r", &P.trim_r}, {"trim_p", &P.trim_p},
};
const int FIELD_COUNT = sizeof(FIELDS) / sizeof(FIELDS[0]);

Preferences prefs;   // access to the flash memory

// =====================================================================================
//  PART 2 - SHARED STATE
//  The ESP32-S3 has 2 processor cores. Core 1 runs the flight loop (loop()), core 0 runs
//  the web server. They share the stick values. A "critical section" (portENTER_CRITICAL)
//  makes sure one core never reads half-written values while the other is writing them.
// =====================================================================================

portMUX_TYPE stickLock = portMUX_INITIALIZER_UNLOCKED;

// Written by the web server (core 0), read by the flight loop (core 1).
// "volatile" tells the compiler these can change at any moment from elsewhere.
volatile float stickThrottle = 0;   // 0 .. 1
volatile float stickYaw = 0;        // -1 (left) .. +1 (right)
volatile float stickRoll = 0;       // -1 .. +1
volatile float stickPitch = 0;      // -1 .. +1
volatile bool  armButton = false;   // the ARM button on the phone page
volatile uint32_t lastStickTime = 0;   // millis() of the last message from the phone

// Flight state
bool  armed = false;        // true = motors allowed to spin
float roll = 0;             // estimated tilt, degrees
float pitch = 0;
float batteryVolts = 4.0f;  // filtered battery voltage
const char *statusText = "starting";   // shown on the phone page

// Motor test from the serial monitor (props off!)
float testPower[4] = {0, 0, 0, 0};
uint32_t testEndTime = 0;

WebServer server(80);   // port 80 = normal web address, no ":number" needed

// =====================================================================================
//  PART 3 - THE MOTION SENSOR (IMU)
//  Elyssa carries an LSM6DS3TR-C: a gyroscope (rotation speed) and an accelerometer
//  (acceleration, which includes gravity). Moovma's board package already has functions
//  for it, so we use them: elyssa_imu_begin(), elyssa_imu_read(), ...
// =====================================================================================

// Start the IMU and set it up for flight. Returns false if it does not answer.
bool imuStart() {
  if (!elyssa_imu_begin()) return false;        // talk to the chip, check it is there
  // 1660 samples per second: a fresh measurement every 0.6 ms, faster than our 1 ms loop.
  if (!elyssa_imu_set_rate(1660)) return false;
  // Gyroscope range +-2000 degrees per second: even a crash or a flip is measured correctly.
  if (!elyssa_imu_set_gyro_range(2000)) return false;
  // Accelerometer range +-8 g: motor vibration does not overflow the measurement.
  if (!elyssa_imu_set_accel_range(8)) return false;
  return true;
}

// Read the IMU and give the result in DRONE axes.
//   gyro[0..2]  = rotation speed around X, Y, Z in degrees per second
//   accel[0..2] = acceleration along X, Y, Z in g (1 g = gravity)
// The chip may be mounted turned on the board, so config.h says which chip axis is which
// drone axis (AX_...) and whether it is reversed (SG_... = +1 or -1).
void imuRead(float gyro[3], float accel[3]) {
  float chipGyro[3], chipAccel[3];
  // One call reads everything from the same instant. Moovma also subtracts the gyro
  // offset found by elyssa_imu_calibrate_gyro().
  if (!elyssa_imu_read(chipGyro, chipAccel, NULL)) return;   // read failed: keep old values

  const int   axis[3] = {AX_X, AX_Y, AX_Z};
  const float sign[3] = {SG_X, SG_Y, SG_Z};
  for (int i = 0; i < 3; i++) {
    gyro[i]  = sign[i] * chipGyro[axis[i]];
    accel[i] = sign[i] * chipAccel[axis[i]];
  }
}

// A gyroscope never reads exactly 0 when still: it has a small offset, different on each
// chip. If we did not remove it, the drone would think it is slowly rotating and lean.
// Moovma measures the offset for 1 second; then we check the drone really stayed still.
bool calibrateGyro() {
  if (!elyssa_imu_calibrate_gyro(1000)) return false;

  float gyro[3] = {0, 0, 0}, accel[3];
  float biggest = 0;
  for (int n = 0; n < 200; n++) {
    imuRead(gyro, accel);
    float total = fabsf(gyro[0]) + fabsf(gyro[1]) + fabsf(gyro[2]);
    if (total > biggest) biggest = total;
    delay(2);
  }
  return biggest < 6.0f;   // more than 6 deg/s means someone moved it: try again
}

// =====================================================================================
//  PART 4 - MOTORS AND LED
//  Brushed motors are driven by PWM: the pin switches on and off 20 000 times per second.
//  The fraction of time it is ON (the "duty cycle") sets the motor power:
//  0 = stopped, 0.5 = half power, 1 = full power.
//  On the carrier, each pin drives a MOSFET (an electronic switch) that carries the
//  motor current, because a GPIO pin can only give about 20 mA and a motor needs ~1.5 A.
// =====================================================================================

const uint8_t MOTOR_PIN[4] = {PIN_M1, PIN_M2, PIN_M3, PIN_M4};
const uint32_t PWM_MAX = (1 << MOTOR_PWM_BITS) - 1;   // 10 bits -> 1023 = 100 %

// power[i] goes from 0.0 (off) to 1.0 (full)
void setMotors(const float power[4]) {
  for (int i = 0; i < 4; i++) {
    float p = constrain(power[i], 0.0f, 1.0f);   // never outside 0..1
    ledcWrite(MOTOR_PIN[i], (uint32_t)(p * PWM_MAX));
  }
}

void stopMotors() {
  const float zero[4] = {0, 0, 0, 0};
  setMotors(zero);
}

// The RGB LED on Elyssa, with Moovma's helper. Colour = red + green + blue mixed.
//   blue = starting, green = ready, white = armed (flying), red blinking = battery low
void led(bool red, bool green, bool blue) {
  setLedColor((ElyssaColor)(red | (green << 1) | (blue << 2)));
}

// =====================================================================================
//  PART 5 - SAVING AND CHANGING THE TUNABLE VALUES
// =====================================================================================

void loadParams() {             // read saved values (keep the default if none saved)
  prefs.begin("tune", true);    // "tune" = name of our storage area, true = read only
  for (int i = 0; i < FIELD_COUNT; i++)
    *FIELDS[i].value = prefs.getFloat(FIELDS[i].name, *FIELDS[i].value);
  prefs.end();
}

void saveParams() {
  prefs.begin("tune", false);
  for (int i = 0; i < FIELD_COUNT; i++) prefs.putFloat(FIELDS[i].name, *FIELDS[i].value);
  prefs.end();
}

bool setParam(const String &name, float value) {   // change one value by its name
  for (int i = 0; i < FIELD_COUNT; i++) {
    if (name == FIELDS[i].name) { *FIELDS[i].value = value; return true; }
  }
  return false;   // no value with that name
}

String paramsAsJson() {   // {"rp_kp":0.0016,...} for the phone page
  String s = "{";
  for (int i = 0; i < FIELD_COUNT; i++) {
    if (i > 0) s += ",";
    s += "\"" + String(FIELDS[i].name) + "\":" + String(*FIELDS[i].value, 6);
  }
  return s + "}";
}

// =====================================================================================
//  PART 6 - THE WEB SERVER (runs on core 0, separate from the flight loop)
//  The phone page sends the stick positions 25 times per second to /c and gets back the
//  battery, the angles and a status text. Other addresses read and change the tuning.
// =====================================================================================

void handleSticks() {   // address /c?t=0.5&y=0&r=0&p=0&a=1
  portENTER_CRITICAL(&stickLock);
  stickThrottle = constrain(server.arg("t").toFloat(), 0.0f, 1.0f);
  stickYaw      = constrain(server.arg("y").toFloat(), -1.0f, 1.0f);
  stickRoll     = constrain(server.arg("r").toFloat(), -1.0f, 1.0f);
  stickPitch    = constrain(server.arg("p").toFloat(), -1.0f, 1.0f);
  armButton     = (server.arg("a") == "1");
  lastStickTime = millis();
  portEXIT_CRITICAL(&stickLock);

  char reply[128];
  snprintf(reply, sizeof(reply), "{\"armed\":%d,\"bat\":%.2f,\"roll\":%.1f,\"pitch\":%.1f,\"msg\":\"%s\"}",
           armed, batteryVolts, roll, pitch, statusText);
  server.send(200, "application/json", reply);
}

void webServerTask(void *unused) {
  server.on("/", [] { server.send_P(200, "text/html", PAGE); });             // the page
  server.on("/c", handleSticks);                                               // sticks
  server.on("/params", [] { server.send(200, "application/json", paramsAsJson()); });
  server.on("/set", [] {                                                       // a slider moved
    for (int i = 0; i < server.args(); i++) setParam(server.argName(i), server.arg(i).toFloat());
    server.send(200, "text/plain", "ok");
  });
  server.on("/save", [] { saveParams(); server.send(200, "text/plain", "saved"); });
  server.on("/defaults", [] { P = DEFAULTS; server.send(200, "application/json", paramsAsJson()); });
  server.begin();

  while (true) {            // this task never ends: answer the phone, then rest 1 ms
    server.handleClient();
    vTaskDelay(1);
  }
}

// =====================================================================================
//  PART 7 - SERIAL MONITOR COMMANDS (USB, 115200 baud, only when disarmed)
//    imu          print angles and rotation speeds for 10 s, to check the axes
//    m1 20        spin motor 1 at 20 % for 2 s  (REMOVE THE PROPELLERS FIRST)
//    p            list the tunable values
//    set rp_kp 0.002   change one value      save   keep the values after power off
// =====================================================================================

void serialCommands() {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n');
  line.trim();

  if (line == "imu") {
    uint32_t start = millis();
    float gyro[3], accel[3];
    while (millis() - start < 10000) {
      imuRead(gyro, accel);
      float r = atan2f(-accel[0], accel[2]) * RAD_TO_DEG;
      float p = atan2f(accel[1], accel[2]) * RAD_TO_DEG;
      Serial.printf("roll %6.1f  pitch %6.1f  | roll rate %6.1f  pitch rate %6.1f  yaw rate %6.1f\n",
                    r, p, gyro[1], gyro[0], -gyro[2]);
      delay(100);
    }
  } else if (line.length() >= 4 && line[0] == 'm' && line[2] == ' ') {   // "m1 20"
    int motor = line[1] - '1';                                            // '1' -> 0
    float percent = constrain(line.substring(3).toFloat(), 0.0f, 50.0f); // 50 % max for safety
    if (motor >= 0 && motor < 4) {
      for (int i = 0; i < 4; i++) testPower[i] = (i == motor) ? percent / 100 : 0;
      testEndTime = millis() + 2000;
      Serial.printf("motor %d at %.0f %% for 2 s\n", motor + 1, percent);
    }
  } else if (line == "p") {
    for (int i = 0; i < FIELD_COUNT; i++) Serial.printf("  %-8s %.6f\n", FIELDS[i].name, *FIELDS[i].value);
  } else if (line.startsWith("set ")) {
    int space = line.indexOf(' ', 4);
    bool ok = space > 0 && setParam(line.substring(4, space), line.substring(space + 1).toFloat());
    Serial.println(ok ? "ok" : "unknown name");
  } else if (line == "save") {
    saveParams();
    Serial.println("saved");
  } else if (line.length() > 0) {
    Serial.println("commands: imu | m1 20 | p | set rp_kp 0.002 | save");
  }
}

// =====================================================================================
//  SETUP - runs once at power on
// =====================================================================================

void setup() {
  // Motors first, and OFF: they must never twitch while the board starts.
  for (int i = 0; i < 4; i++) ledcAttach(MOTOR_PIN[i], MOTOR_PWM_HZ, MOTOR_PWM_BITS);
  stopMotors();
  led(0, 0, 1);   // blue = starting

  Serial.begin(115200);
  delay(300);
  loadParams();
  analogReadResolution(12);   // battery reading with 12 bits (0..4095)

  // Without the IMU the drone cannot fly: blink red forever.
  if (!imuStart()) {
    statusText = "IMU error";
    Serial.println("IMU not found");
    while (true) { led(1, 0, 0); delay(150); led(0, 0, 0); delay(150); }
  }

  // Gyro calibration: the drone must be STILL on a flat surface. Purple = it moved, retrying.
  delay(200);
  while (!calibrateGyro()) {
    statusText = "keep still";
    led(1, 0, 1); delay(300); led(0, 0, 1);
  }

  // Wi-Fi access point: the phone connects directly to Elyssa, no router needed.
  WiFi.mode(WIFI_AP);
  WiFi.softAP(WIFI_SSID, WIFI_PASS, WIFI_CHANNEL);
  WiFi.setSleep(false);   // no power saving: commands arrive without delay

  // Start the web server on core 0. Arguments: function, name, memory, -, priority, -, core.
  xTaskCreatePinnedToCore(webServerTask, "web", 8192, NULL, 1, NULL, 0);

  statusText = "ready";
  Serial.println("Elyssa drone ready. Wi-Fi " WIFI_SSID ", open http://192.168.4.1");
}

// =====================================================================================
//  LOOP - the flight controller, runs exactly 1000 times per second on core 1
// =====================================================================================

void loop() {
  // "static" variables keep their value from one loop to the next.
  static uint32_t nextTick = micros();
  static float integralRoll = 0, integralPitch = 0, integralYaw = 0;
  static float lastRollRate = 0, lastPitchRate = 0;
  static float dRoll = 0, dPitch = 0;
  static uint32_t lowBatterySince = 0, landingSince = 0;
  static bool armButtonBefore = false;
  static uint8_t batteryCounter = 0;
  const float dt = 1.0f / LOOP_HZ;   // time between two loops: 0.001 s

  // ---- Wait for the next 1 ms tick, so every loop is exactly 1 ms apart ----
  while ((int32_t)(micros() - nextTick) < 0) { }
  nextTick += 1000000 / LOOP_HZ;

  // ---------------------------------------------------------------------------------
  // STEP 1 - MEASURE
  // ---------------------------------------------------------------------------------
  float gyro[3], accel[3];
  imuRead(gyro, accel);
  // Rotation speeds in degrees per second, with the signs we chose (see the top comment).
  float rollRate  = gyro[1];    // rotation around the front axis (Y)
  float pitchRate = gyro[0];    // rotation around the right axis (X)
  float yawRate   = -gyro[2];   // rotation around the vertical axis, + = nose to the right

  // ---------------------------------------------------------------------------------
  // STEP 2 - ESTIMATE THE ANGLES (complementary filter)
  // Two ways to know the tilt, each with a weakness:
  //  - Gyroscope: add up the rotation speed over time. Smooth and fast, but tiny errors
  //    add up, so it slowly drifts away.
  //  - Accelerometer: gravity points down, so its direction gives the tilt directly.
  //    Never drifts, but vibration makes it very noisy.
  // We take 99.8 % of the gyro answer and 0.2 % of the accelerometer answer every loop:
  // fast and smooth like the gyro, and slowly pulled back to the truth by gravity.
  // ---------------------------------------------------------------------------------
  float accelRoll  = atan2f(-accel[0], accel[2]) * RAD_TO_DEG;
  float accelPitch = atan2f(accel[1], accel[2]) * RAD_TO_DEG;
  float gForce = sqrtf(accel[0] * accel[0] + accel[1] * accel[1] + accel[2] * accel[2]);
  // Only trust the accelerometer when it measures about 1 g (only gravity, no hard moves).
  float trust = (gForce > 0.8f && gForce < 1.2f) ? 0.002f : 0.0f;
  roll  = (roll + rollRate * dt) * (1 - trust) + accelRoll * trust;
  pitch = (pitch + pitchRate * dt) * (1 - trust) + accelPitch * trust;

  // Battery: read every 20 ms and smooth it (the voltage jumps when motors change speed).
  if (BATTERY_SENSE && ++batteryCounter >= 20) {
    batteryCounter = 0;
    float volts = analogReadMilliVolts(PIN_BAT) * BAT_DIVIDER / 1000.0f;   // pin sees half
    batteryVolts = batteryVolts * 0.95f + volts * 0.05f;
  }

  // ---------------------------------------------------------------------------------
  // Read the sticks (copy them all at once, safely, from the web server core)
  // ---------------------------------------------------------------------------------
  float throttle, yawStick, rollStick, pitchStick;
  bool armPressed;
  uint32_t silence;
  portENTER_CRITICAL(&stickLock);
  throttle = stickThrottle; yawStick = stickYaw; rollStick = stickRoll; pitchStick = stickPitch;
  armPressed = armButton;
  silence = millis() - lastStickTime;
  portEXIT_CRITICAL(&stickLock);
  bool phoneConnected = (lastStickTime != 0) && (silence < LINK_TIMEOUT_MS);

  // ---------------------------------------------------------------------------------
  // ARMING - motors may only start when it is safe
  // ---------------------------------------------------------------------------------
  if (armPressed && !armButtonBefore && !armed) {      // ARM was just pressed
    if (!phoneConnected)                       statusText = "no link";
    else if (throttle > 0.05f)                 statusText = "throttle down to arm";
    else if (fabsf(roll) > 20 || fabsf(pitch) > 20) statusText = "not level";
    else if (BATTERY_SENSE && batteryVolts < BAT_LAND_V) statusText = "battery low";
    else {
      armed = true;
      integralRoll = integralPitch = integralYaw = 0;   // start the PID fresh
      statusText = "ARMED";
    }
  }
  if (!armPressed && armed && phoneConnected) { armed = false; statusText = "disarmed"; }
  armButtonBefore = armPressed;

  // Crash: tilted too far, it cannot recover. Stop the motors to protect them and people.
  if (armed && (fabsf(roll) > CRASH_ANGLE_DEG || fabsf(pitch) > CRASH_ANGLE_DEG)) {
    armed = false;
    statusText = "crash: disarmed";
  }

  // ---------------------------------------------------------------------------------
  // SAFETY - lost phone or empty battery: land by itself
  // ---------------------------------------------------------------------------------
  bool landing = false;
  if (armed && !phoneConnected) { landing = true; statusText = "link lost: landing"; }
  if (armed && BATTERY_SENSE && batteryVolts < BAT_LAND_V) {
    if (lowBatterySince == 0) lowBatterySince = millis();
    if (millis() - lowBatterySince > 2000) { landing = true; statusText = "battery: landing"; }
  } else {
    lowBatterySince = 0;
  }
  if (landing) {
    if (landingSince == 0) landingSince = millis();
    rollStick = pitchStick = yawStick = 0;               // stay level
    if (millis() - landingSince > LAND_TIME_MS) { armed = false; statusText = "landed"; }
  } else {
    landingSince = 0;
  }

  // ---------------------------------------------------------------------------------
  // NOT ARMED: motors off (or the serial motor test), LED shows the state, stop here
  // ---------------------------------------------------------------------------------
  if (!armed) {
    serialCommands();
    if (testEndTime != 0 && millis() < testEndTime) setMotors(testPower);
    else { testEndTime = 0; stopMotors(); }
    bool low = BATTERY_SENSE && batteryVolts < BAT_LOW_V;
    led(low && (millis() / 250) % 2, !low, 0);   // green, or red blinking if battery low
    return;
  }

  // ---------------------------------------------------------------------------------
  // THROTTLE - stick in the middle = hover power, so holding height is easy
  //   stick 0.0 -> idle,   stick 0.5 -> hover,   stick 1.0 -> full power
  // ---------------------------------------------------------------------------------
  float power;
  if (throttle < 0.5f) power = P.idle + (P.hover - P.idle) * (throttle * 2);
  else                 power = P.hover + (MOTOR_MAX - P.hover) * ((throttle - 0.5f) * 2);
  if (BATTERY_SENSE && batteryVolts < BAT_LOW_V) power = min(power, P.hover + 0.1f);
  if (landing) power = LAND_THROTTLE;   // a bit less than hover: it sinks gently

  // ---------------------------------------------------------------------------------
  // STEP 3 - COMPARE: from wanted angle to wanted rotation speed (the "angle loop")
  // Example: we want 10 deg, we are at 4 deg -> error 6 deg -> ask to rotate at
  // 6 x ang_kp = 30 deg/s towards it. As we get closer, the asked speed gets smaller.
  // ---------------------------------------------------------------------------------
  float wantedRollRate  = (rollStick  * P.max_ang + P.trim_r - roll)  * P.ang_kp;
  float wantedPitchRate = (pitchStick * P.max_ang + P.trim_p - pitch) * P.ang_kp;
  float wantedYawRate   = yawStick * MAX_YAW_DPS;   // yaw: the stick sets turning speed

  // ---------------------------------------------------------------------------------
  // STEP 4 - CORRECT with a PID controller (the "rate loop")
  //   error = wanted rotation speed - measured rotation speed
  //   P (proportional): correction proportional to the error. Big error, big push.
  //   I (integral):     adds up the error over time. Fixes a small error that P alone
  //                     never removes (wind, a heavier side, a weaker motor).
  //   D (derivative):   reacts to how fast the rotation changes. Acts like a brake that
  //                     stops overshooting. Taken from the measurement, filtered, because
  //                     it amplifies vibration.
  // ---------------------------------------------------------------------------------
  float errorRoll  = wantedRollRate  - rollRate;
  float errorPitch = wantedPitchRate - pitchRate;
  float errorYaw   = wantedYawRate   - yawRate;

  // Only integrate when really flying: on the ground the error never goes away and the
  // integral would grow huge ("wind-up"), then flip the drone at take-off.
  if (power > P.idle + 0.05f) {
    integralRoll  = constrain(integralRoll  + errorRoll  * P.rp_ki * dt, -I_LIMIT, I_LIMIT);
    integralPitch = constrain(integralPitch + errorPitch * P.rp_ki * dt, -I_LIMIT, I_LIMIT);
    integralYaw   = constrain(integralYaw   + errorYaw   * P.y_ki  * dt, -I_LIMIT, I_LIMIT);
  }

  // Change of rotation speed per second, smoothed (80 % old + 20 % new).
  dRoll  = dRoll  * 0.8f + 0.2f * (rollRate  - lastRollRate)  / dt;
  dPitch = dPitch * 0.8f + 0.2f * (pitchRate - lastPitchRate) / dt;
  lastRollRate = rollRate;
  lastPitchRate = pitchRate;

  float correctRoll  = P.rp_kp * errorRoll  + integralRoll  - P.rp_kd * dRoll;
  float correctPitch = P.rp_kp * errorPitch + integralPitch - P.rp_kd * dPitch;
  float correctYaw   = constrain(P.y_kp * errorYaw + integralYaw, -0.3f, 0.3f) * YAW_SIGN;

  // ---------------------------------------------------------------------------------
  // STEP 5 - MIX: share power and corrections between the 4 motors
  //   Roll right  (+): left motors (M2, M3) faster, right motors (M1, M4) slower.
  //   Pitch up    (+): front motors (M1, M2) faster, rear motors (M3, M4) slower.
  //   Yaw right   (+): the CCW pair (M1, M3) faster, the CW pair (M2, M4) slower.
  //                    A propeller pushes the frame the opposite way to its spin, so the
  //                    faster CCW props turn the frame clockwise = nose to the right.
  // ---------------------------------------------------------------------------------
  float motor[4];
  motor[0] = power - correctRoll + correctPitch + correctYaw;   // M1 front right (CCW)
  motor[1] = power + correctRoll + correctPitch - correctYaw;   // M2 front left  (CW)
  motor[2] = power + correctRoll - correctPitch + correctYaw;   // M3 rear left   (CCW)
  motor[3] = power - correctRoll - correctPitch - correctYaw;   // M4 rear right  (CW)

  // If a motor asks for more than 100 %, lower ALL of them by the same amount. The
  // differences between motors (what keeps the drone level) stay; only height suffers.
  float highest = max(max(motor[0], motor[1]), max(motor[2], motor[3]));
  if (highest > MOTOR_MAX) {
    for (int i = 0; i < 4; i++) motor[i] -= highest - MOTOR_MAX;
  }

  // As the battery empties, the same PWM gives less thrust. Boost it a little so the
  // drone feels the same from full (4.2 V) to almost empty.
  float boost = 1.0f;
  if (BATTERY_SENSE && BAT_COMPENSATE) boost = constrain(4.0f / batteryVolts, 1.0f, 1.3f);

  for (int i = 0; i < 4; i++) motor[i] = constrain(motor[i], P.idle, MOTOR_MAX) * boost;
  setMotors(motor);
  led(1, 1, 1);   // white = armed
}
