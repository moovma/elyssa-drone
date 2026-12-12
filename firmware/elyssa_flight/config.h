// Elyssa drone - settings. Change values here, not in the code.
#pragma once

// ---------------- Pins (Elyssa v5, GPIO numbers) ----------------
// Motors: chosen on pins powered from 3.3 V, never used at boot, not shared with anything on Elyssa.
//   Avoided: GPIO47/48 (PWM2/PWM3) and GPIO33-37 (SPI pins) run from the chip's flash supply (VDD_SPI),
//   which can be 1.8 V on some ESP32-S3 versions: too low to turn the AO3400A fully on.
//   Avoided: GPIO0, 3, 45, 46 (boot strapping pins), GPIO43/44 (serial), GPIO7 (battery sense).
#define PIN_M1   1    // IO0  front right
#define PIN_M2   2    // IO1  front left
#define PIN_M3   14   // PWM1 rear left
#define PIN_M4   4    // IO3  rear right
#define PIN_BAT  BAT_SENSE   // Moovma name: IO6 = GPIO7, battery / 2 when JP3 is bridged
// IMU (I2C 17/18) and RGB LED (39/38/33) are on Elyssa and driven by Moovma's built-in functions.

// ---------------- Motors ----------------
#define MOTOR_PWM_HZ    20000   // above hearing, fine for AO3400A with a 100 R gate resistor
#define MOTOR_PWM_BITS  10      // 0..1023
#define MOTOR_IDLE      0.06f   // spin when armed with throttle at zero (0..1)
#define MOTOR_MAX       1.00f

// Spin direction (seen from above). Diagonal motors spin the same way.
//   M1 front right and M3 rear left: COUNTER-CLOCKWISE, CCW propellers
//   M2 front left  and M4 rear right: CLOCKWISE (reverse the motor wires), CW propellers
// If yaw goes the wrong way in the motor test, flip this sign instead of rewiring.
#define YAW_SIGN  1.0f

// ---------------- IMU orientation ----------------
// Drone axes: +X = right (header side), +Y = front (antenna), +Z = up.
// Each drone axis = sign * IMU axis (0 = IMU X, 1 = IMU Y, 2 = IMU Z).
// Check with the serial command "imu": tilt right -> roll +, nose up -> pitch +, turn right -> yaw rate +.
#define AX_X 0
#define AX_Y 1
#define AX_Z 2
#define SG_X  1.0f
#define SG_Y  1.0f
#define SG_Z  1.0f

// ---------------- Control ----------------
#define LOOP_HZ        1000
#define MAX_ANGLE_DEG  30.0f    // stick fully over
#define MAX_YAW_DPS    180.0f
#define ANGLE_KP       5.0f     // angle error (deg) -> rate (deg/s)

// Rate PID, output in motor fraction per deg/s. Start here, tune with props on, in hand, over grass.
#define RATE_RP_KP   0.0016f
#define RATE_RP_KI   0.0040f
#define RATE_RP_KD   0.00003f
#define RATE_Y_KP    0.0040f
#define RATE_Y_KI    0.0060f
#define I_LIMIT      0.15f

#define CRASH_ANGLE_DEG   70.0f   // disarm above this tilt
#define LINK_TIMEOUT_MS   400     // no command for this long -> land
#define LAND_THROTTLE     0.35f   // throttle while landing on link loss (lower than hover)
#define LAND_TIME_MS      2500    // then motors stop

// ---------------- Battery ----------------
#define BATTERY_SENSE   1         // 0 if JP3 is not bridged
#define BAT_DIVIDER     2.0f
#define BAT_LOW_V       3.40f     // under load: LED blinks red, throttle limited
#define BAT_LAND_V      3.20f     // under load for 2 s: lands
#define BAT_COMPENSATE  1         // scale motor output by 4.0 V / battery so the feel stays the same

// ---------------- Wi-Fi ----------------
#define WIFI_SSID   "Elyssa-Drone"
#define WIFI_PASS   "elyssa123"   // at least 8 characters; change it
#define WIFI_CHANNEL 6
