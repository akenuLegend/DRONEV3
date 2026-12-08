/*
 * DRONE_ALT_HOLD_1M - ESP32-S3-DevKitC-1 (44 chan) + MPU6050 + BMP388 + MTF01P + 4x ESC
 *
 * Nen tang: testZone/drone_pilot/drone_pilot.ino
 * Nang cap: cat canh co kiem soat va giu cao do ALT_TARGET_M.
 * Tu 0xA41F1207 firmware chi build cho ESP32-S3 (FQBN esp32:esp32:esp32s3).
 * Ban ESP32 classic cuoi cung: backup/drone_alt_hold_1m_cfgA41F1206_esp32classic.ino.orig
 *
 * CHAN   M1(FL,CW)=11  M2(FR,CCW)=13  M3(BR,CW)=14  M4(BL,CCW)=12
 *        (chieu quay/canh quat da xac nhan dung voi drone that)
 *        MPU6050 SDA=40 SCL=41 INT=39 | BMP388 + OLED SDA=2 SCL=1
 *        MTF01P TX->GPIO21, RX<-GPIO47 (UART1, Micolink 115200)
 *        Tu 0xA41F1208 chan cam bien doi theo mach in 1 lop PCBDroneDesign/v4.
 *        OLED cam xoay 180 do tren mach v4, firmware quay hinh bang setRotation(2).
 *
 * AN TOAN
 *   - ESC phai da hieu chuan bang sketch rieng (main/cali).
 *   - KHONG tu ARM. Can lenh ARM roi TAKEOFF hop le tu sender da ghep MAC.
 *   - MTF01P la cao do chinh; BMP388 du phong ngan han va doi chieu.
 *   - Mat link/mat range/qua cao/qua thoi gian -> TU HA CANH, khong giu ga vo han.
 *   - Khoa an toan chi go duoc bang RESET board.
 */

#define ENABLE_OLED             1   // SSD1306 128x64 dung chung bus AUX voi BMP388

#include <Wire.h>
#include <math.h>
#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include <esp_timer.h>
#include <esp_attr.h>
#include <esp_system.h>
#include <ArduinoOTA.h>
#include "driver/ledc.h"
#include "soc/ledc_struct.h"
#include "hal/ledc_ll.h"
#if ENABLE_OLED
  #include <Adafruit_GFX.h>
  #include <Adafruit_SSD1306.h>
#endif

// ============================================================================
// 1. CAU HINH
// ============================================================================

// -- Chan ESC (X-frame) --
// Bon chan ESC nam lien nhau o hang J1 chan 17..20 cua DevKitC-1 (GPIO11..14).
static const int ESC_PIN_M1 = 11, ESC_PIN_M2 = 13, ESC_PIN_M3 = 14, ESC_PIN_M4 = 12;
static const int ESC_CH_M1 = 0, ESC_CH_M2 = 1, ESC_CH_M3 = 2, ESC_CH_M4 = 3;
// LEDC cua ESP32-S3 toi da 14 bit (classic 20 bit). O 200 Hz moi buoc la 0.31 us,
// khoang 3277 buoc trong dai 1000..2000 us. Chi tang ESC_PWM_HZ (vd. 400) sau khi
// da thu ESC o tan so do; static_assert ben duoi chan chu ky ngan hon xung max.
static const int ESC_PWM_HZ = 200, ESC_PWM_BITS = 14;
static const int ESC_MIN_US = 1000, ESC_MAX_US = 2000;

// -- I2C --
#define MPU_SDA   40
#define MPU_SCL   41
#define MPU_FREQ  400000UL
#define MPU_ADDR  0x68
// Chan INT cua GY-521. MPU6050 phat xung 50 us moi khi co mau moi (1 kHz). Vong
// lap doc IMU ngay sau xung thay vi tu dem gio, nen khong doc trung hoac bo sot
// mau khi dong ho MPU va ESP32 lech nhau. Khong thay xung trong
// IMU_DRDY_TIMEOUT_MS thi tu quay ve nhip theo micros() nhu ban cu.
#define IMU_DRDY_ENABLE 1
#define MPU_INT_PIN     39
static const uint32_t IMU_DRDY_TIMEOUT_MS = 3;

// -- Cam bien cao do --
#define AUX_SDA 2
#define AUX_SCL 1
#define AUX_FREQ 400000UL
#define MTF_RX_PIN 21   // ESP32 nhan, noi chan TX cua MTF01P
#define MTF_TX_PIN 47   // ESP32 phat, noi chan RX cua MTF01P
#define MTF_BAUD 115200UL
// Bo dem RX cua UART1. Mac dinh cua core la 256 byte, log 2026-11-29 do backlog
// toi 216 byte. 1024 byte chua duoc khoang 37 frame (370 ms) khi task bi tre.
#define MTF_RX_BUFFER 1024
// BMP388/BMP390 tu do o che do NORMAL 50 Hz (ap suat x8, nhiet x1, IIR 7).
// Task chi doc 7 byte STATUS+DATA moi BMP_POLL_MS va nhan mau khi co co drdy.
static const uint32_t BMP_POLL_MS = 10;
#define ALT_TASK_CORE 0
#define ALT_TASK_PRIO 2
#define ALT_TASK_STACK 6144
#define AUX_MUTEX_WAIT_MS 2

#if ENABLE_OLED
  #define OLED_SDA AUX_SDA
  #define OLED_SCL AUX_SCL
  #define OLED_ADDR 0x3C
  #define OLED_ROTATION 2   // 2 = 180 do, cho mach v4; 0 cho mach v2/v3
  #define OLED_TASK_CORE 0
  #define OLED_TASK_STACK 4096
  #define OLED_TASK_PRIO 1
  #define OLED_MS 250
#endif
// Bo dem Serial TX. Khong co bo dem, Serial.print chan vong dieu khien khi FIFO
// 128 byte cua UART day (vd. 3 dong in luc TAKEOFF lam tre ~12 ms).
#define SERIAL_TX_BUFFER 2048

// -- ESP-NOW --
#define WIFI_CHANNEL      1
#define ONLY_FROM_PEER    1
#define ESPNOW_TASK_PRIO  (configMAX_PRIORITIES - 1)
#define ESPNOW_TASK_CORE  0
#define ESPNOW_TASK_STACK 3072
#define ESPNOW_QUEUE_LEN  4
#define ESPNOW_MSG_MAX    24
#define LINK_TIMEOUT_MS   3000UL

// -- OTA (nap qua WiFi) --
// Chi bat khi sender gui CMD_OTA luc DISARMED. Drone phat WiFi rieng tren
// WIFI_CHANNEL (khong can internet), Arduino IDE nap qua cong mang.
// Doi mat khau truoc khi dung that; it nhat 8 ky tu (yeu cau cua WPA2).
static const char OTA_AP_SSID[]  = "DroneOTA";
static const char OTA_PASSWORD[] = "12345678";
static const char OTA_HOSTNAME[] = "drone-1m";
static const uint32_t OTA_WINDOW_MS = 300000UL;  // khong nap trong 5 phut thi khoi dong lai
#define OTA_TASK_CORE  0
#define OTA_TASK_PRIO  1
#define OTA_TASK_STACK 6144

static uint8_t peerMac[6] = {0xA0, 0xB7, 0x65, 0xF6, 0x43, 0x10};
// Sender chi nhan goi tu MAC drone ghi san trong sender_1m.ino. Board S3 moi co
// MAC khac; DRONE_FIXED_MAC 1 dat MAC STA cua drone bang MAC board ESP32 cu nen
// khong phai nap lai sender. Dat 0 de dung MAC goc cua chip, khi do sua peerMac
// trong sender_1m.ino theo dong "[ESPNOW] MAC board nay" luc khoi dong.
#define DRONE_FIXED_MAC 1
static const uint8_t DRONE_STA_MAC[6] = {0x3C, 0x8A, 0x1F, 0xA7, 0x8D, 0x40};
// Doi CA HAI khoa trong drone va sender truoc khi dung that.
static const uint8_t espnowPmk[ESP_NOW_KEY_LEN] = {
  0x44,0x52,0x4F,0x4E,0x45,0x2D,0x31,0x4D,0x2D,0x50,0x4D,0x4B,0x30,0x30,0x31,0x21
};
static const uint8_t espnowLmk[ESP_NOW_KEY_LEN] = {
  0x41,0x4C,0x54,0x2D,0x48,0x4F,0x4C,0x44,0x2D,0x4C,0x4D,0x4B,0x30,0x30,0x31,0x21
};

// -- Telemetry nguoc --
#define TELEM_ENABLE     1
#define TELEM_HZ         10
#define TELEM_TASK_PRIO  1
#define TELEM_TASK_CORE  0
#define TELEM_TASK_STACK 3072
#define TELEM_MAGIC      0xD1
#define TELEM_VER        7
#define TELEM_SERIAL     0

// ID thu cong cua manifest cau hinh flight. Tang khi layout/tham so flight doi;
// build date/time in luc khoi dong tach rieng de truy vet dung binary.
// 0xA41F1201: sua A01 (dem mat flow khi hold bi chan), gyro bias chung (A03),
// bu quay optical flow + FLOWCAL, chot motor khi touchdown (A04/A05),
// khoi phuc UART MTF, dung I-term khi altitude COAST.
// 0xA41F1202: ALT_TARGET_M 0.80 -> 1.00 m.
// 0xA41F1203: them che do OTA (lenh CMD_OTA, chi khi DISARMED).
// 0xA41F1204: OLED truc tiep cho thu bang tay (CMD_OLED_LIVE), Serial TX buffer
// de lenh TAKEOFF khong lam tre vong dieu khien.
// 0xA41F1205: bu quay flow theo cong thuc hinh hoc (gain ly thuyet +1/-1, chia
// cos^2 goc nghieng), bu troi yaw do tu luc DISARMED dung yen.
// 0xA41F1206: driver BMP388 che do NORMAL thay thu vien Adafruit, bo dem RX MTF
// 1024 byte, watchdog vong dieu khien, hoc lai zero flow khi DISARMED dung yen
// (A11), chan doan timing lay max theo cua so 1 s, bo code chet (THRUST_EXPO).
// 0xA41F1207: chuyen sang ESP32-S3-DevKitC-1: chan moi, LEDC 14 bit, doc IMU theo
// xung INT cua MPU6050, giu MAC drone cu (DRONE_FIXED_MAC).
// 0xA41F1208: doi chan cam bien cho mach in 1 lop v4 (MPU6050 SCL 41, SDA 40,
// INT 39; I2C AUX SCL 1, SDA 2; MTF01P RX 21, TX 47), OLED quay 180 do.
// 0xA41F1213: bay 09:45 roi dat o 14.9 s nhay len ~0.5 m/s, len 0.44 m. Khau I tich
// tu -40 xuong -58 us trong cu nhay, correction kep -100 us (ga 1395, duoi hover
// ~1475) 0.4 s; voi tre luc day/vz ~0.3 s drone roi 0.5-0.7 m/s cham dat du ga da
// len 1565. Touchdown bat dau ramp tu 1557 us (tren hover) nen drone bat len 0.77 m
// roi roi lat. Sua: TAKEOFF chi tich I khi |loi van toc| < TAKEOFF_I_MAX_VERR_MPS,
// ALT_CORRECTION_DOWN_US 100 -> 60, touchdown bat dau ramp tu toi da hover uoc
// luong - TOUCHDOWN_START_BELOW_HOVER_US.
// 0xA41F1212: bay 09:31 yo-yo 0.09-0.47 m quanh muc ~0.3 m, khong toi 0.5 m: ga bi
// tran TAKEOFF (ga roi dat - breakaway + 35 = 1476 us) cat suot thoi gian, va vi
// chua toi ALT_HOLD nen tran khong bao gio nha. Bo tran ga TAKEOFF. Vong do cao
// manh hon nua theo yeu cau: ALT_POS_KP 1.0, ALT_VEL_KP 100, ALT_VEL_KI 80, gioi
// han gia toc vsp 0.6 m/s^2, ALT_VEL_MAX_UP 0.30, slew ga 600 us/s.
// 0xA41F1211: bay 2026-12-08 09:24 len 0.48 m roi roi xuong dat. Setpoint TAKEOFF
// cham sau drone nen vsp bi kep 0, khau I tich am trong luc leo va P qua yeu khi
// roi. Sua: setpoint TAKEOFF bam theo do cao dat duoc (chi tang), vong do cao
// manh hon (ALT_POS_KP 0.8, ALT_VEL_KP 80, ALT_VEL_KI 60), yaw them quyen
// (YAW_RATE_OUT_LIMIT 110, RATE_I_LIMIT_YAW 90) vi yaw can ~60 us de dung yen.
// 0xA41F1210: feed-forward sau roi dat = ga roi dat - TAKEOFF_BREAKAWAY_US (bay
// 2026-12-08 09:09: can ~30-40 us de thoat mat dat, roi bay duoc o ga thap hon
// nen van vot 0.9 m/s); GROUND_TRANSITION ngung tang ga khi vz vuot
// TAKEOFF_RAMP_HOLD_VZ_MPS. Sender in moi goi telemetry (10 Hz) khi bay.
// 0xA41F1209: ALT_TARGET_M 1.00 -> 0.50 m, ALT_MAX_M 1.60 -> 1.00 m. Cat canh
// em hon: ramp ga cham hon, ga luc roi dat lam feed-forward (nap san I-term),
// support va tran ga trong TAKEOFF tinh tu ga roi dat thay vi HOVER_THROTTLE.
// Bay day 2026-12-08: HOVER 1495 cao hon hover that ~30 us, drone vot 1.0 m/s
// len 1.25 m va giat day.
// 0xA41F1218: log 11:14/11:15 rung 1.3..3.6 g khi bay. Accel chi do huong luc
// day nen Madgwick keo goc ve "phang" khi drone nghieng va tang toc ngang. Tren
// POS_HOLD_MIN_ALT_M, goc duoc sua bang accel tru gia toc ngang do tu flow
// (FLOW_AID_*). Tat bo hoc trim cua 0xA41F1217. Khau I giu vi tri 8 do, KI 4,
// goc toi da 12 do. Yaw tren san co dai rieng va bu yaw tinh 75 us de khong
// quay -50 do/s luc roi dat. Telemetry v7 249 byte (aidPR, aid%).
// 0xA41F1219: sua truc flow theo bai thu tay (FLOW_SWAP_XY 1, X +1, Y -1).
// Sua dau phep xoay yaw cua odometry va giu vi tri (yaw nguoc kim dong ho duong).
// Bu lever arm yaw cho MTF01P o dau drone (FLOW_SENSOR_FORWARD_M). Trang thu
// motor bang tay khi DISARMED (MOTOR_PREVIEW_*), motor khong quay.
// 0xA41F1220: bay 12:47 (log 124733) nhap nho 0.24..0.81 m chu ky ~2.1 s ngay tu
// lan dau vao ALT_HOLD. Tre tu ga toi vz ~0.35 s nen vong do cao qua manh tao
// dao dong tu duy tri. Giam ALT_POS_KP 1.30 -> 0.70, ALT_VEL_KP 100 -> 70,
// ALT_VEL_KI 80 -> 40. Truoc do drone ket 12 s o 0.30..0.37 m trong
// ALTITUDE_CAPTURE: khau I nap -30 bi cong TAKEOFF khoa vi |loi van toc| > 0.15.
// Cong TAKEOFF nay chi chan chieu tich am (drone len nhanh hon lenh).
static const uint32_t FLIGHT_CONFIG_SIGNATURE = 0xA41F1220UL;

// -- Nhip --
static const uint32_t CONTROL_HZ     = 250;
static const int      IMU_OVERSAMPLE = 4;
static const uint32_t SAMPLE_HZ      = CONTROL_HZ * IMU_OVERSAMPLE;
static const uint32_t SAMPLE_US      = 1000000UL / SAMPLE_HZ;
static const uint32_t SERIAL_US      = 100000UL;
static const uint32_t TELEM_US       = 1000000UL / TELEM_HZ;

// -- Ga --
static const int   IDLE_THROTTLE      = 1000;
// Tren khung dang test, 1400 us da bat dau nang con 1500 us leo rat manh.
// Log bay cho thay luc giu cao thuc te nam gan 1495..1505 us. Dung 1495 lam
// feed-forward de PI khong phai bu thieu luc ngay sau khi roi dat.
static const int   HOVER_DEFAULT      = 1495;
static const int   MOTOR_MIN_US       = 1050;
static const int   HOVER_MIN_ALLOWED  = 1050;
static const int   HOVER_MAX_ALLOWED  = 1750;
static const float THROTTLE_BAND_PCT  = 0.25f;
static const int   THROTTLE_BAND_MIN  = 60;
static const int   THROTTLE_BAND_MAX  = 350;
static const float HOVER_SLEW_US_PER_S = 100.0f;

// -- Arm / an toan --
static const float ARM_MAX_ANGLE     = 25.0f;
static const float ARM_MAX_RATE      = 15.0f;
static const float ARM_CONFIRM_S     = 2.0f;
static const float SPOOL_UP_S        = 0.4f;
static const float TRIP_RAMP_S       = 1.5f;
static const float LEVEL_OFFSET_MAX  = 10.0f;
static const int   SENSOR_FAIL_LIMIT = (int)(SAMPLE_HZ / 20);
// Watchdog vong dieu khien (cach ArduPilot va firmware_lab lam): mot esp_timer
// doc lap kiem tra controlTick() co hoan tat khong. Khi motor dang duoc phep
// quay (khac DISARMED) ma qua thoi gian nay chua xong mot tick, timer tat xung
// ESC roi khoi dong lai board, thay vi de LEDC giu nguyen ga cuoi cung.
static const uint32_t CONTROL_WDT_TIMEOUT_MS = 100;

// -- Tu dong cat canh / giu ALT_TARGET_M --
// MTF nam cao hon diem thap nhat cua drone 12 cm: tru offset nay de ra clearance.
static const float MTF_SENSOR_TO_DRONE_BOTTOM_M = 0.12f;
// Muc tieu he thong: giu 0.50 m (khoang cach day drone - mat dat) va giu vi tri.
static const float ALT_TARGET_M             = 0.50f;
// 0.30 -> 0.15: feed-forward tu ga roi dat thay cho viec duoi theo drone vot len.
static const float ALT_SETPOINT_SLEW_MPS    = 0.15f;
// Day nhanh den gan vung co luc nang; day chi la moc doi ramp, khong phai
// dieu kien xac nhan roi dat.
static const int   TAKEOFF_GROUND_TRANSITION_US = 1380;
// Sau moc 1380 us van tang cham hon de han che cu bat luc lift.
static const float TAKEOFF_SPOOL_RAMP_US_PER_S = 200.0f;
// 90 -> 50: trong 0.15 s xac nhan roi dat, ga chi vuot diem lift ~8 us.
static const float TAKEOFF_RAMP_US_PER_S     = 50.0f;
static const float TAKEOFF_LIFTOFF_M         = 0.06f;
static const float TAKEOFF_LIFTOFF_VZ_MPS    = 0.10f;
static const float TAKEOFF_LIFTOFF_CONFIRM_S = 0.15f;
// Khong coi mot nhip lui sau cu bat luc lift la roi. Chi arm bao ve nay sau khi
// da len du cao, roi yeu cau ca do cao thap + van toc di xuong trong mot khoang.
static const float TAKEOFF_CLEARANCE_ARM_M   = 0.25f;
static const float TAKEOFF_FALL_ALT_M        = 0.12f;
static const float TAKEOFF_FALL_VZ_MPS       = -0.08f;
static const float TAKEOFF_FALL_CONFIRM_S    = 0.20f;
// Trong vung moi roi dat, khong cho velocity damping cat collective sau hon
// ga luc roi dat; luc nay hieu ung mat dat va attitude dang handover.
static const float TAKEOFF_SUPPORT_ALT_M     = 0.30f;
static const float TAKEOFF_SUPPORT_TIME_S    = 1.50f;
static const float TAKEOFF_SUPPORT_MARGIN_US = 5.0f;
// Ga can de thoat mat dat cao hon ga bay tu do (bay 09:09: cat 30-40 us duoi ga
// roi dat ma van tang toc len 0.9 m/s). Feed-forward = ga roi dat - muc nay.
// Neu drone chim lai, khau I va P keo ga len trong TAKEOFF.
static const float TAKEOFF_BREAKAWAY_US      = 30.0f;
// Trong GROUND_TRANSITION, vz vuot muc nay thi ngung tang ga, khong cho den luc
// xac nhan roi dat (xac nhan cham ~0.15 s, ga da du thua).
static const float TAKEOFF_RAMP_HOLD_VZ_MPS  = 0.15f;
// Task 4: chi ap dung khi con cham dat va trong handover ngay sau lift.
static const float TAKEOFF_GROUND_MAX_TILT_DEG      = 8.0f;
static const float TAKEOFF_GROUND_ABORT_ANGLE_DEG   = 12.0f;
static const float TAKEOFF_GROUND_ABORT_RATE_DPS    = 45.0f;
static const float TAKEOFF_GROUND_ABORT_CONFIRM_S   = 0.10f;
static const float TAKEOFF_LEVEL_SLEW_DEG_PER_S     = 3.0f;
static const float TAKEOFF_GROUND_MOTOR_DELTA_US    = 50.0f;
// Tren san yaw co dai rieng ngoai TAKEOFF_GROUND_MOTOR_DELTA_US: toi da muc nay
// cong bu yaw tinh. Log 0xA41F1217: yaw chi con ~15 us sau pitch/roll, yaw PID
// bao hoa +110 ma drone van quay -50..-60 do/s va truot 0.25 m truoc khi roi dat.
static const float TAKEOFF_GROUND_YAW_MAX_US        = 40.0f;
static const float TAKEOFF_ATTITUDE_TRANSFER_S      = 0.30f;
static const float ALT_LAND_SLEW_MPS        = 0.08f;
static const float ALT_LAND_NEAR_SLEW_MPS   = 0.04f;
static const float ALT_LAND_NEAR_MAX_DOWN_MPS = 0.06f;
static const float LAND_NEAR_GROUND_M       = 0.40f;
static const float ALT_THROTTLE_UP_US_PER_S         = 600.0f;  // 350 -> 600 (0xA41F1212)
static const float ALT_THROTTLE_DOWN_US_PER_S       = 600.0f;
static const float LAND_THROTTLE_UP_US_PER_S        = 250.0f;
static const float LAND_FALL_ARREST_UP_US_PER_S     = 250.0f;
static const float LAND_FALL_ARREST_VZ_MPS          = -0.18f;
static const float LAND_FALL_ARREST_MIN_ALT_M       = 0.05f;
static const float LAND_THROTTLE_DOWN_US_PER_S      = 250.0f;
static const float LAND_NEAR_THROTTLE_DOWN_US_PER_S = 180.0f;
static const float LAND_THROTTLE_HEADROOM_US         = 50.0f;
static const float LAND_NEAR_THROTTLE_HEADROOM_US    = 20.0f;
static const float LAND_THROTTLE_MAX_US              = 1530.0f;
static const float BLIND_THROTTLE_DOWN_US_PER_S     = 25.0f;
// 0.50 -> 0.80 (0xA41F1211): bay 09:24 drone roi tu 0.48 m vi vong do cao qua mem.
// Bay 12:47 (0xA41F1219) dao dong 0.24..0.81 m chu ky 2.1 s voi ALT_POS_KP 1.30.
static const float ALT_POS_KP               = 0.70f;  // 1.30 -> 0.70 (0xA41F1220)
static const float ALT_POS_DEADBAND_M       = 0.015f;
static const float ALT_VEL_DEADBAND_MPS     = 0.025f;
static const float ALT_VEL_MAX_UP_MPS       = 0.30f;  // 0.22 -> 0.30 (0xA41F1212)
static const float ALT_VEL_MAX_DOWN_MPS     = 0.10f;  // Giam lai tu 0.25 de tranh lao xuong qua nhanh
static const float ALT_VEL_ACCEL_UP_MPS2    = 0.60f;  // 0.30 -> 0.60 (0xA41F1212)
static const float ALT_VEL_ACCEL_DOWN_MPS2  = 0.60f;
// 50 -> 80 (0xA41F1211): roi 0.47 m/s chi tao +23 us. Yo-yo cu do setpoint keo theo z, da bo.
static const float ALT_VEL_KP_US_PER_MPS    = 70.0f;  // 100 -> 70 (0xA41F1220)
static const float ALT_VEL_KI_US_PER_M      = 40.0f;  // 80 -> 40 (0xA41F1220)
static const float ALT_I_LIMIT_US           = 120.0f; // Tang 50->120 cho I-term du vung hoat dong
static const float ALT_CORRECTION_UP_US     = 100.0f; // Tang 70->100 de keo drone len dut khoat
// 100 -> 60 (0xA41F1213): voi tre ~0.3 s, cat 75 us trong 0.4 s lam drone roi tu 0.44 m.
static const float ALT_CORRECTION_DOWN_US   = 60.0f;
// TAKEOFF: khong tich I am khi drone len nhanh hon lenh qua muc nay. Cu nhay
// luc roi dat la dong luong, khong phai loi hover; tich vao I lam ga thap sai
// huong khi roi. Chieu duong van tich (0xA41F1220): drone thap hon dich va
// cham hon lenh thi I phai tang, neu khong se ket o 0.3 m nhu bay 12:47.
static const float TAKEOFF_I_MAX_VERR_MPS   = 0.15f;
// Touchdown bat dau ramp tu toi da (HOVER_THROTTLE + I) - muc nay, de drone vua
// cham dat voi ga cao khong bat len lai (bay 09:45 bat len 0.77 m roi lat).
static const float TOUCHDOWN_START_BELOW_HOVER_US = 40.0f;
static const float ALT_HOLD_TOLERANCE_M     = 0.08f;
static const float ALT_MAX_M                = 1.00f;
static const float ALT_LANDED_M             = 0.10f;
static const float ALT_LANDED_VZ_MPS        = 0.25f;
static const float ALT_LANDED_CONFIRM_S     = 0.40f;
static const float LAND_TOUCHDOWN_DOWN_US_PER_S = 250.0f;
static const float LAND_TOUCHDOWN_TIMEOUT_S = 2.0f;
static const float LAND_MOTOR_RAMP_S         = 1.0f;
static const float TAKEOFF_NO_RISE_S        = 4.0f;
static const float TAKEOFF_TIMEOUT_S        = 20.0f;
static const float MAX_FLIGHT_S             = 60.0f;
static const float LAND_TIMEOUT_S           = 24.0f;
static const uint32_t ARMED_IDLE_TIMEOUT_MS = 15000UL;
static const uint32_t RANGE_FRESH_MS        = 250;
static const uint32_t RANGE_FAILSAFE_MS     = 800;
static const uint32_t BARO_FRESH_MS         = 250;
static const uint32_t ALT_COAST_MS           = 600;
static const uint32_t BLIND_LAND_MS         = 8000;
static const uint32_t ALTITUDE_SNAPSHOT_STALE_MS = 100;

// -- Hop nhat MTF01P + BMP388 --
// MTF chinh xac hon o 1 m; BMP chi them thanh phan cham va noi tiep khi MTF mat.
static const uint8_t ALT_SOURCE_NONE         = 0;
static const uint8_t ALT_SOURCE_MTF          = 1;
static const uint8_t ALT_SOURCE_BARO         = 2;
static const uint8_t ALT_SOURCE_FUSED        = 3;
static const uint8_t ALT_SOURCE_COAST        = 4;
static const uint8_t RANGE_VELOCITY_SAMPLES = 7;
static const float RANGE_FILTER_TAU_S        = 0.06f;
// Log 0xA41F1214: mau str=30 lam z tut 8 cm va vz -0.26 m/s trong 0.1 s.
static const uint8_t RANGE_MIN_STRENGTH      = 60;
static const float RANGE_VELOCITY_TAU_S      = 0.10f;
static const float FUSION_BARO_HEIGHT_WEIGHT = 0.10f;
static const float FUSION_BARO_VEL_WEIGHT    = 0.05f;
static const float FUSION_HEIGHT_TAU_MTF_S   = 0.08f;
static const float FUSION_HEIGHT_TAU_BARO_S  = 0.45f;
static const float FUSION_VELOCITY_TAU_S     = 0.08f;
static const float BARO_ALIGN_TAU_S          = 8.0f;
static const float BARO_INNOVATION_GATE_M    = 0.45f;

// -- Giu vi tri ngang bang optical flow MTF01P --
// Hai dong mapping nay PHAI duoc kiem tra bang cach day drone bang tay, khong canh.
// Sau mapping: +forward = ve mui, +right = sang phai than drone.
// Thu tay 2026-12-08 (trang OLED THU DAU FLOW, log 20261208_121202) voi mapping
// cu SWAP 0, X -1, Y +1: day ve mui ra TRAI, day sang trai ra TIEN. Nghia la
// flowVelY = -forward, flowVelX = +right. Lac mui len xuong luc cam tay lam ca
// vF va vR cung nhay (bu gyro tru nham truc), xac nhan hai truc bi trao. Mapping
// cu la phan xa qua duong cheo: duong cheo truoc-phai/sau-trai bi hoi tiep duong
// nen drone troi mot huong ma giu vi tri khong keo ve (bay 15, 16).
#define FLOW_SWAP_XY 1
static const float FLOW_X_SIGN                    = +1.0f;
static const float FLOW_Y_SIGN                    = -1.0f;
static const uint8_t FLOW_GOOD_STATUS             = 0x01;
// Hysteresis quality: chi acquire khi q>=40, nhung sau khi da khoa thi giu
// den q=30. Log A1117 co q dao dong 31..39 tai 0.8m, lam hold bat/tat va reset
// moc XY lien tuc neu dung mot nguong duy nhat.
static const uint8_t FLOW_MIN_QUALITY             = 40;
static const uint8_t FLOW_KEEP_QUALITY            = 30;
static const uint32_t FLOW_MIN_HEIGHT_MM          = 50;
static const uint32_t FLOW_FRESH_MS               = 250;
static const float FLOW_FILTER_TAU_S              = 0.08f;
static const float FLOW_REFERENCE_HEIGHT_M        = 1.0f;
static const float FLOW_CM_S_TO_M_S               = 0.01f;
static const float FLOW_DEADBAND_MPS              = 0.010f;
static const float FLOW_ZERO_SIGMA_MULTIPLIER     = 2.0f;
static const float FLOW_MAX_DEADBAND_MPS          = 0.04f;
static const float FLOW_MAX_SPEED_MPS             = 3.0f;
// A11: zero flow lay trong cua so 1..4 s luc boot sai neu drone bi cham vao (log
// 2026-11-29: troi gia 0.19 m/s khi nam yen). Khi DISARMED, IMU dung yen va drone
// nam tren mat dat calib, zero flow tiep tuc hoc cham; tu luc ARM thi dong bang.
#define FLOW_BIAS_TRACK_ENABLE 1
static const float FLOW_BIAS_TRACK_TAU_S          = 3.0f;
static const float FLOW_BIAS_TRACK_MAX_ALT_M      = 0.03f;
// -- Trang OLED thu dau flow (TEST_PLAN B2 buoc 4) --
// DISARMED va nhac drone cao hon FLOW_TEST_LIFT_ALT_M: OLED hien quang duong
// flow tich phan trong truc than (khong xoay theo yaw). Dua ve mui phai ra TIEN,
// dua sang phai phai ra PHAI. Dat xuong duoi FLOW_TEST_RESET_ALT_M thi ve 0.
static const float FLOW_TEST_LIFT_ALT_M           = 0.15f;
static const float FLOW_TEST_RESET_ALT_M          = 0.06f;
static const float FLOW_TEST_SHOW_MIN_M           = 0.05f;   // nho hon: chua ket luan chieu
// -- Thu motor bang tay (motor KHONG quay) --
// DISARMED, cam drone cao hon FLOW_TEST_LIFT_ALT_M va giu yen MOTOR_PREVIEW_LOCK_S:
// firmware chot moc (vi tri, cao do, huong) roi chay chuoi dieu khien bay that
// (giu vi tri -> PID goc -> giu huong -> mixer) va mot luat giu cao chi co khau P
// (cung hang so ALT_*). Ket qua chi hien len OLED va telemetry, ESC van o
// IDLE_THROTTLE. Dat xuong duoi FLOW_TEST_RESET_ALT_M thi xoa moc.
static const float MOTOR_PREVIEW_LOCK_S           = 1.0f;
static const float MOTOR_PREVIEW_STILL_MPS        = 0.08f;   // |v flow|, |vz| duoi muc nay la yen
static const float MOTOR_PREVIEW_STILL_DPS        = 15.0f;   // rate pitch/roll/yaw duoi muc nay la yen

// -- Bu quay cho optical flow (rotation compensation) --
// Khi than drone xoay pitch/roll, anh mat dat truot qua camera du drone khong
// tinh tien: van toc gia ~ omega(rad/s) * h(m). O h=1.0m, 10 do/s tao 0.17m/s
// gia, lon hon nhieu so voi POS_HOLD_MAX_VEL_MPS. Vong position hold nghieng
// de sua -> rate -> flow gia -> sua tiep: dung chuoi "attitude drift -> flow
// nhieu -> lean" da ghi trong log.
//   flow_bu = flow_do - GAIN * rate_tre(rad/s) * h
// Hinh hoc (camera nhin xuong, cao h, nghieng theta, toc do quay omega):
//   diem camera nhin thay lech ngang s = h * tan(theta)
//   ds/dt = h * omega / cos^2(theta)
// nen khi drone dung yen ma chi xoay, flow van bao van toc h*omega/cos^2.
// Van toc that:  v = (flow_do - GAIN * omega * h) / cos^2(theta_truc)
// Quy uoc firmware: pitch duong = ngoc mui, roll duong = nghieng phai.
//   Ngoc mui: camera quet ve truoc, mat dat troi ve sau nhu khi bay toi -> +1.
//   Nghieng phai: camera quet sang trai, giong khi bay sang trai        -> -1.
// Day la gia tri ly thuyet. Bai FLOWCAL (B4) phai cho gain cung dau, do lon
// gan 1; neu nguoc dau thi doi dau o day. Hai gain nay chi phu thuoc viec mat
// MTF01P nhin xuong dat, khong phu thuoc cho dat tren than.
// Thu tay 2026-12-08: lac mui cho he so -1.1 o truc bi trao, khop gain +1 sau khi sua truc.
static const float FLOW_GYRO_GAIN_FWD   = 1.0f;   // ghep pitchRate -> forward
static const float FLOW_GYRO_GAIN_RIGHT = -1.0f;  // ghep rollRate  -> right
// MTF01P dat o dau drone, truoc tam bon motor mot doan FLOW_SENSOR_FORWARD_M.
// Drone quay yaw toc do w (rad/s, nguoc kim dong ho duong, cung quy uoc yawRate)
// thi mat flow truot sang trai w*d du tam drone dung yen:
//   v_right_tam = v_right_do + w * d
// Gia tri tam tinh, CAN DO LAI: tam bon truc motor -> tam ong kinh flow.
static const float FLOW_SENSOR_FORWARD_M = 0.06f;
// Gioi han duoi cua cos khi chia cos^2 (tuong ung 30 do).
static const float FLOW_TILT_COS_MIN    = 0.866f;
static const uint32_t FLOW_GYRO_DELAY_MS = 40;    // tre flow so voi gyro
#define FLOW_CAL_ENABLE 1
static const float FLOW_CAL_MIN_RATE_DPS = 15.0f;  // chi lay mau khi co kich thich
static const uint32_t FLOW_CAL_REPORT_MS = 3000;
static const uint16_t FLOW_CAL_MIN_SAMPLES = 60;
// UART MTF im lang qua lau (brownout/nhieu) thi mo lai cong, khong chan task.
static const uint32_t MTF_UART_RECOVERY_MS = 1000;
// Bias gyro online cua Madgwick chi hoc khi DISARMED va bi kep bien do.
static const float GYRO_ONLINE_BIAS_MAX_DPS = 3.0f;
// -- Bu troi yaw --
// Khong co la ban nen yaw chi la tich phan gyro z; Madgwick khong hoc duoc bias
// truc z tu trong luc. Do toc do troi con du khi DISARMED va dung yen, roi tu luc
// ARM tru di: yaw_bu = yaw - drift * thoi gian. Log 2026-11-29 do duoc 0 den
// -0.08 deg/s tuy lan khoi dong, nen do lai moi lan thay vi dung hang so co dinh.
#define YAW_DRIFT_COMP_ENABLE 1
static const float YAW_DRIFT_TAU_S      = 10.0f;  // cua so trung binh
static const float YAW_DRIFT_MIN_S      = 5.0f;   // can it nhat chung nay giay dung yen
static const float YAW_DRIFT_MAX_DPS    = 0.5f;   // kep do troi bu
static const float YAW_DRIFT_STILL_DPS  = 2.0f;   // nguong coi la dung yen

// Vong ngang lay error_m = 0 - position_m quanh moc calib; khong co "vung cho
// phep" 50 cm. Toc do/gain o he SI nen khong phu thuoc ALT_TARGET_M.
static const float POS_HOLD_FLOW_CONFIRM_S         = 0.10f;
// Kp toc do vi tri: 0.40/s tao acceleration diu hon; tranh kich dao dong.
static const float POS_HOLD_KP_PER_S                = 0.80f;
static const float POS_HOLD_MAX_VEL_MPS            = 0.35f;
// Kp velocity->tilt (deg moi m/s sai so van toc).
static const float POS_HOLD_VEL_KP_DEG_PER_MPS     = 8.0f;
// Khau I bu luc day ngang co dinh: motor lap lech, moc level lech, lech accel.
// Mo phong voi luc day tuong duong 5 do: KI 1.5 va I 4 do de drone dung yen o
// 1.35 m (cang day, khong keo ve); KI 4, I 8 do, goc toi da 12 do thi lech
// toi da 0.66 m roi ve 0.
static const float POS_HOLD_VEL_KI_DEG_PER_M       = 4.0f;
static const float POS_HOLD_I_LIMIT_DEG            = 8.0f;
// Tong goc giu vi tri; I chiem toi da POS_HOLD_I_LIMIT_DEG, phan con lai cho P.
static const float POS_HOLD_MAX_TILT_DEG           = 12.0f;
// Toc do doi goc giu vi tri toi da (deg/s), tranh giat buoc.
static const float POS_HOLD_TILT_SLEW_DEG_PER_S    = 30.0f;
// Hold chi bat khi da len >= 0.25 m: tranh vong phan hoi duong khi leo nhanh
// (attitude drift -> flow nhieu -> correction -> lean that -> drift tang).
static const float POS_HOLD_MIN_ALT_M               = 0.12f;
static const float POS_HOLD_ESTIMATE_LIMIT_M        = 2.0f;
// Abort radius tang len 1.20 m: drone co du thoi gian tu sua truoc failsafe.
static const float POS_HOLD_ABORT_RADIUS_M          = 1.20f;
static const float POS_HOLD_ABORT_SPEED_MPS         = 0.70f;
// 0.25s thay vi 0.10s: tranh abort oan khi flow spike 1-2 frame.
static const float POS_HOLD_ABORT_CONFIRM_S         = 0.25f;
// Flight log A41F1104 cho thay dau cu lam velocity tang cung chieu correction.
// Pitch duong = ngoc mui, nen phanh van toc toi (+forward) can pitch DUONG;
// roll duong = nghieng phai, phanh van toc phai (+right) can roll AM. Hai truc
// nguoc dau nhau. Log 0xA41F1214: vFR=+0.66 m/s toi, hold ra pitch -2.0 (chuc
// mui) lam drone tang toc them ve truoc.
static const float POS_HOLD_PITCH_SIGN             = -1.0f;

// -- Hoc lech goc MPU bang flow (so sanh gia toc) --
// Log 0xA41F1215: drone dung yen 7 s o cuoi day (flow 0) trong khi MPU bao
// P +5..+7, R -3..-7, tuc goc MPU luc bay lech goc that 5..7 do. Bo quan sat
// du doan gia toc ngang tu goc MPU (a_toi = -g*tan(P+b), a_phai = g*tan(R+b)),
// so voi van toc flow do duoc, va hoc lech b. Setpoint tru b de goc THAT bang
// goc mong muon. Gia tri hoc giu qua cac lan bay, chi xoa khi khoi dong lai.
// 0xA41F1218: TAT. Log 11:14 cho thay sai so goc doi chieu trong 1..2 s, khong
// phai mot lech co dinh; bo hoc trim hoc theo qua do leo/roi (+0.7/+1.4 do) roi
// dung hoc khi drone nhanh hon ATT_TRIM_LEARN_MAX_SPEED_MPS. FLOW_AID_* sua goc
// ngay trong bo uoc luong thay cho no.
#define ATT_TRIM_LEARN_ENABLE 0
static const float ATT_TRIM_OBS_L1_PER_S        = 2.3f;   // keo van toc du doan ve flow
static const float ATT_TRIM_OBS_L2_DEG_PER_M    = 12.0f;  // toc do hoc lech, wn ~1.4 rad/s
static const float ATT_TRIM_MAX_DEG             = 8.0f;
static const float ATT_TRIM_LEARN_MAX_SPEED_MPS = 0.6f;   // nhanh hon: luc can khong con nho
static const float ATT_TRIM_LEARN_MAX_RATE_DPS  = 30.0f;  // bu quay flow kem khi xoay nhanh
static const float ATT_TRIM_INNOVATION_GATE_MPS = 0.5f;   // giat day/nhieu flow: dong bo lai
static const float GRAVITY_MPS2                 = 9.80665f;
static const float ATT_TRIM_SETPOINT_LIMIT_DEG  = 12.0f;
static const float POS_HOLD_ROLL_SIGN              = +1.0f;

// -- Goc nghieng co flow ho tro (uoc luong) --
// Luc bay, accel do luc day cong gia toc thang, khong do trong luc. Drone nghieng
// 5 do thi tang toc ngang g*tan(5 do) va accel van chi vuong goc voi mat canh,
// nen Madgwick keo goc uoc luong ve 0 trong khi goc that van la 5 do. Vong giu
// vi tri khi do ra lenh nghieng ma goc that khong theo: drone troi mot huong va
// keo cang day. Log 0xA41F1217: setpoint va goc MPU lech nhau 3..4 do keo dai
// 1.5 s, rung 1.3..3.6 g, accW 0.02..0.9.
// Tu POS_HOLD_MIN_ALT_M tro len va khi flow tot:
//   goc_do = goc tu accel - atan(gia toc ngang do bang flow / g)
// Accel va goc uoc luong qua 2 tang loc FLOW_AID_MATCH_TAU_S de cung tre voi
// dao ham van toc flow. Sai so (goc_do - goc uoc luong) keo goc ve qua gyro voi
// FLOW_AID_GAIN_PER_S; buoc accel cua Madgwick tat trong luc nay. Luc keo cua
// day buoc khong lam sai: accel do luc keo va flow do gia toc no gay ra.
#define FLOW_AIDED_ATT_ENABLE 1
static const float FLOW_AID_DERIV_TAU_S      = 0.10f;  // loc dao ham van toc flow
static const float FLOW_AID_MATCH_TAU_S      = 0.12f;  // moi tang loc accel/goc uoc luong
static const float FLOW_AID_GAIN_PER_S       = 1.5f;   // tau ~0.7 s
static const float FLOW_AID_ERR_LIMIT_DEG    = 10.0f;
static const float FLOW_AID_MAX_ACCEL_MPS2   = 5.0f;   // lon hon: bo qua mau (flow nhay)
static const float FLOW_AID_MAX_RATE_DPS     = 120.0f;
// Sai so lon keo dai nghia la flow va IMU mau thuan (dau FLOW_X/Y_SIGN sai, flow
// hong): tat ho tro goc va giu vi tri, ha canh, chot den khi DISARM. Chi dem sau
// FLOW_AID_FAULT_ARM_S ke tu luc bat ho tro. Mo phong: dau flow dung thi sai so
// toi da ~2.4 do; dau flow sai thi sai so kep FLOW_AID_ERR_LIMIT_DEG.
static const float FLOW_AID_FAULT_ERR_DEG    = 8.0f;
static const float FLOW_AID_FAULT_S          = 0.6f;
static const float FLOW_AID_FAULT_ARM_S      = 0.8f;

// Trip theo SAI SO goc (muc tieu - thuc te) va phai keo dai, khong phai goc tuyet doi.
static const float SAFE_ANGLE_ERR    = 45.0f;
static const float SAFE_ANGLE_HOLD_S = 0.25f;

// Rung/clip vuot nguong thi CHAN ARM, khong chi bao cao.
static const float ARM_VIB_MAX   = 0.35f;   // g, bien do dinh moi truc
static const int   ARM_CLIP_MAX  = 0;       // so mau bao hoa cho phep

// -- Huong lap chip: 1 = +Y chip ve mui --
#define MPU_MOUNT_Y_FORWARD 1

// -- Dau mixer --
static const float MIX_PITCH_SIGN = +1.0f;
static const float MIX_ROLL_SIGN  = +1.0f;
static const float MIX_YAW_SIGN   = +1.0f;

// -- Can bang tai / trim --
static const int   TRIM_M1 = 0, TRIM_M2 = 0, TRIM_M3 = 0, TRIM_M4 = 0;
// Pin lech ve sau can them moment nang cap motor sau. Gia tri am trong mixer
// nay giam M1/M2 va tang M3/M4. Bu ramp theo collective de khong lam cac motor
// tach nhau dot ngot luc ARM/idle; day la feed-forward moment, khong phai mot
// lenh nghieng than drone. Can xac nhan/tinh chinh tren gia thu co day giu.
static const float CG_PITCH_COMP_US_AT_HOVER = 0.0f;
static const float CG_ROLL_COMP_US_AT_HOVER  = 0.0f;
static const float CG_COMP_MAX_US            = 30.0f;
// Moment yaw tinh: moi lan bay yaw PID can khoang +50..+60 us (M1/M3 cao hon)
// moi dung quay. Feed-forward theo collective de khau I khong phai tich lai
// tu 0 sau moi lan rot khoi san. Duong = nang M1/M3. Log 0xA41F1217: tren 50 us
// nay yaw PID con them trung binh +23..+35 us khi bay.
static const float YAW_TORQUE_COMP_US_AT_HOVER = 75.0f;
static const float YAW_TORQUE_COMP_MAX_US      = 100.0f;
// Level target phai la 0 do. Dung angle trim de che CG lech se tu tao gia toc
// ngang; moment tinh da duoc xu ly rieng boi CG_*_COMP o mixer.
static const float PITCH_TRIM_DEG = 0.0f;
static const float ROLL_TRIM_DEG  = 0.0f;
static const float TRIM_DEG_MAX   = 5.0f;

// -- Loc --
static const float GYRO_LPF_HZ     = 30.0f;
static const float GYRO_YAW_LPF_HZ = 30.0f;
static const float DTERM_LPF_HZ    = 25.0f;
static const float ACC_LPF_HZ      = 20.0f;
static const float SETPOINT_LPF_HZ = 20.0f;   // loc setpoint truoc khi lay sai so
static const float MADGWICK_BETA   = 0.1f;
static const float MADGWICK_ZETA   = 0.05f;

// -- Tin cay accel --
static const float ACC_DEV_FULL = 0.06f;
static const float ACC_DEV_ZERO = 0.25f;
static const int16_t CLIP_LSB   = 32000;

// -- PID --
static const float ATT_US_PER_DEG = 5.0f;

static const float PITCH_RATE_KP  = 1.5f;
static const float PITCH_RATE_KI  = 1.20f;
static const float PITCH_RATE_KD  = 0.04f;
static const float PITCH_ANGLE_KP = ATT_US_PER_DEG / PITCH_RATE_KP;

static const float ROLL_RATE_KP  = 1.5f;
static const float ROLL_RATE_KI  = 1.20f;
static const float ROLL_RATE_KD  = 0.04f;
static const float ROLL_ANGLE_KP = ATT_US_PER_DEG / ROLL_RATE_KP;

static const float YAW_RATE_KP  = 2.50f;
// Yaw can I-term du lon de bu moment tinh cua hai cap motor. Gioi han I=12us
// trong A1114 bat P-term phai duy tri yaw-rate khac 0 va lam khung bay vong tron.
static const float YAW_RATE_KI  = 2.00f;
static const float YAW_RATE_KD  = 0.015f;
static const float YAW_ANGLE_KP = 0.60f;

static const float MAX_RATE     = 200.0f;
static const float MAX_YAW_RATE = 160.0f;

// Gia toc goc toi da (do/s^2) cho sqrt_controller. 0 = tro ve P thuan.
static const float ANGLE_ACCEL_MAX = 200.0f;

static const float RATE_OUT_LIMIT  = 120.0f;
// 70 -> 110, I 55 -> 90 (0xA41F1211): 3 lan bay yaw can 55-70 us de dung yen.
static const float YAW_RATE_OUT_LIMIT = 110.0f;
static const float RATE_I_LIMIT_PR = 60.0f;
static const float RATE_I_LIMIT_YAW = 90.0f;

static const float ITERM_RELAX_DEG  = 7.0f;
static const float ITERM_RELAX_RATE = ITERM_RELAX_DEG * PITCH_ANGLE_KP;

static const float BIAS_LEARN_MAX_RATE = 30.0f;
static const float ANGLE_DEADBAND      = 0.2f;

// -- Mixer: san tham quyen yaw (ArduPilot MOT_YAW_HEADROOM/1000) --
static const float YAW_HEADROOM_PCT = 0.20f;

// -- Bu ga theo goc nghieng (angle boost) --
#define ANGLE_BOOST_ON 1
static const float ANGLE_BOOST_COS_MIN = 0.5f;   // tran boost = 1/0.5 = 2x

// -- Hieu chuan gyro theo hoi tu --
static const int   CAL_BATCH        = 100;    // mau moi lo
static const int   CAL_MAX_BATCH    = 40;     // toi da ~12s
static const float CAL_CONVERGE_DPS = 0.15f;  // hai lo lien tiep phai khop trong nguong nay
static const float CAL_ACC_MOVE_G   = 0.02f;  // accel doi hon muc nay -> bo lo

// -- Trang thai dai dieu khien --
static volatile int hoverTarget    = HOVER_DEFAULT;
static float        hoverSlewF     = (float)HOVER_DEFAULT;
static int          HOVER_THROTTLE = HOVER_DEFAULT;
static int          throttleBand   = 100;

// ============================================================================
// 2. KIEU DU LIEU
// ============================================================================

typedef enum { LPF_ORDER_1 = 1, LPF_ORDER_2 = 2 } LPFOrder;

typedef struct {
  float    tau;
  float    y1, y2;
  LPFOrder order;
} LowPassFilter;

typedef struct {
  float kp, ki, kd;
  float out_limit, i_limit;
  float integral;
  float prev_meas;
  bool  has_prev;
  float i_gate;
  LowPassFilter d_lpf;
} PIDController;

typedef struct {
  PIDController rate;
  LowPassFilter sp_lpf;
  float         angle_kp;
} CascadedAxis;

typedef struct {
  float q0, q1, q2, q3;
  float beta, zeta;
  float bx, by, bz;
} Madgwick;

typedef struct {
  float ax, ay, az;
  float gx, gy, gz;
  bool  clipped;
} ImuSample;

typedef struct {
  float ax, ay, az, gx, gy, gz;
  int   n, clip;
} ImuAccum;

// He so hieu chuan BMP388 da quy doi sang so thuc (xem bmp3ParseCalib).
typedef struct {
  double t1, t2, t3;
  double p1, p2, p3, p4, p5, p6, p7, p8, p9, p10, p11;
} Bmp3Calib;

// Co bao hoa tu mixer, doc o chu ky sau de khoa khau I dung truc.
typedef struct {
  bool roll, pitch, yaw, thr_lo, thr_hi;
} MixLimits;

typedef enum : uint8_t {
  FS_DISARMED = 0,
  FS_ARMED_IDLE,
  FS_TAKEOFF,
  FS_ALT_HOLD,
  FS_LANDING,
  FS_FAILSAFE,
  FS_TRIPPED
} FlightMode;

// Subphase noi bo; giu nguyen FlightMode de khong pha giao thuc/operator flow.
typedef enum : uint8_t {
  PHASE_NONE = 0,
  PHASE_TAKEOFF_SPOOL_UP,
  PHASE_TAKEOFF_GROUND_TRANSITION,
  PHASE_TAKEOFF_CONTROLLED_ASCENT,
  PHASE_TAKEOFF_ALTITUDE_CAPTURE,
  PHASE_LAND_CONTROLLED_DESCENT,
  PHASE_LAND_GROUND_APPROACH,
  PHASE_LAND_TOUCHDOWN_DETECTION,
  PHASE_LAND_MOTOR_RAMP_DOWN
} TransitionPhase;

typedef enum : uint8_t {
  CMD_HEARTBEAT = 0,
  CMD_ARM,
  CMD_TAKEOFF,
  CMD_LAND,
  CMD_DISARM,
  CMD_KILL,
  CMD_SET_HOVER,
  CMD_OTA,
  CMD_OLED_LIVE
} CommandCode;

#define CMD_MAGIC 0xC3
#define CMD_VER   1

// Goi nhi phan co CRC: packet sai/truncated khong bao gio co the bien thanh ARM.
typedef struct __attribute__((packed)) {
  uint8_t  magic;
  uint8_t  ver;
  uint8_t  command;
  uint8_t  reserved;
  uint16_t sequence;
  uint16_t targetCm;
  uint16_t hoverUs;
  uint16_t crc;
} ControlPacket;

static_assert(sizeof(ControlPacket) == 12, "ControlPacket phai la 12 byte");

typedef struct {
  uint8_t buf[ESPNOW_MSG_MAX];
  int  len;
} EspNowMsg;

// Phai giong tung byte voi khoi cung ten trong node_b_sender.ino.
typedef struct __attribute__((packed)) {
  uint8_t  magic, ver, mode, flags;
  uint32_t ms;
  uint16_t loopHz, seq;
  float    pitch, roll, yaw;
  float    pitchRate, rollRate, yawRate;
  float    outP, outR, outY;
  float    iPitch, iRoll, iYaw;
  float    biasX, biasY, biasZ;
  float    calBiasX, calBiasY, calBiasZ;
  float    pitchOffset, rollOffset;
  float    vibX, vibY, vibZ;
  float    accW;
  int16_t  m1, m2, m3, m4;
  int16_t  throttle, hover, hoverTarget;
  uint16_t clip, rx, bad, lost;
  // v7: 19 (18 ky tu). Ban v7 dau dung 20 lam goi 250 byte va sender khong
  // nhan duoc goi nao; esp_now.h: do dai phai nho hon ESP_NOW_MAX_DATA_LEN.
  char     reason[19];

  float    altitudeM, verticalSpeedMps, altitudeSetpointM;
  float    rangeAltitudeM, baroAltitudeM;
  int16_t  altitudeCorrectionUs;
  uint16_t rangeAgeMs, baroAgeMs;
  uint8_t  altitudeSource;       // 0=none, 1=MTF, 2=BMP, 3=fused, 4=coast
  uint8_t  rangeStrength;
  uint8_t  lastCommand;
  uint8_t  transitionPhase;

  // Optical-flow da map vao truc than va vi tri tich phan tu moc calib.
  float    flowForwardMps, flowRightMps;
  float    positionForwardM, positionRightM;
  float    positionPitchDeg, positionRollDeg;
  uint16_t flowAgeMs;
  uint8_t  flowQuality;
  int8_t   flowAidPitchDeci;     // v7: 0.1 do, goc do (accel+flow) tru goc uoc luong

  // Telemetry v5: giu layout 248 byte cua v4, doi identity de ghep dung binary
  // position-hold da chuan hoa; van do duoc timing/sensor thay vi
  // suy doan tu ODR danh nghia. Don vi rate la 0.1Hz, duration la microsecond.
  float    altitudeVelocitySetpointMps;
  float    altitudeIntegralUs;
  uint32_t configSignature;
  uint16_t controlDtUs, controlDtMaxUs, controlOverruns;
  uint16_t mtfRateHz10, mtfGapMaxUs;
  uint16_t bmpRateHz10, bmpReadMaxUs, auxWaitMaxUs;
  uint16_t altitudeGapMaxUs, uartBacklogMax;
  uint16_t mtfBadCrc, mtfStale, bmpReadFail, auxLockMiss;
  int8_t   flowAidRollDeci;      // v7: 0.1 do
  uint8_t  flowAidPct;           // v7: % chu ky co flow ho tro goc trong cua so
} TelemPacket;

static_assert(sizeof(TelemPacket) == 249, "TelemPacket doi kich thuoc - sua sender_1m.ino!");
static_assert(sizeof(TelemPacket) < ESP_NOW_MAX_DATA_LEN, "ESP-NOW: goi phai nho hon 250 byte.");

typedef struct {
  float altitudeM;
  float verticalSpeedMps;
  float rangeAltitudeM;
  float baroAltitudeM;
  uint32_t rangeAgeMs;
  uint32_t baroAgeMs;
  uint8_t source;
  uint8_t rangeStrength;
  float flowForwardMps;
  float flowRightMps;
  uint32_t flowAgeMs;
  uint8_t flowQuality;
  float flowBiasX, flowBiasY;   // zero flow dang dung (raw cm/s tai 1 m)
  uint32_t publishedMs;
  uint16_t mtfRateHz10;
  uint16_t mtfGapMaxUs;
  uint16_t bmpRateHz10;
  uint16_t bmpReadMaxUs;
  uint16_t auxWaitMaxUs;
  uint16_t altitudeGapMaxUs;
  uint16_t uartBacklogMax;
  uint16_t mtfBadCrc;
  uint16_t mtfStale;
  uint16_t bmpReadFail;
  uint16_t auxLockMiss;
  bool calibrated;
  bool rangeFresh;
  bool baroFresh;
  bool flowFresh;
} AltitudeSnapshot;

void telemTask(void *arg);
void espnowTask(void *arg);
void altitudeTask(void *arg);
static bool landingNearGround();

#if ESP_ARDUINO_VERSION >= ESP_ARDUINO_VERSION_VAL(3, 0, 0)
void onEspNowRecv(const esp_now_recv_info_t *info, const uint8_t *data, int len);
#else
void onEspNowRecv(const uint8_t *mac, const uint8_t *data, int len);
#endif

#if ENABLE_OLED
typedef struct {
  // 5 dong flight data + 2 dong WHY/ACT de chan doan failsafe ngay tren OLED.
  float altitudeM, altitudeSetpointM, verticalSpeedMps;
  float flowForwardMps, flowRightMps;
  float positionForwardM, positionRightM;
  int throttle;
  uint8_t altitudeSource, flowQuality;
  FlightMode mode;
  bool linkUp, flowFresh, positionHoldActive;
  const char *reason;
  // Trang OLED truc tiep: goc va bon motor.
  float pitch, roll, yaw;
  int m1, m2, m3, m4;
  uint8_t phase;
  // Trang thu dau flow.
  float flowTestForwardM, flowTestRightM;
  bool flowTestLifted;
  // Trang thu motor (gia tri tinh, motor khong quay).
  bool previewLocked;
  float previewOffForwardM, previewOffRightM, previewOffAltM, previewOffYawDeg;
  float previewTiltPitchDeg, previewTiltRollDeg, previewYawOut;
  int previewM1, previewM2, previewM3, previewM4, previewThrottle, previewThrottleDelta;
} OledSnap;
void oledTask(void *arg);
#endif
void otaTask(void *arg);

// ============================================================================
// 3. BIEN TOAN CUC
// ============================================================================

static LowPassFilter lpfPitchRate, lpfRollRate, lpfYawRate;
static LowPassFilter lpfAccX, lpfAccY, lpfAccZ;
static CascadedAxis  pitchAxis, rollAxis;
static PIDController yawRatePid;
static Madgwick      ahrs;
static ImuAccum      imuAcc;
static MixLimits     mixLimit = {false, false, false, false, false};

static float pitch = 0.0f, roll = 0.0f, yawHeading = 0.0f;
static float pitchRate = 0.0f, rollRate = 0.0f, yawRate = 0.0f;
static float pitchOffset = 0.0f, rollOffset = 0.0f;
static float pitchSetpoint = 0.0f, rollSetpoint = 0.0f, yawRateSetpoint = 0.0f;
static float yawHold = 0.0f;
// Bu troi yaw: toc do troi do khi DISARMED dung yen, dong bang tu luc ARM.
static float yawDriftDps = 0.0f, yawDriftStillS = 0.0f;
static bool  yawDriftReported = false;

static float gyroBiasX = 0.0f, gyroBiasY = 0.0f, gyroBiasZ = 0.0f;
static float accMagRef = 1.0f;
static bool  imuCalibrated = false;

static FlightMode  mode = FS_DISARMED;
static const char *modeReason = "cho lenh ARM";

static int   throttleCmd = IDLE_THROTTLE;
static int   curM1 = IDLE_THROTTLE, curM2 = IDLE_THROTTLE;
static int   curM3 = IDLE_THROTTLE, curM4 = IDLE_THROTTLE;
static float lastP = 0.0f, lastR = 0.0f, lastY = 0.0f;

static float armHoldT = 0.0f, tripRampT = 0.0f, tripAngleT = 0.0f;
static float spoolRatio = 0.0f;
static int   tripStartM1, tripStartM2, tripStartM3, tripStartM4;

static uint32_t nextSampleUs = 0, lastCtrlUs = 0, lastSerialUs = 0;
static uint32_t lastRateUs = 0, lastTelemUs = 0;
static uint32_t ctrlCount = 0;
static uint16_t loopHz = 0;
static int      sampleTick = 0, sensorFailCount = 0;
static bool     loopOverrun = false;
// controlDtMaxUs la max cua cua so 1 s vua xong, khong phai max tu luc boot.
static uint32_t controlDtUs = 0, controlDtMaxUs = 0, controlOverrunCount = 0;
static uint32_t controlDtWindowMaxUs = 0;
static bool     imuStill = false;   // ca ba truc quay cham va accel tin cay

// -- Dong bo doc IMU theo xung INT (data ready) cua MPU6050 --
static TaskHandle_t      loopTaskH = NULL;
static volatile uint32_t imuDrdyIsrCount = 0;
static bool              imuDrdyActive = false;  // true: doc IMU theo xung INT
static uint32_t          imuDrdySkipped = 0;     // so mau bi bo vi vong lap tre

// -- Watchdog vong dieu khien --
static esp_timer_handle_t controlWdtTimer = NULL;
static volatile uint32_t  controlWdtLastMs = 0;
static volatile bool      controlWdtArmed = false;
static bool               controlWdtReady = false;
static const uint32_t     CONTROL_WDT_MAGIC = 0x57445431UL;
// Song sot qua esp_restart() de lan khoi dong sau in ly do.
static RTC_NOINIT_ATTR uint32_t controlWdtResetMagic;

static float    vibX = 0.0f, vibY = 0.0f, vibZ = 0.0f;
static float    vibHoldX = 0.0f, vibHoldY = 0.0f, vibHoldZ = 0.0f;
static float    accWSum = 0.0f;
static uint32_t accWCount = 0, clipCount = 0, clipHold = 0;

// -- ESP-NOW --
static QueueHandle_t     espnowQueue  = NULL;
static TaskHandle_t      espnowTaskH  = NULL;
static volatile uint32_t espnowRx = 0, espnowBad = 0, espnowLost = 0, espnowPing = 0;
static volatile uint32_t espnowLastMs = 0;
static bool              espnowReady = false;
static bool              linkUp = false, linkEverUp = false;
static volatile uint8_t  pendingCommand = CMD_HEARTBEAT;
static volatile uint16_t pendingHoverUs = HOVER_DEFAULT;
static uint16_t          lastActionSequence = 0;
static bool              haveActionSequence = false;
static uint8_t           lastActionCommand = CMD_HEARTBEAT;
static uint32_t          lastActionMs = 0;
static volatile uint8_t  lastCommand = CMD_HEARTBEAT;
static bool              armRequested = false;
// OTA: otaActive chan ARM tu luc bat WiFi; otaInProgress dung vong dieu khien
// va giu ESC o IDLE trong luc ghi flash.
static volatile bool     otaActive = false;
// OLED truc tiep: ve ca khi bay de xem goc/motor. Bat san khi khoi dong theo
// yeu cau giai doan thu bang tay. CMD_OLED_LIVE (lenh 7) bat/tat luc DISARMED.
// Khi bat, moi lan ve OLED giu bus I2C ~25 ms nen BMP388 mat mot so mau.
#define OLED_LIVE_DEFAULT 1
static volatile bool     oledLive = OLED_LIVE_DEFAULT;
static volatile bool     otaInProgress = false;
static volatile uint32_t otaWindowStartMs = 0;
static TaskHandle_t      otaTaskH = NULL;
static uint32_t          armRequestMs = 0;
static uint32_t          armedIdleStartMs = 0;

// -- Failsafe --
static bool  fsLanding = false;
static uint32_t blindLandStartMs = 0;
static int blindLandStartThrottle = HOVER_DEFAULT;
static float altitudeThrottleSlewF = (float)HOVER_DEFAULT;
static bool altitudeThrottleSlewLimited = false;

// -- Cao do --
static HardwareSerial MTFSerial(1);
static TwoWire I2C_AUX(1);
static SemaphoreHandle_t auxI2cMutex = NULL;
static TaskHandle_t altitudeTaskH = NULL;
static volatile uint32_t altitudeSeq = 0;
static AltitudeSnapshot altitudeShared = {};
static AltitudeSnapshot altitudeNow = {};
static volatile float altitudeTiltCos = 1.0f;
// Core 1 ghi: DISARMED va IMU dung yen. Core 0 dung de hoc lai zero flow (A11).
static volatile bool  altitudeImuStill = false;
// Core 1 ghi (moi control tick), core 0 doc de bu quay flow. float 32-bit
// can le ghi/doc nguyen tu tren Xtensa; khong can khoa.
static volatile float altitudeGyroPitchDps = 0.0f, altitudeGyroRollDps = 0.0f;
static volatile float altitudeGyroYawDps = 0.0f;
// cos^2 cua pitch va roll cho bu hinh hoc flow, core 1 ghi, core 0 doc.
static volatile float altitudePitchCos2 = 1.0f, altitudeRollCos2 = 1.0f;
static volatile bool  altitudeFlowCalAllowed = false;
static bool bmpReady = false;
static uint8_t bmpAddress = 0, bmpChipId = 0;
static float altitudeSetpointM = 0.0f;
static float altitudeVelocitySetpointMps = 0.0f;
static float altitudeIntegral = 0.0f;
static float altitudeCorrectionUs = 0.0f;
static float takeoffThrottleF = (float)MOTOR_MIN_US;
// Feed-forward sau roi dat (ga roi dat - TAKEOFF_BREAKAWAY_US): moc cho san
// support cua TAKEOFF.
static float takeoffLiftThrottleUs = (float)MOTOR_MIN_US;
static float takeoffElapsedS = 0.0f, phaseElapsedS = 0.0f;
static float liftoffConfirmS = 0.0f, takeoffFallConfirmS = 0.0f;
static float takeoffGroundAltitudeM = 0.0f;
static bool  takeoffLiftConfirmed = false, takeoffReachedClearance = false;
static float takeoffGroundPitchDeg = 0.0f, takeoffGroundRollDeg = 0.0f;
static float takeoffAttitudePitchSpDeg = 0.0f, takeoffAttitudeRollSpDeg = 0.0f;
static float takeoffGroundUnsafeS = 0.0f, takeoffAttitudeTransferS = 0.0f;
static bool  takeoffAttitudeProfileActive = false;
static float holdConfirmS = 0.0f;
static float landedConfirmS = 0.0f;
static uint32_t flightStartMs = 0;
static uint32_t landingStartMs = 0;
static TransitionPhase transitionPhase = PHASE_NONE;
static int landingRampStartThrottle = IDLE_THROTTLE;
static int landingRampStartM1 = IDLE_THROTTLE, landingRampStartM2 = IDLE_THROTTLE;
static int landingRampStartM3 = IDLE_THROTTLE, landingRampStartM4 = IDLE_THROTTLE;
// Touchdown latch: tu luc commit, moi motor chi duoc giam (A04/A05). Mixer co
// the day base len khi motor thap cham san; o sat dat dieu do lam drone nhay.
static int touchdownCapM1 = ESC_MAX_US, touchdownCapM2 = ESC_MAX_US;
static int touchdownCapM3 = ESC_MAX_US, touchdownCapM4 = ESC_MAX_US;

// -- Position hold: vi tri trong he truc ngang co dinh tai moc calib ban dau. --
static float positionForwardM = 0.0f, positionRightM = 0.0f;
static float positionIntegralForward = 0.0f, positionIntegralRight = 0.0f;
static float positionPitchDeg = 0.0f, positionRollDeg = 0.0f;
static float attTrimPitchDeg = 0.0f, attTrimRollDeg = 0.0f;   // goc that = goc MPU + trim
#if ATT_TRIM_LEARN_ENABLE
static float attTrimObsForward = 0.0f, attTrimObsRight = 0.0f;
static bool  attTrimObsActive = false;
#endif
// Goc co flow ho tro: van toc flow da loc, accel va goc uoc luong qua 2 tang loc.
static bool  flowAidActive = false;
static float flowAidVelF = 0.0f, flowAidVelR = 0.0f;
static float flowAidAx1 = 0.0f, flowAidAy1 = 0.0f, flowAidAz1 = 1.0f;
static float flowAidAx2 = 0.0f, flowAidAy2 = 0.0f, flowAidAz2 = 1.0f;
static float flowAidEstP1 = 0.0f, flowAidEstR1 = 0.0f, flowAidEstP2 = 0.0f, flowAidEstR2 = 0.0f;
static float flowAidErrPDeg = 0.0f, flowAidErrRDeg = 0.0f;   // goc do - goc uoc luong
static uint32_t flowAidActiveCount = 0;
static float flowAidFaultS = 0.0f, flowAidActiveS = 0.0f;
// Thu dau flow bang tay luc DISARMED (trang OLED).
static float flowTestForwardM = 0.0f, flowTestRightM = 0.0f;
static bool  flowTestLifted = false;
// Thu motor bang tay luc DISARMED (MOTOR_PREVIEW_*). Chi de hien thi.
static bool  motorPreviewLocked = false;
static float motorPreviewStillS = 0.0f;
static float motorPreviewRefForwardM = 0.0f, motorPreviewRefRightM = 0.0f;
static float motorPreviewRefAltM = 0.0f, motorPreviewRefYawDeg = 0.0f;
static float motorPreviewOffForwardM = 0.0f, motorPreviewOffRightM = 0.0f;  // truc than
static float motorPreviewOffAltM = 0.0f, motorPreviewOffYawDeg = 0.0f;
static float motorPreviewTiltPitchDeg = 0.0f, motorPreviewTiltRollDeg = 0.0f;
static int   motorPreviewM1 = IDLE_THROTTLE, motorPreviewM2 = IDLE_THROTTLE;
static int   motorPreviewM3 = IDLE_THROTTLE, motorPreviewM4 = IDLE_THROTTLE;
static int   motorPreviewThrottle = IDLE_THROTTLE;
static bool  flowAidFault = false;   // chot den khi DISARM
static float positionYawReferenceDeg = 0.0f;
static float positionFlowConfirmS = 0.0f;
static float positionFlowLostS = 0.0f;
static float positionUnsafeS = 0.0f;
static bool  positionReferenceInitialized = false, positionHoldActive = false;
static bool  positionHoldFirstLockDone = false;  // true sau lan khoa hold dau tien post-liftoff

// -- Telemetry --
static volatile uint32_t telemSeq = 0;
static TelemPacket       telemShared;
static uint16_t          telemCount = 0;
static TaskHandle_t      telemTaskH = NULL;
static volatile uint32_t telemTxOk = 0, telemTxFail = 0;

#if ENABLE_OLED
  Adafruit_SSD1306 display(128, 64, &I2C_AUX, -1);
  static bool              oledOK = false;
  static TaskHandle_t      oledTaskHandle = NULL;
  static volatile uint32_t oledSeq = 0;
  static OledSnap          oledShared;
#endif

// ============================================================================
// 4. BO LOC THONG THAP (PT1/PT2)
// ============================================================================

static void lpf_init(LowPassFilter *f, float cutoff_hz, LPFOrder order) {
  f->order = order;
  f->tau   = 1.0f / (2.0f * PI * cutoff_hz);
  f->y1 = f->y2 = 0.0f;
}

static void lpf_reset(LowPassFilter *f) { f->y1 = f->y2 = 0.0f; }
static void lpf_preset(LowPassFilter *f, float v) { f->y1 = f->y2 = v; }

// NaN/Inf -> giu gia tri cuoi, khong tra 0 (mot cu giat lenh giua luc bay).
static float lpf_update(LowPassFilter *f, float x, float dt) {
  float last = (f->order == LPF_ORDER_2) ? f->y2 : f->y1;
  if (dt <= 0.0f || isnan(x) || isinf(x)) return last;

  float alpha = constrain(dt / (dt + f->tau), 0.0f, 1.0f);
  f->y1 = alpha * x + (1.0f - alpha) * f->y1;

  if (f->order == LPF_ORDER_2) {
    f->y2 = alpha * f->y1 + (1.0f - alpha) * f->y2;
    if (isnan(f->y2) || isinf(f->y2)) f->y2 = last;
    return f->y2;
  }
  if (isnan(f->y1) || isinf(f->y1)) f->y1 = last;
  return f->y1;
}

// ============================================================================
// 5. PID
// D lay tren measurement; chong bao hoa nhan tin hieu tu mixer qua i_gate.
// ============================================================================

static void pid_init(PIDController *p, float kp, float ki, float kd,
                     float out_limit, float i_limit, float dterm_hz) {
  p->kp = kp; p->ki = ki; p->kd = kd;
  p->out_limit = out_limit;
  p->i_limit   = i_limit;
  p->integral  = 0.0f;
  p->prev_meas = 0.0f;
  p->has_prev  = false;
  p->i_gate    = 1.0f;
  lpf_init(&p->d_lpf, dterm_hz, LPF_ORDER_1);
}

static void pid_reset(PIDController *p) {
  p->integral  = 0.0f;
  p->prev_meas = 0.0f;
  p->has_prev  = false;
  lpf_reset(&p->d_lpf);
}

// mixSat = mixer da cat lenh cua truc nay o chu ky truoc.
static float pid_compute(PIDController *p, float setpoint, float meas, float dt, bool mixSat) {
  if (dt <= 0.0f) return 0.0f;
  if (!isfinite(meas) || !isfinite(setpoint)) { pid_reset(p); return 0.0f; }

  float error  = setpoint - meas;
  float p_term = p->kp * error;

  float d_term = 0.0f;
  if (p->kd != 0.0f) {
    if (p->has_prev)
      d_term = -p->kd * lpf_update(&p->d_lpf, (meas - p->prev_meas) / dt, dt);
    p->prev_meas = meas;
    p->has_prev  = true;
  }

  // Chong bao hoa hai nguon: gioi han cua chinh PID, va co bao hoa tu mixer.
  float pre_out = p_term + p->ki * p->integral + d_term;
  bool sat_hi = (pre_out >  p->out_limit);
  bool sat_lo = (pre_out < -p->out_limit);
  bool own_ok = (!sat_hi && !sat_lo) || (sat_hi && error < 0.0f) || (sat_lo && error > 0.0f);

  // Mixer khong cho biet chieu bao hoa, nen chi cho khau I CO NHO LAI.
  bool mix_ok = !mixSat || (p->integral > 0.0f && error < 0.0f)
                        || (p->integral < 0.0f && error > 0.0f);

  if (own_ok && mix_ok && p->i_gate > 0.0f)
    p->integral = constrain(p->integral + error * dt * p->i_gate, -p->i_limit, p->i_limit);

  float out = p_term + p->ki * p->integral + d_term;
  if (isnan(out) || isinf(out)) { pid_reset(p); return 0.0f; }
  return constrain(out, -p->out_limit, p->out_limit);
}

static inline float soft_deadband(float e, float w) {
  if (w <= 0.0f) return e;
  float e2 = e * e, w2 = w * w;
  return e * (e2 / (e2 + w2));
}

static inline float wrap180(float a) {
  if (!isfinite(a)) return 0.0f;
  if (fabsf(a) <= 180.0f) return a;
  a = fmodf(a + 180.0f, 360.0f);
  if (a < 0.0f) a += 360.0f;
  return a - 180.0f;
}

// ============================================================================
// 6. VONG GOC: sqrt_controller
// Tuyen tinh khi sai so nho, chuyen sang can bac hai khi sai so lon, de toc do
// yeu cau luon phanh kip trong gioi han gia toc goc accel_max.
// ============================================================================

static float sqrt_controller(float error, float p, float accel_max, float dt) {
  float rate;
  if (accel_max <= 0.0f) {
    rate = error * p;
  } else if (p <= 0.0f) {
    rate = (error > 0.0f) ?  sqrtf(2.0f * accel_max * error)
         : (error < 0.0f) ? -sqrtf(2.0f * accel_max * -error) : 0.0f;
  } else {
    float lin = accel_max / (p * p);
    if (error > lin)       rate =  sqrtf(2.0f * accel_max * (error - lin * 0.5f));
    else if (error < -lin) rate = -sqrtf(2.0f * accel_max * (-error - lin * 0.5f));
    else                   rate = error * p;
  }
  if (dt > 0.0f) rate = constrain(rate, -fabsf(error) / dt, fabsf(error) / dt);
  return isfinite(rate) ? rate : 0.0f;
}

static void cascaded_init(CascadedAxis *c, float angle_kp,
                          float rate_kp, float rate_ki, float rate_kd) {
  c->angle_kp = angle_kp;
  pid_init(&c->rate, rate_kp, rate_ki, rate_kd,
           RATE_OUT_LIMIT, RATE_I_LIMIT_PR, DTERM_LPF_HZ);
  lpf_init(&c->sp_lpf, SETPOINT_LPF_HZ, LPF_ORDER_1);
}

static void cascaded_reset(CascadedAxis *c) {
  pid_reset(&c->rate);
  lpf_reset(&c->sp_lpf);
}

static float cascaded_compute(CascadedAxis *c, float angle_sp, float angle_meas,
                              float rate_meas, float dt, bool mixSat, float iGate) {
  float sp        = lpf_update(&c->sp_lpf, angle_sp, dt);
  float angle_err = soft_deadband(sp - angle_meas, ANGLE_DEADBAND);

  float desired_rate = sqrt_controller(angle_err, c->angle_kp, ANGLE_ACCEL_MAX, dt);
  desired_rate = constrain(desired_rate, -MAX_RATE, MAX_RATE);

  // Sai so goc cang lon cang it tich luy khau I.
  float relax = 1.0f - constrain(fabsf(desired_rate) / ITERM_RELAX_RATE, 0.0f, 1.0f);
  c->rate.i_gate = iGate * relax;

  return pid_compute(&c->rate, desired_rate, rate_meas, dt, mixSat);
}

// ============================================================================
// 7. MADGWICK AHRS
// ============================================================================

static void madgwick_init(Madgwick *m, float beta, float zeta) {
  m->q0 = 1.0f; m->q1 = m->q2 = m->q3 = 0.0f;
  m->beta = beta;
  m->zeta = zeta;
  m->bx = m->by = m->bz = 0.0f;
}

static void madgwick_update(Madgwick *m, float gx, float gy, float gz,
                            float ax, float ay, float az,
                            float w, float wBias, float dt) {
  float q0 = m->q0, q1 = m->q1, q2 = m->q2, q3 = m->q3;
  gx -= m->bx; gy -= m->by; gz -= m->bz;

  float s0 = 0, s1 = 0, s2 = 0, s3 = 0;
  bool  haveGrad = false;

  if (w > 0.0f) {
    float anorm = sqrtf(ax * ax + ay * ay + az * az);
    if (anorm > 1e-6f) {
      float r = 1.0f / anorm;
      ax *= r; ay *= r; az *= r;

      float f1 = 2.0f * (q1 * q3 - q0 * q2) - ax;
      float f2 = 2.0f * (q0 * q1 + q2 * q3) - ay;
      float f3 = 2.0f * (0.5f - q1 * q1 - q2 * q2) - az;

      s0 = -2.0f * q2 * f1 + 2.0f * q1 * f2;
      s1 =  2.0f * q3 * f1 + 2.0f * q0 * f2 - 4.0f * q1 * f3;
      s2 = -2.0f * q0 * f1 + 2.0f * q3 * f2 - 4.0f * q2 * f3;
      s3 =  2.0f * q1 * f1 + 2.0f * q2 * f2;

      float snorm = sqrtf(s0 * s0 + s1 * s1 + s2 * s2 + s3 * s3);
      if (snorm > 1e-6f) {
        r = 1.0f / snorm;
        s0 *= r; s1 *= r; s2 *= r; s3 *= r;
        haveGrad = true;
      }
    }
  }

  float beta = m->beta * w;
  float zeta = m->zeta * w * wBias;

  // Doi gradient ve sai so goc roi tich luy thanh bias gyro.
  if (haveGrad && zeta > 0.0f) {
    float ex = 2.0f * (q0 * s1 - q1 * s0 - q2 * s3 + q3 * s2);
    float ey = 2.0f * (q0 * s2 + q1 * s3 - q2 * s0 - q3 * s1);
    float ez = 2.0f * (q0 * s3 - q1 * s2 + q2 * s1 - q3 * s0);
    m->bx += zeta * ex * dt;
    m->by += zeta * ey * dt;
    m->bz += zeta * ez * dt;
    gx -= zeta * ex * dt;
    gy -= zeta * ey * dt;
    gz -= zeta * ez * dt;
  }

  float qDot1 = 0.5f * (-q1 * gx - q2 * gy - q3 * gz);
  float qDot2 = 0.5f * ( q0 * gx + q2 * gz - q3 * gy);
  float qDot3 = 0.5f * ( q0 * gy - q1 * gz + q3 * gx);
  float qDot4 = 0.5f * ( q0 * gz + q1 * gy - q2 * gx);

  if (haveGrad) {
    qDot1 -= beta * s0; qDot2 -= beta * s1;
    qDot3 -= beta * s2; qDot4 -= beta * s3;
  }

  q0 += qDot1 * dt; q1 += qDot2 * dt; q2 += qDot3 * dt; q3 += qDot4 * dt;

  float qnorm = sqrtf(q0 * q0 + q1 * q1 + q2 * q2 + q3 * q3);
  if (!isfinite(qnorm) || qnorm < 1e-6f) { madgwick_init(m, m->beta, m->zeta); return; }
  float r = 1.0f / qnorm;
  m->q0 = q0 * r; m->q1 = q1 * r; m->q2 = q2 * r; m->q3 = q3 * r;
}

static void madgwick_gravity(const Madgwick *m, float *gx, float *gy, float *gz) {
  *gx = 2.0f * (m->q1 * m->q3 - m->q0 * m->q2);
  *gy = 2.0f * (m->q0 * m->q1 + m->q2 * m->q3);
  *gz = m->q0 * m->q0 - m->q1 * m->q1 - m->q2 * m->q2 + m->q3 * m->q3;
}

// ============================================================================
// 8. IMU
// ============================================================================

#define MPU_REG_SMPLRT_DIV   0x19
#define MPU_REG_CONFIG       0x1A
#define MPU_REG_GYRO_CONFIG  0x1B
#define MPU_REG_ACCEL_CONFIG 0x1C
#define MPU_REG_ACCEL_XOUT   0x3B
#define MPU_REG_INT_PIN_CFG  0x37
#define MPU_REG_INT_ENABLE   0x38
#define MPU_REG_PWR_MGMT_1   0x6B
#define MPU_REG_WHO_AM_I     0x75

static const float ACCEL_SCALE = 4096.0f;   // LSB/g   @ +/-8g
static const float GYRO_SCALE  = 65.5f;     // LSB/dps @ +/-500 do/s

static bool mpuWrite(uint8_t reg, uint8_t val) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(reg);
  Wire.write(val);
  return Wire.endTransmission() == 0;
}

static bool mpuRead(uint8_t reg, uint8_t *val) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)MPU_ADDR, (uint8_t)1, (bool)true) != 1) return false;
  *val = Wire.read();
  return true;
}

// Doc het 14 byte vao dem TRUOC khi ghep (C++ khong dinh trinh tu hai ve cua '|').
static bool mpuReadRaw(ImuSample *s) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(MPU_REG_ACCEL_XOUT);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)MPU_ADDR, (uint8_t)14, (bool)true) != 14) return false;
  if (Wire.available() < 14) return false;

  uint8_t b[14];
  for (int i = 0; i < 14; i++) b[i] = (uint8_t)Wire.read();

  int16_t rax = (int16_t)(((uint16_t)b[0]  << 8) | b[1]);
  int16_t ray = (int16_t)(((uint16_t)b[2]  << 8) | b[3]);
  int16_t raz = (int16_t)(((uint16_t)b[4]  << 8) | b[5]);
  int16_t rgx = (int16_t)(((uint16_t)b[8]  << 8) | b[9]);
  int16_t rgy = (int16_t)(((uint16_t)b[10] << 8) | b[11]);
  int16_t rgz = (int16_t)(((uint16_t)b[12] << 8) | b[13]);

  s->ax = rax / ACCEL_SCALE;  s->ay = ray / ACCEL_SCALE;  s->az = raz / ACCEL_SCALE;
  s->gx = rgx / GYRO_SCALE;   s->gy = rgy / GYRO_SCALE;   s->gz = rgz / GYRO_SCALE;

  s->clipped = (abs(rax) >= CLIP_LSB || abs(ray) >= CLIP_LSB || abs(raz) >= CLIP_LSB ||
                abs(rgx) >= CLIP_LSB || abs(rgy) >= CLIP_LSB || abs(rgz) >= CLIP_LSB);
  return true;
}

static void accumReset(ImuAccum *a) {
  a->ax = a->ay = a->az = a->gx = a->gy = a->gz = 0.0f;
  a->n = a->clip = 0;
}

static void accumAdd(ImuAccum *a, const ImuSample *s) {
  a->ax += s->ax; a->ay += s->ay; a->az += s->az;
  a->gx += s->gx; a->gy += s->gy; a->gz += s->gz;
  a->n++;
  if (s->clipped) a->clip++;
}

static bool accumMean(const ImuAccum *a, ImuSample *out) {
  if (a->n <= 0) return false;
  float r = 1.0f / (float)a->n;
  out->ax = a->ax * r; out->ay = a->ay * r; out->az = a->az * r;
  out->gx = a->gx * r; out->gy = a->gy * r; out->gz = a->gz * r;
  out->clipped = (a->clip > 0);
  return true;
}

// Doc lai thanh ghi de kiem chung cau hinh da vao chip that su.
static bool mpuInit() {
  uint8_t who = 0;
  if (!mpuRead(MPU_REG_WHO_AM_I, &who)) return false;
  if (who != 0x68 && who != 0x69 && who != 0x70 && who != 0x71 && who != 0x73) return false;

  if (!mpuWrite(MPU_REG_PWR_MGMT_1, 0x01)) return false;   // clock = gyro X PLL
  delay(50);
  if (!mpuWrite(MPU_REG_CONFIG,       0x03)) return false; // DLPF 44Hz
  if (!mpuWrite(MPU_REG_GYRO_CONFIG,  0x08)) return false; // +/-500 do/s
  if (!mpuWrite(MPU_REG_ACCEL_CONFIG, 0x10)) return false; // +/-8g: rung dinh khi bay khong bao hoa
  if (!mpuWrite(MPU_REG_SMPLRT_DIV,   0x00)) return false; // 1kHz
  delay(50);

  uint8_t rCfg = 0, rGyro = 0, rAcc = 0, rDiv = 0;
  const bool readbackOk = mpuRead(MPU_REG_CONFIG, &rCfg) &&
                          mpuRead(MPU_REG_GYRO_CONFIG, &rGyro) &&
                          mpuRead(MPU_REG_ACCEL_CONFIG, &rAcc) &&
                          mpuRead(MPU_REG_SMPLRT_DIV, &rDiv);
  if (!readbackOk) {
    Serial.println("[MPU] LOI: khong doc lai duoc cau hinh!");
    return false;
  }
  Serial.printf("[MPU] WHO=0x%X DLPF=0x%X GYRO=0x%X ACCEL=0x%X DIV=0x%X\n",
                who, rCfg, rGyro, rAcc, rDiv);
  if (rCfg != 0x03 || rGyro != 0x08 || rAcc != 0x10 || rDiv != 0x00) {
    Serial.println("[MPU] LOI: cau hinh doc lai khac gia tri da ghi!");
    return false;
  }
  return true;
}

// Chan INT: muc cao khi tich cuc, push-pull, xung 50 us (khong latch), chi bat
// ngat DATA_RDY. Moi lan MPU co mau moi (1 kHz) chan INT len cao 50 us.
static bool mpuEnableDrdy() {
  if (!mpuWrite(MPU_REG_INT_PIN_CFG, 0x00)) return false;
  if (!mpuWrite(MPU_REG_INT_ENABLE, 0x01)) return false;
  uint8_t pinCfg = 0xFF, en = 0;
  return mpuRead(MPU_REG_INT_PIN_CFG, &pinCfg) && mpuRead(MPU_REG_INT_ENABLE, &en) &&
         pinCfg == 0x00 && en == 0x01;
}

#if IMU_DRDY_ENABLE
static void IRAM_ATTR mpuDrdyIsr() {
  imuDrdyIsrCount = imuDrdyIsrCount + 1;
  BaseType_t woken = pdFALSE;
  if (loopTaskH) vTaskNotifyGiveFromISR(loopTaskH, &woken);
  if (woken) portYIELD_FROM_ISR();
}

// Goi o cuoi setup() (task loop). Bat ngat roi dem xung trong 50 ms: MPU 1 kHz
// phai cho khoang 50 xung. It hon 40 thi coi nhu chan INT khong noi.
static bool imuDrdyBegin() {
  loopTaskH = xTaskGetCurrentTaskHandle();
  if (!mpuEnableDrdy()) {
    Serial.println("[IMU] CANH BAO: khong ghi duoc thanh ghi INT cua MPU6050.");
    return false;
  }
  pinMode(MPU_INT_PIN, INPUT_PULLDOWN);
  attachInterrupt(digitalPinToInterrupt(MPU_INT_PIN), mpuDrdyIsr, RISING);
  const uint32_t c0 = imuDrdyIsrCount;
  delay(50);
  const uint32_t pulses = imuDrdyIsrCount - c0;
  if (pulses < 40) {
    detachInterrupt(digitalPinToInterrupt(MPU_INT_PIN));
    Serial.printf("[IMU] CANH BAO: chi thay %lu xung INT tren GPIO%d trong 50 ms; "
                  "doc IMU theo micros().\n", (unsigned long)pulses, MPU_INT_PIN);
    return false;
  }
  ulTaskNotifyTake(pdTRUE, 0);   // bo cac xung da dem trong luc cho
  Serial.printf("[IMU] Doc theo xung INT GPIO%d: %lu xung/50 ms.\n", MPU_INT_PIN,
                (unsigned long)pulses);
  return true;
}
#endif

// ============================================================================
// 9. HIEU CHUAN - lay trung binh theo LO va cho hai lo lien tiep HOI TU
// Trung binh N mau co dinh van "thanh cong" khi drone dang troi cham; so hai lo
// lien tiep bat duoc dung ca do.
// ============================================================================

static bool calSampleBatch(int n, double *sg, double *sa, int *clip) {
  ImuSample s;
  int got = 0;
  sg[0] = sg[1] = sg[2] = sa[0] = sa[1] = sa[2] = 0.0;
  *clip = 0;
  for (int i = 0; i < n * 3 && got < n; i++) {
    if (mpuReadRaw(&s)) {
      sg[0] += s.gx; sg[1] += s.gy; sg[2] += s.gz;
      sa[0] += s.ax; sa[1] += s.ay; sa[2] += s.az;
      if (s.clipped) (*clip)++;
      got++;
    }
    delay(3);
  }
  if (got < n / 2) return false;
  for (int k = 0; k < 3; k++) { sg[k] /= got; sa[k] /= got; }
  return true;
}

static bool calibrateImu() {
  Serial.println("[CAL] Dat drone nam ngang, giu yen...");
#if ENABLE_OLED
  if (oledOK) {
    if (auxI2cMutex) xSemaphoreTake(auxI2cMutex, portMAX_DELAY);
    display.clearDisplay(); display.setCursor(0, 0);
    display.println("HIEU CHUAN");
    display.println("DAT MAT PHANG NGANG");
    display.println("GIU YEN!");
    display.display();
    if (auxI2cMutex) xSemaphoreGive(auxI2cMutex);
  }
#endif

  double g[3], a[3], gPrev[3] = {0, 0, 0}, aPrev[3] = {0, 0, 0};
  bool   havePrev = false;
  int    clip = 0, batch = 0;
  bool   converged = false;

  while (batch < CAL_MAX_BATCH && !converged) {
    if (!calSampleBatch(CAL_BATCH, g, a, &clip)) {
      Serial.println("[CAL] THAT BAI: doc cam bien loi.");
      return false;
    }
    if (clip > 0) {
      Serial.printf("[CAL] THAT BAI: %d mau bao hoa. Kiem tra day/nguon MPU.\n", clip);
      return false;
    }
    batch++;

    if (havePrev) {
      // Accel doi trong luc lay lo -> co nguoi dong vao, bo lo nay.
      double da = fabs(a[0] - aPrev[0]) + fabs(a[1] - aPrev[1]) + fabs(a[2] - aPrev[2]);
      double dg = fmax(fabs(g[0] - gPrev[0]), fmax(fabs(g[1] - gPrev[1]), fabs(g[2] - gPrev[2])));
      if (da < CAL_ACC_MOVE_G && dg < CAL_CONVERGE_DPS) converged = true;
      else Serial.printf("[CAL] lo %d: lech gyro %.3f do/s, accel %.4f g - chua hoi tu\n",
                         batch, dg, da);
    }
    for (int k = 0; k < 3; k++) { gPrev[k] = g[k]; aPrev[k] = a[k]; }
    havePrev = true;
  }

  if (!converged) {
    Serial.println("[CAL] THAT BAI: khong hoi tu - drone khong dung yen. Giu yen roi RESET.");
    return false;
  }

  gyroBiasX = (float)g[0]; gyroBiasY = (float)g[1]; gyroBiasZ = (float)g[2];

  float axm = (float)a[0], aym = (float)a[1], azm = (float)a[2];
  float anorm = sqrtf(axm * axm + aym * aym + azm * azm);
  if (anorm < 0.5f || anorm > 1.5f) {
    Serial.printf("[CAL] THAT BAI: |accel| = %.3f g - accel hong hoac drone dang rung.\n", anorm);
    return false;
  }
  accMagRef = anorm;

  // Snap quaternion ve tu the hien tai bang beta giam dan.
  madgwick_init(&ahrs, 2.0f, 0.0f);
  for (int i = 0; i < 400; i++) {
    ahrs.beta = 2.0f * expf(-4.0f * (float)i / 400.0f);
    madgwick_update(&ahrs, 0, 0, 0, axm, aym, azm, 1.0f, 0.0f, 0.004f);
  }
  ahrs.beta = MADGWICK_BETA;
  ahrs.zeta = MADGWICK_ZETA;

  float gvx = axm / anorm, gvy = aym / anorm, gvz = azm / anorm;
#if MPU_MOUNT_Y_FORWARD
  pitchOffset = atan2f( gvy, sqrtf(gvx * gvx + gvz * gvz)) * RAD_TO_DEG;
  rollOffset  = atan2f(-gvx, gvz) * RAD_TO_DEG;
#else
  pitchOffset = atan2f( gvx, sqrtf(gvy * gvy + gvz * gvz)) * RAD_TO_DEG;
  rollOffset  = atan2f( gvy, gvz) * RAD_TO_DEG;
#endif

  Serial.printf("[CAL] Hoi tu sau %d lo | bias do/s X:%.3f Y:%.3f Z:%.3f\n",
                batch, gyroBiasX, gyroBiasY, gyroBiasZ);
  Serial.printf("[CAL] Level offset P:%.2f R:%.2f | |a| ref:%.4f\n",
                pitchOffset, rollOffset, accMagRef);

  if (fabsf(pitchOffset) > LEVEL_OFFSET_MAX || fabsf(rollOffset) > LEVEL_OFFSET_MAX)
    Serial.println("[CAL] CANH BAO: offset LEVEL qua lon => SE KHONG TU ARM.");
  if (fabsf(gyroBiasX) > 20.0f || fabsf(gyroBiasY) > 20.0f || fabsf(gyroBiasZ) > 20.0f)
    Serial.println("[CAL] CANH BAO: bias gyro > 20 do/s.");

  pitch = roll = yawHeading = 0.0f;
  lpf_reset(&lpfPitchRate); lpf_reset(&lpfRollRate); lpf_reset(&lpfYawRate);
  lpf_preset(&lpfAccX, axm); lpf_preset(&lpfAccY, aym); lpf_preset(&lpfAccZ, azm);
  accumReset(&imuAcc);
  imuCalibrated = true;
  Serial.println("[CAL] Xong.");
  return true;
}

// ============================================================================
// 10. CAO DO: MTF01P (chinh) + BMP388 (du phong ngan han)
// ============================================================================

static uint16_t crc16Ccitt(const uint8_t *data, size_t length) {
  uint16_t crc = 0xFFFF;
  for (size_t i = 0; i < length; i++) {
    crc ^= (uint16_t)data[i] << 8;
    for (uint8_t bit = 0; bit < 8; bit++)
      crc = (crc & 0x8000) ? (uint16_t)((crc << 1) ^ 0x1021) : (uint16_t)(crc << 1);
  }
  return crc;
}

static inline uint32_t readLe32(const uint8_t *p) {
  return (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
         ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

static inline int16_t readLe16s(const uint8_t *p) {
  return (int16_t)((uint16_t)p[0] | ((uint16_t)p[1] << 8));
}

// ---------------------------------------------------------------------------
// BMP388/BMP390: driver thanh ghi, che do NORMAL, giong AP_Baro_BMP388 cua
// ArduPilot. Cam bien tu do 50 Hz; moi lan doc la mot burst 7 byte STATUS+DATA
// (khoang 0.3 ms o 400 kHz). Thu vien Adafruit cu chay FORCED: moi lan doc ghi
// lai cau hinh (khoang 8 giao dich I2C), co the cho ban 5 ms, va tra ve ket qua
// cua lan do truoc. Thoi gian do x8/x1 = 234+392+8*2000+313+2000 = 18.9 ms,
// nho hon chu ky 20 ms cua ODR 50 Hz (dieu kien hop le cua Bosch).
// Cong thuc bu da so voi bmp3.c cua Bosch tren 200000 bo so ngau nhien.
// ---------------------------------------------------------------------------
#define BMP_REG_CHIP_ID   0x00
#define BMP_REG_ERR       0x02
#define BMP_REG_STATUS    0x03
#define BMP_REG_PWR_CTRL  0x1B
#define BMP_REG_OSR       0x1C
#define BMP_REG_ODR       0x1D
#define BMP_REG_CONFIG    0x1F
#define BMP_REG_CALIB     0x31
#define BMP_REG_CMD       0x7E
#define BMP_CMD_RESET     0xB6
#define BMP_OSR_P8_T1     0x03          // ap suat x8, nhiet do x1
#define BMP_ODR_50HZ      0x02
#define BMP_IIR_COEF_7    (0x03 << 1)
#define BMP_PWR_NORMAL    0x33          // press_en | temp_en | mode normal
#define BMP_STATUS_DRDY_P 0x20
#define BMP_ERR_MASK      0x05          // fatal_err | conf_err

static Bmp3Calib bmpCal;

// He so NVM 0x31..0x45 (21 byte), quy doi theo datasheet BMP388 muc 9.1.
static void bmp3ParseCalib(const uint8_t *r, Bmp3Calib *c) {
  c->t1  = (double)(uint16_t)(r[0]  | (r[1]  << 8)) * 256.0;                    // / 2^-8
  c->t2  = (double)(uint16_t)(r[2]  | (r[3]  << 8)) / 1073741824.0;             // / 2^30
  c->t3  = (double)(int8_t)r[4] / 281474976710656.0;                            // / 2^48
  c->p1  = ((double)(int16_t)(r[5] | (r[6] << 8)) - 16384.0) / 1048576.0;       // / 2^20
  c->p2  = ((double)(int16_t)(r[7] | (r[8] << 8)) - 16384.0) / 536870912.0;     // / 2^29
  c->p3  = (double)(int8_t)r[9]  / 4294967296.0;                                // / 2^32
  c->p4  = (double)(int8_t)r[10] / 137438953472.0;                              // / 2^37
  c->p5  = (double)(uint16_t)(r[11] | (r[12] << 8)) * 8.0;                      // / 2^-3
  c->p6  = (double)(uint16_t)(r[13] | (r[14] << 8)) / 64.0;                     // / 2^6
  c->p7  = (double)(int8_t)r[15] / 256.0;                                       // / 2^8
  c->p8  = (double)(int8_t)r[16] / 32768.0;                                     // / 2^15
  c->p9  = (double)(int16_t)(r[17] | (r[18] << 8)) / 281474976710656.0;         // / 2^48
  c->p10 = (double)(int8_t)r[19] / 281474976710656.0;                           // / 2^48
  c->p11 = (double)(int8_t)r[20] / 36893488147419103232.0;                      // / 2^65
}

// Cong thuc bu nhiet va ap suat cua Bosch, ban so thuc. Tra ve Pa.
static double bmp3Compensate(const Bmp3Calib *c, uint32_t rawP, uint32_t rawT) {
  const double d = (double)rawT - c->t1;
  const double t = d * c->t2 + d * d * c->t3;
  const double t2 = t * t, t3 = t2 * t;
  const double p = (double)rawP, pp = p * p;
  const double out1 = c->p5 + c->p6 * t + c->p7 * t2 + c->p8 * t3;
  const double out2 = p * (c->p1 + c->p2 * t + c->p3 * t2 + c->p4 * t3);
  return out1 + out2 + pp * (c->p9 + c->p10 * t) + pp * p * c->p11;
}

static bool bmpWriteReg(uint8_t reg, uint8_t val) {
  I2C_AUX.beginTransmission(bmpAddress);
  I2C_AUX.write(reg);
  I2C_AUX.write(val);
  return I2C_AUX.endTransmission() == 0;
}

static bool bmpReadRegs(uint8_t reg, uint8_t *buf, uint8_t n) {
  I2C_AUX.beginTransmission(bmpAddress);
  I2C_AUX.write(reg);
  if (I2C_AUX.endTransmission(false) != 0) return false;
  if (I2C_AUX.requestFrom(bmpAddress, n) != n) return false;
  for (uint8_t i = 0; i < n; i++) buf[i] = (uint8_t)I2C_AUX.read();
  return true;
}

// Mot burst tu STATUS (0x03) toi DATA_5 (0x09). Co drdy_press tu xoa khi doc
// thanh ghi du lieu, nen *fresh chi dung mot lan cho moi mau.
static bool bmpReadSample(float *pressurePa, bool *fresh) {
  uint8_t b[7];
  *fresh = false;
  if (!bmpReadRegs(BMP_REG_STATUS, b, sizeof(b))) return false;
  if (!(b[0] & BMP_STATUS_DRDY_P)) return true;
  const uint32_t rawP = (uint32_t)b[1] | ((uint32_t)b[2] << 8) | ((uint32_t)b[3] << 16);
  const uint32_t rawT = (uint32_t)b[4] | ((uint32_t)b[5] << 8) | ((uint32_t)b[6] << 16);
  *pressurePa = (float)bmp3Compensate(&bmpCal, rawP, rawT);
  *fresh = true;
  return true;
}

typedef struct {
  uint32_t sensorMs;
  uint32_t distanceMm;
  uint32_t receivedUs;
  uint8_t sequence;
  uint8_t strength;
  uint8_t status;
  int16_t flowVelX;
  int16_t flowVelY;
  uint8_t flowQuality;
  uint8_t flowStatus;
} MtfRangeFrame;

class MtfParser {
  enum State : uint8_t { HEAD, DEV, SYS, MSG, SEQ, LEN, PAYLOAD, CHECKSUM } state = HEAD;
  uint8_t payload[64] = {};
  uint8_t index = 0, message = 0, sequence = 0, length = 0, sum = 0;
  uint32_t lastByteUs = 0, lastSensorMs = 0;
  bool haveSensorTime = false;

public:
  uint32_t good = 0, badCrc = 0, stale = 0;

  void resetFrame() { state = HEAD; index = 0; sum = 0; }

  bool push(uint8_t b, uint32_t nowUs, MtfRangeFrame *out) {
    if (state != HEAD && (uint32_t)(nowUs - lastByteUs) > 20000UL) resetFrame();
    lastByteUs = nowUs;
    switch (state) {
      case HEAD:
        if (b == 0xEF) { sum = b; state = DEV; }
        break;
      case DEV: sum += b; state = SYS; break;
      case SYS: sum += b; state = MSG; break;
      case MSG: message = b; sum += b; state = SEQ; break;
      case SEQ: sequence = b; sum += b; state = LEN; break;
      case LEN:
        length = b; sum += b; index = 0;
        if (length > sizeof(payload)) resetFrame();
        else state = length ? PAYLOAD : CHECKSUM;
        break;
      case PAYLOAD:
        payload[index++] = b; sum += b;
        if (index >= length) state = CHECKSUM;
        break;
      case CHECKSUM: {
        const bool crcOk = (b == sum);
        const uint8_t msg = message, seq = sequence, len = length;
        resetFrame();
        if (!crcOk) { badCrc++; return false; }
        if (msg != 0x51 || len != 20) return false;

        const uint32_t sensorMs = readLe32(payload);
        bool fresh = !haveSensorTime || sensorMs > lastSensorMs;
        if (!fresh && lastSensorMs > sensorMs && lastSensorMs - sensorMs >= 5000UL)
          fresh = true; // MTF vua reboot: cho timeline moi khoi dong.
        if (!fresh) { stale++; return false; }
        haveSensorTime = true;
        lastSensorMs = sensorMs;

        out->sensorMs = sensorMs;
        out->distanceMm = readLe32(payload + 4);
        out->receivedUs = nowUs;
        out->sequence = seq;
        out->strength = payload[8];
        out->status = payload[10];
        // Payload 0x51: flow signed tai byte 12..15, quality/status tai 16..17.
        out->flowVelX = readLe16s(payload + 12);
        out->flowVelY = readLe16s(payload + 14);
        out->flowQuality = payload[16];
        out->flowStatus = payload[17];
        good++;
        return true;
      }
    }
    return false;
  }
};

typedef struct {
  float values[5];
  uint8_t count, next;
  float push(float x) {
    values[next] = x; next = (next + 1) % 5; if (count < 5) count++;
    float a[5];
    for (uint8_t i = 0; i < count; i++) a[i] = values[i];
    for (uint8_t i = 1; i < count; i++) {
      const float key = a[i]; int j = i - 1;
      while (j >= 0 && a[j] > key) { a[j + 1] = a[j]; j--; }
      a[j + 1] = key;
    }
    return a[count / 2];
  }
  void reset() { memset(values, 0, sizeof(values)); count = next = 0; }
} Median5;

class AltitudeEstimator {
  MtfParser parser;
  Median5 rangeMedian;
  float rangeEma = 0.0f, rangeVelocity = 0.0f, lastRangeMm = 0.0f;
  float rangeHistory[RANGE_VELOCITY_SAMPLES] = {};
  uint32_t rangeTime[RANGE_VELOCITY_SAMPLES] = {};
  uint8_t rangeCount = 0, rangeNext = 0, stepCount = 0;
  float stepCandidateMm = 0.0f;
  uint32_t lastRangeUs = 0, lastRangeSensorMs = 0;
  uint32_t lastBmpAttemptMs = 0, lastBmpGoodMs = 0;
  uint32_t lastCalRangeUs = 0, lastCalBmpMs = 0;

  // Flow duoc doi sang m/s theo height cua chinh sample truoc khi loc. Nhu vay
  // state median/EMA cung mot don vi vat ly khi drone thay doi cao do.
  Median5 flowMedianX, flowMedianY;
  float flowEmaX = 0.0f, flowEmaY = 0.0f;
  float flowBiasX = 0.0f, flowBiasY = 0.0f;
  float flowNoiseX = 0.0f, flowNoiseY = 0.0f;
  float flowForwardMps = 0.0f, flowRightMps = 0.0f;
  uint32_t lastFlowUs = 0, lastFlowSensorMs = 0;
  uint8_t flowQuality = 0;
  bool flowValid = false, flowFilterInitialized = false;
  bool flowQualityLocked = false;

  // Lich su rate pitch/roll (do/s) lay mau moi lan poll (~1 ms) de tra cuu
  // rate tai thoi diem anh flow duoc chup (tre FLOW_GYRO_DELAY_MS).
  static const uint8_t RATE_HIST_N = 160;
  uint32_t rateHistUs[RATE_HIST_N] = {};
  float rateHistPitch[RATE_HIST_N] = {}, rateHistRoll[RATE_HIST_N] = {};
  float rateHistYaw[RATE_HIST_N] = {};
  uint8_t rateHistNext = 0, rateHistCount = 0;

  // FLOWCAL: hoi quy flow_do theo rate_tre*h cho nhieu do tre, chi khi DISARMED.
  static const uint8_t FLOW_CAL_DELAYS = 6;   // 0,20,...,100 ms
  struct FlowCalAxis {
    uint32_t n; double sx, sy, sxx, sxy, syy;
    void add(double x, double y) { n++; sx += x; sy += y; sxx += x * x; sxy += x * y; syy += y * y; }
  };
  FlowCalAxis flowCalFwd[FLOW_CAL_DELAYS] = {}, flowCalRight[FLOW_CAL_DELAYS] = {};
  uint32_t flowCalWindowStartMs = 0;

  // Khoi phuc UART MTF khi khong co byte nao qua MTF_UART_RECOVERY_MS.
  uint32_t lastMtfByteMs = 0, lastUartRecoveryMs = 0, uartRestarts = 0;

  float pressurePa = 0.0f, pressureZeroPa = 0.0f;
  float baroEma = 0.0f, baroVelocity = 0.0f, baroOffset = 0.0f;
  float baroHistory[12] = {};
  uint32_t baroTime[12] = {};
  uint8_t baroCount = 0, baroNext = 0;

  // Observer hop nhat: tich phan Vz de noi giua cac sample, sau do sua cham ve
  // cao do do duoc. Nho vay mat/phuc hoi mot sensor khong tao buoc nhay output.
  float fusedAltitude = 0.0f, fusedVelocity = 0.0f;
  uint32_t lastFusionUs = 0, fusionRangeSeenUs = 0, fusionBaroSeenMs = 0;
  uint32_t lastBaroAlignMs = 0;
  uint8_t fusionSource = ALT_SOURCE_NONE;
  bool fusionInitialized = false, baroAligned = false;

  uint32_t calStartMs = 0;
  double calRangeSum = 0.0, calRangeSq = 0.0, calPressureSum = 0.0;
  uint32_t calRangeN = 0, calPressureN = 0;
  double calFlowSumX = 0.0, calFlowSumY = 0.0;
  double calFlowSqX = 0.0, calFlowSqY = 0.0;
  uint32_t calFlowN = 0;
  float groundRangeM = 0.0f;
  bool calibrated = false;
  uint8_t rangeStrength = 0;

  // Chan doan do task nay so huu (chi ghi tren core 0). Counter tang dan tu
  // luc boot. Cac gia tri max tinh trong cua so 1 s, snapshot dang max cua cua
  // so vua xong; nho vay mot su kien luc boot khong ghim telemetry o 65535.
  uint32_t diagWindowStartMs = 0;
  uint32_t diagMtfWindowFrames = 0, diagBmpWindowSamples = 0;
  uint32_t diagLastMtfSensorMs = 0, diagLastPollUs = 0;
  uint32_t diagMtfGapMaxUs = 0, diagBmpReadMaxUs = 0;
  uint32_t diagAuxWaitMaxUs = 0, diagAltitudeGapMaxUs = 0;
  uint32_t diagUartBacklogMax = 0, diagBmpReadFail = 0, diagAuxLockMiss = 0;
  uint16_t diagMtfRateHz10 = 0, diagBmpRateHz10 = 0;
  uint16_t pubMtfGapMaxUs = 0, pubBmpReadMaxUs = 0, pubAuxWaitMaxUs = 0;
  uint16_t pubAltitudeGapMaxUs = 0, pubUartBacklogMax = 0;
  uint32_t lastBiasTrackSensorMs = 0;

  static uint16_t saturate16(uint32_t value) {
    return value > 65535UL ? (uint16_t)65535 : (uint16_t)value;
  }

  void noteMtfFrame(uint32_t sensorMs) {
    if (diagLastMtfSensorMs) {
      const uint32_t gap = (sensorMs - diagLastMtfSensorMs) * 1000UL;
      if (gap > diagMtfGapMaxUs) diagMtfGapMaxUs = gap;
    }
    diagLastMtfSensorMs = sensorMs;
    diagMtfWindowFrames++;
  }

  void updateDiagnosticRates(uint32_t nowMs) {
    if (!diagWindowStartMs) {
      diagWindowStartMs = nowMs;
      return;
    }
    const uint32_t elapsedMs = nowMs - diagWindowStartMs;
    if (elapsedMs < 1000UL) return;
    diagMtfRateHz10 = saturate16((diagMtfWindowFrames * 10000UL + elapsedMs / 2UL) /
                                 elapsedMs);
    diagBmpRateHz10 = saturate16((diagBmpWindowSamples * 10000UL + elapsedMs / 2UL) /
                                 elapsedMs);
    diagMtfWindowFrames = diagBmpWindowSamples = 0;
    pubMtfGapMaxUs = saturate16(diagMtfGapMaxUs);
    pubBmpReadMaxUs = saturate16(diagBmpReadMaxUs);
    pubAuxWaitMaxUs = saturate16(diagAuxWaitMaxUs);
    pubAltitudeGapMaxUs = saturate16(diagAltitudeGapMaxUs);
    pubUartBacklogMax = saturate16(diagUartBacklogMax);
    diagMtfGapMaxUs = diagBmpReadMaxUs = diagAuxWaitMaxUs = 0;
    diagAltitudeGapMaxUs = diagUartBacklogMax = 0;
    diagWindowStartMs = nowMs;
  }

  float rangeVelocityFromHistory(float h, uint32_t sampleMs) {
    rangeHistory[rangeNext] = h; rangeTime[rangeNext] = sampleMs;
    rangeNext = (rangeNext + 1) % RANGE_VELOCITY_SAMPLES;
    if (rangeCount < RANGE_VELOCITY_SAMPLES) rangeCount++;
    if (rangeCount < 3) return 0.0f;
    const uint8_t oldest = (rangeNext + RANGE_VELOCITY_SAMPLES - rangeCount) %
                           RANGE_VELOCITY_SAMPLES;
    const uint32_t base = rangeTime[oldest];
    float mt = 0, mh = 0;
    for (uint8_t i = 0; i < rangeCount; i++) {
      const uint8_t k = (oldest + i) % RANGE_VELOCITY_SAMPLES;
      mt += (uint32_t)(rangeTime[k] - base) * 1e-3f; mh += rangeHistory[k];
    }
    mt /= rangeCount; mh /= rangeCount;
    float n = 0, d = 0;
    for (uint8_t i = 0; i < rangeCount; i++) {
      const uint8_t k = (oldest + i) % RANGE_VELOCITY_SAMPLES;
      const float t = (uint32_t)(rangeTime[k] - base) * 1e-3f - mt;
      n += t * (rangeHistory[k] - mh); d += t * t;
    }
    return d > 1e-8f ? n / d : 0.0f;
  }

  bool acceptRange(const MtfRangeFrame &f, float tiltCos) {
    if (f.status != 0x01 || f.strength < RANGE_MIN_STRENGTH || f.distanceMm < 30 || f.distanceMm > 12000)
      return false;
    if (!isfinite(tiltCos)) return false;
    const float dt = lastRangeSensorMs ? (uint32_t)(f.sensorMs - lastRangeSensorMs) * 1e-3f
                                        : 0.01f;
    if (lastRangeSensorMs && dt > 0.25f) {
      rangeMedian.reset(); rangeCount = rangeNext = 0; rangeEma = 0.0f; lastRangeMm = 0.0f;
      rangeVelocity = 0.0f;
    }
    if (lastRangeMm > 0.0f) {
      const float current = (float)f.distanceMm;
      const float allowed = 150.0f + 3000.0f * dt + 0.15f * fmaxf(lastRangeMm, current);
      if (fabsf(current - lastRangeMm) > allowed) {
        if (!stepCount || fabsf(current - stepCandidateMm) > fmaxf(80.0f, 0.15f * current)) {
          stepCandidateMm = current; stepCount = 1;
        } else stepCount++;
        if (stepCount < 3) return false;
      }
    }
    stepCount = 0;
    lastRangeMm = (float)f.distanceMm;
    const float verticalM = f.distanceMm * 0.001f * constrain(tiltCos, 0.50f, 1.0f);
    const float med = rangeMedian.push(verticalM);
    if (rangeEma == 0.0f) rangeEma = med;
    else rangeEma += (1.0f - expf(-constrain(dt, 0.001f, 0.25f) /
                                  RANGE_FILTER_TAU_S)) * (med - rangeEma);
    const float rawVz = rangeVelocityFromHistory(rangeEma, f.sensorMs);
    const float velocityAlpha = 1.0f - expf(-constrain(dt, 0.001f, 0.25f) /
                                            RANGE_VELOCITY_TAU_S);
    rangeVelocity += velocityAlpha * (constrain(rawVz, -3.0f, 3.0f) - rangeVelocity);
    lastRangeUs = f.receivedUs;
    lastRangeSensorMs = f.sensorMs;
    rangeStrength = f.strength;
    return true;
  }

  void recordRates(uint32_t nowUs) {
    rateHistUs[rateHistNext] = nowUs;
    rateHistPitch[rateHistNext] = altitudeGyroPitchDps;
    rateHistRoll[rateHistNext] = altitudeGyroRollDps;
    rateHistYaw[rateHistNext] = altitudeGyroYawDps;
    rateHistNext = (uint8_t)((rateHistNext + 1) % RATE_HIST_N);
    if (rateHistCount < RATE_HIST_N) rateHistCount++;
  }

  // Mau moi nhat co timestamp <= targetUs; neu lich su ngan hon thi lay mau cu nhat.
  bool ratesAt(uint32_t targetUs, float *pitchDps, float *rollDps,
               float *yawDps = nullptr) const {
    if (!rateHistCount) return false;
    uint8_t idx = 0;
    for (uint8_t i = 1; i <= rateHistCount; i++) {
      idx = (uint8_t)((rateHistNext + RATE_HIST_N - i) % RATE_HIST_N);
      if ((int32_t)(rateHistUs[idx] - targetUs) <= 0) break;
    }
    *pitchDps = rateHistPitch[idx];
    *rollDps = rateHistRoll[idx];
    if (yawDps) *yawDps = isfinite(rateHistYaw[idx]) ? rateHistYaw[idx] : 0.0f;
    return isfinite(*pitchDps) && isfinite(*rollDps);
  }

  void flowCalAdd(uint32_t sampleUs, float heightM, float fwdMps, float rightMps) {
    for (uint8_t d = 0; d < FLOW_CAL_DELAYS; d++) {
      float p, r;
      if (!ratesAt(sampleUs - (uint32_t)d * 20000UL, &p, &r)) return;
      if (fabsf(p) >= FLOW_CAL_MIN_RATE_DPS)
        flowCalFwd[d].add((double)p * DEG_TO_RAD * heightM, fwdMps);
      if (fabsf(r) >= FLOW_CAL_MIN_RATE_DPS)
        flowCalRight[d].add((double)r * DEG_TO_RAD * heightM, rightMps);
    }
  }

  static bool flowCalFit(const FlowCalAxis &a, float *gain, float *r2) {
    if (a.n < FLOW_CAL_MIN_SAMPLES) return false;
    const double n = (double)a.n;
    const double vx = a.sxx - a.sx * a.sx / n;
    const double vy = a.syy - a.sy * a.sy / n;
    const double c = a.sxy - a.sx * a.sy / n;
    if (vx <= 1e-9 || vy <= 1e-9) return false;
    *gain = (float)(c / vx);
    *r2 = (float)(c * c / (vx * vy));
    return isfinite(*gain) && isfinite(*r2);
  }

  void flowCalReport(uint32_t nowMs) {
    if (!flowCalWindowStartMs) {
      flowCalWindowStartMs = nowMs;
      memset(flowCalFwd, 0, sizeof(flowCalFwd));
      memset(flowCalRight, 0, sizeof(flowCalRight));
      return;
    }
    if ((uint32_t)(nowMs - flowCalWindowStartMs) < FLOW_CAL_REPORT_MS) return;
    flowCalWindowStartMs = nowMs;
    int bestF = -1, bestR = -1;
    float gF = 0, rF = 0, gR = 0, rR = 0;
    for (uint8_t d = 0; d < FLOW_CAL_DELAYS; d++) {
      float g, r2;
      if (flowCalFit(flowCalFwd[d], &g, &r2) && (bestF < 0 || r2 > rF)) { bestF = d; gF = g; rF = r2; }
      if (flowCalFit(flowCalRight[d], &g, &r2) && (bestR < 0 || r2 > rR)) { bestR = d; gR = g; rR = r2; }
    }
    if (bestF >= 0 || bestR >= 0) {
      Serial.print("[FLOWCAL]");
      if (bestF >= 0)
        Serial.printf(" FWD gain=%+.2f delay=%dms r2=%.2f n=%lu |", gF, bestF * 20, rF,
                      (unsigned long)flowCalFwd[bestF].n);
      else Serial.print(" FWD chua du mau (lac pitch) |");
      if (bestR >= 0)
        Serial.printf(" RIGHT gain=%+.2f delay=%dms r2=%.2f n=%lu", gR, bestR * 20, rR,
                      (unsigned long)flowCalRight[bestR].n);
      else Serial.print(" RIGHT chua du mau (lac roll)");
      Serial.println(rF >= 0.6f && rR >= 0.6f ? "" : "  (r2<0.6: lap lai, tranh tinh tien)");
    }
    memset(flowCalFwd, 0, sizeof(flowCalFwd));
    memset(flowCalRight, 0, sizeof(flowCalRight));
  }

  void checkUartRecovery(uint32_t nowMs) {
    if (nowMs < MTF_UART_RECOVERY_MS) return;
    const uint32_t lastSeen = lastMtfByteMs ? lastMtfByteMs : 0;
    if ((uint32_t)(nowMs - lastSeen) <= MTF_UART_RECOVERY_MS) return;
    if (lastUartRecoveryMs && (uint32_t)(nowMs - lastUartRecoveryMs) <= MTF_UART_RECOVERY_MS) return;
    MTFSerial.end();
    MTFSerial.begin(MTF_BAUD, SERIAL_8N1, MTF_RX_PIN, MTF_TX_PIN);
    parser.resetFrame();
    lastUartRecoveryMs = nowMs;
    uartRestarts++;
    if (uartRestarts <= 3 || (uartRestarts % 30) == 0)
      Serial.printf("[MTF01P] Khong co byte >%lums: mo lai UART (lan %lu).\n",
                    (unsigned long)MTF_UART_RECOVERY_MS, (unsigned long)uartRestarts);
  }

  void acceptFlow(const MtfRangeFrame &f, bool rangeAccepted) {
    const uint32_t elapsedMs = millis() - calStartMs;
    flowQuality = f.flowQuality;
    const bool diagnosticBaseOk = rangeAccepted &&
                                  f.flowStatus == FLOW_GOOD_STATUS;
    const bool calibrationQualityOk = diagnosticBaseOk &&
                                      f.flowQuality >= FLOW_MIN_QUALITY;

    // Khi drone dung yen trong calibration, lay trung binh raw lam zero-bias.
    if (!calibrated && calibrationQualityOk &&
        elapsedMs >= 1000UL && elapsedMs < 4000UL) {
      calFlowSumX += f.flowVelX;
      calFlowSumY += f.flowVelY;
      calFlowSqX += (double)f.flowVelX * f.flowVelX;
      calFlowSqY += (double)f.flowVelY * f.flowVelY;
      calFlowN++;
    }

    if (!calibrated || !diagnosticBaseOk) {
      flowQualityLocked = false;
    } else if (flowQualityLocked) {
      if (f.flowQuality < FLOW_KEEP_QUALITY) flowQualityLocked = false;
    } else if (f.flowQuality >= FLOW_MIN_QUALITY) {
      flowQualityLocked = true;
    }

#if FLOW_BIAS_TRACK_ENABLE
    // A11: hoc lai zero flow khi DISARMED, IMU dung yen va drone nam tren mat dat
    // calib. Tren mat dat drone khong the tinh tien, nen raw flow luc nay chinh la
    // zero cua cam bien. FLOWCAL can xoay >= 15 deg/s nen khong trung dieu kien nay.
    if (calibrated && diagnosticBaseOk && flowQualityLocked && altitudeImuStill &&
        rangeEma > 0.0f && fabsf(rangeEma - groundRangeM) <= FLOW_BIAS_TRACK_MAX_ALT_M) {
      const float trackDt = lastBiasTrackSensorMs
        ? constrain((uint32_t)(f.sensorMs - lastBiasTrackSensorMs) * 1e-3f, 0.001f, 0.1f)
        : 0.01f;
      const float a = 1.0f - expf(-trackDt / FLOW_BIAS_TRACK_TAU_S);
      flowBiasX += a * ((float)f.flowVelX - flowBiasX);
      flowBiasY += a * ((float)f.flowVelY - flowBiasY);
      lastBiasTrackSensorMs = f.sensorMs;
    } else {
      lastBiasTrackSensorMs = 0;
    }
#endif

    const bool usable = calibrated && diagnosticBaseOk && flowQualityLocked &&
                        f.distanceMm >= FLOW_MIN_HEIGHT_MM;
    if (!usable) {
      flowValid = false;
      flowForwardMps = flowRightMps = 0.0f;
      return;
    }

    float dt = lastFlowSensorMs ? (float)(uint32_t)(f.sensorMs - lastFlowSensorMs) * 1e-3f
                                : 0.01f;
    if (!lastFlowSensorMs || dt <= 0.0f || dt > 0.25f) {
      flowMedianX.reset(); flowMedianY.reset();
      flowEmaX = flowEmaY = 0.0f;
      flowFilterInitialized = false;
      dt = 0.01f;
    }

    // MTF raw la cm/s tai FLOW_REFERENCE_HEIGHT_M. Scale bang vertical range
    // dong bo cua frame, doi sang m/s, roi moi median/EMA. Loc sau chuan hoa
    // tranh mang state raw cua cao do cu sang cao do moi.
    const float heightM = rangeEma > 0.0f ? rangeEma :
                          f.distanceMm * 0.001f * altitudeTiltCos;
    const float velocityScale = (heightM / FLOW_REFERENCE_HEIGHT_M) *
                                FLOW_CM_S_TO_M_S;
    const float sampleXMps = ((float)f.flowVelX - flowBiasX) * velocityScale * FLOW_X_SIGN;
    const float sampleYMps = ((float)f.flowVelY - flowBiasY) * velocityScale * FLOW_Y_SIGN;
    // Map sang truc than TRUOC khi loc de tru thanh phan quay theo dung truc.
    // Median/EMA tung truc doc lap nen doi thu tu swap khong doi ket qua cu.
#if FLOW_SWAP_XY
    const float rawForwardMps = sampleYMps, rawRightMps = sampleXMps;
    const float noiseForward = flowNoiseY, noiseRight = flowNoiseX;
#else
    const float rawForwardMps = sampleXMps, rawRightMps = sampleYMps;
    const float noiseForward = flowNoiseX, noiseRight = flowNoiseY;
#endif
#if FLOW_CAL_ENABLE
    if (altitudeFlowCalAllowed) flowCalAdd(f.receivedUs, heightM, rawForwardMps, rawRightMps);
#endif
    float ratePitchDps = 0.0f, rateRollDps = 0.0f, rateYawDps = 0.0f;
    const bool haveRates = ratesAt(f.receivedUs - FLOW_GYRO_DELAY_MS * 1000UL,
                                   &ratePitchDps, &rateRollDps, &rateYawDps);
    const float rotForwardMps = haveRates
      ? FLOW_GYRO_GAIN_FWD * ratePitchDps * DEG_TO_RAD * heightM : 0.0f;
    const float rotRightMps = haveRates
      ? FLOW_GYRO_GAIN_RIGHT * rateRollDps * DEG_TO_RAD * heightM : 0.0f;
    // Chia cos^2: diem camera nhin thay chay nhanh hon khi drone dang nghieng.
    const float medF = flowMedianX.push((rawForwardMps - rotForwardMps) / altitudePitchCos2);
    // MTF01P o dau drone: quay yaw lam mat flow truot ngang (lever arm).
    const float leverRightMps = haveRates
      ? rateYawDps * DEG_TO_RAD * FLOW_SENSOR_FORWARD_M : 0.0f;
    const float medR = flowMedianY.push((rawRightMps - rotRightMps) / altitudeRollCos2 +
                                        leverRightMps);
    const float alpha = 1.0f - expf(-constrain(dt, 0.001f, 0.25f) / FLOW_FILTER_TAU_S);
    if (!flowFilterInitialized) {
      flowEmaX = medF; flowEmaY = medR;
      flowFilterInitialized = true;
    } else {
      flowEmaX += alpha * (medF - flowEmaX);
      flowEmaY += alpha * (medR - flowEmaY);
    }

    const float deadbandF = fminf(FLOW_MAX_DEADBAND_MPS,
      fmaxf(FLOW_DEADBAND_MPS,
            FLOW_ZERO_SIGMA_MULTIPLIER * noiseForward * velocityScale));
    const float deadbandR = fminf(FLOW_MAX_DEADBAND_MPS,
      fmaxf(FLOW_DEADBAND_MPS,
            FLOW_ZERO_SIGMA_MULTIPLIER * noiseRight * velocityScale));
    const float forwardMps = fabsf(flowEmaX) < deadbandF ? 0.0f : flowEmaX;
    const float rightMps = fabsf(flowEmaY) < deadbandR ? 0.0f : flowEmaY;
    if (!isfinite(forwardMps) || !isfinite(rightMps) ||
        fabsf(forwardMps) > FLOW_MAX_SPEED_MPS || fabsf(rightMps) > FLOW_MAX_SPEED_MPS) {
      flowValid = false;
      flowForwardMps = flowRightMps = 0.0f;
      return;
    }
    flowForwardMps = forwardMps;
    flowRightMps = rightMps;
    flowQuality = f.flowQuality;
    lastFlowUs = f.receivedUs;
    lastFlowSensorMs = f.sensorMs;
    flowValid = true;
  }

  void drainMtfFrames() {
    const int backlog = MTFSerial.available();
    if (backlog > 0 && (uint32_t)backlog > diagUartBacklogMax)
      diagUartBacklogMax = (uint32_t)backlog;
    if (backlog > 0) lastMtfByteMs = millis();
    while (MTFSerial.available()) {
      MtfRangeFrame f;
      const uint32_t byteReadUs = micros();
      if (parser.push((uint8_t)MTFSerial.read(), byteReadUs, &f)) {
        noteMtfFrame(f.sensorMs);
        const bool rangeAccepted = acceptRange(f, altitudeTiltCos);
        acceptFlow(f, rangeAccepted);
      }
    }
  }

  void updateBmp(uint32_t nowMs) {
    if (!bmpReady || (uint32_t)(nowMs - lastBmpAttemptMs) < BMP_POLL_MS) return;
    lastBmpAttemptMs = nowMs;
    const uint32_t waitStartUs = micros();
    bool haveBus = true;
    if (auxI2cMutex)
      haveBus = xSemaphoreTake(auxI2cMutex, pdMS_TO_TICKS(AUX_MUTEX_WAIT_MS)) == pdTRUE;
    const uint32_t waitUs = micros() - waitStartUs;
    if (waitUs > diagAuxWaitMaxUs) diagAuxWaitMaxUs = waitUs;
    if (!haveBus) {
      diagAuxLockMiss++;
      return;
    }

    const uint32_t readStartUs = micros();
    float samplePa = 0.0f;
    bool fresh = false;
    const bool ok = bmpReadSample(&samplePa, &fresh);
    const uint32_t readUs = micros() - readStartUs;
    if (readUs > diagBmpReadMaxUs) diagBmpReadMaxUs = readUs;
    if (auxI2cMutex) xSemaphoreGive(auxI2cMutex);
    if (ok && !fresh) return;   // chua co mau moi, khong phai loi
    if (!ok || !isfinite(samplePa) || samplePa < 30000.0f || samplePa > 110000.0f) {
      diagBmpReadFail++;
      return;
    }
    pressurePa = samplePa;
    // Day la moc hoan tat read tren host, khong tu nhan la sample-time vat ly.
    lastBmpGoodMs = millis();
    nowMs = lastBmpGoodMs;
    diagBmpWindowSamples++;
    if (!calibrated || pressureZeroPa <= 0.0f) return;
    const float rawAlt = 44330.0f * (1.0f - powf(pressurePa / pressureZeroPa, 0.19029495f));
    if (!isfinite(rawAlt)) return;
    if (baroCount == 0) baroEma = rawAlt;
    else baroEma += 0.08f * (rawAlt - baroEma);

    baroHistory[baroNext] = baroEma; baroTime[baroNext] = nowMs;
    baroNext = (baroNext + 1) % 12; if (baroCount < 12) baroCount++;
    if (baroCount == 12) {
      const uint8_t oldest = baroNext;
      const float dt = (uint32_t)(nowMs - baroTime[oldest]) * 0.001f;
      if (dt > 0.05f) {
        const float rawVz = (baroEma - baroHistory[oldest]) / dt;
        baroVelocity += 0.10f * (constrain(rawVz, -3.0f, 3.0f) - baroVelocity);
      }
    }
  }

  void updateFusion(uint32_t nowMs, uint32_t rangeAge, uint32_t baroAge,
                    bool rangeFresh, bool baroFresh, float rangeAltitude) {
    const uint32_t nowUs = micros();
    const bool newRange = lastRangeUs && lastRangeUs != fusionRangeSeenUs;
    const bool newBaro = lastBmpGoodMs && lastBmpGoodMs != fusionBaroSeenMs;

    // Can BMP vao MTF mot lan khi bat dau, sau do chi hoc drift rat cham va chi
    // tren sample moi. Ban cu hoc 1% moi 1 ms nen BMP duoi theo noise MTF trong
    // khoang 0.1 s va khong con la nguon doc lap.
    if (rangeFresh && baroFresh) {
      if (!baroAligned) {
        baroOffset = rangeAltitude - baroEma;
        baroAligned = true;
        lastBaroAlignMs = nowMs;
      } else if (newRange || newBaro) {
        const float alignDt = lastBaroAlignMs
          ? constrain((uint32_t)(nowMs - lastBaroAlignMs) * 0.001f, 0.001f, 0.25f)
          : 0.02f;
        lastBaroAlignMs = nowMs;
        const float innovation = rangeAltitude - (baroEma + baroOffset);
        if (fabsf(innovation) <= BARO_INNOVATION_GATE_M) {
          const float alpha = 1.0f - expf(-alignDt / BARO_ALIGN_TAU_S);
          baroOffset += alpha * innovation;
        }
      }
    } else if (baroFresh && !baroAligned) {
      // P0 da duoc lay luc dat yen, nen 0 la fallback hop ly neu MTF chua san sang.
      baroOffset = 0.0f;
      baroAligned = true;
    }

    const float alignedBaro = baroEma + baroOffset;
    const bool sensorsAgree = rangeFresh && baroFresh &&
                              fabsf(rangeAltitude - alignedBaro) <= BARO_INNOVATION_GATE_M;
    const uint32_t freshestAge = rangeAge < baroAge ? rangeAge : baroAge;
    const bool coast = !rangeFresh && !baroFresh && fusionInitialized &&
                       freshestAge <= ALT_COAST_MS;

    float measuredAltitude = fusedAltitude;
    float measuredVelocity = 0.0f;
    bool haveMeasurement = false;
    if (sensorsAgree) {
      measuredAltitude = (1.0f - FUSION_BARO_HEIGHT_WEIGHT) * rangeAltitude +
                         FUSION_BARO_HEIGHT_WEIGHT * alignedBaro;
      measuredVelocity = (1.0f - FUSION_BARO_VEL_WEIGHT) * rangeVelocity +
                         FUSION_BARO_VEL_WEIGHT * baroVelocity;
      fusionSource = ALT_SOURCE_FUSED;
      haveMeasurement = true;
    } else if (rangeFresh) {
      measuredAltitude = rangeAltitude;
      measuredVelocity = rangeVelocity;
      fusionSource = ALT_SOURCE_MTF;
      haveMeasurement = true;
    } else if (baroFresh) {
      measuredAltitude = alignedBaro;
      measuredVelocity = baroVelocity;
      fusionSource = ALT_SOURCE_BARO;
      haveMeasurement = true;
    } else {
      fusionSource = coast ? ALT_SOURCE_COAST : ALT_SOURCE_NONE;
    }

    float dt = lastFusionUs ? (float)(uint32_t)(nowUs - lastFusionUs) * 1e-6f : 0.001f;
    dt = constrain(dt, 0.0005f, 0.05f);
    lastFusionUs = nowUs;

    if (!fusionInitialized && haveMeasurement) {
      fusedAltitude = measuredAltitude;
      fusedVelocity = constrain(measuredVelocity, -2.0f, 2.0f);
      fusionInitialized = true;
    } else if (fusionInitialized) {
      if (haveMeasurement) {
        const float velocityTarget = constrain(measuredVelocity, -2.0f, 2.0f);
        const float velocityAlpha = 1.0f - expf(-dt / FUSION_VELOCITY_TAU_S);
        fusedVelocity += velocityAlpha * (velocityTarget - fusedVelocity);

        const float prediction = fusedAltitude + fusedVelocity * dt;
        const float heightTau = rangeFresh ? FUSION_HEIGHT_TAU_MTF_S :
                                             FUSION_HEIGHT_TAU_BARO_S;
        const float heightAlpha = 1.0f - expf(-dt / heightTau);
        fusedAltitude = prediction + heightAlpha * (measuredAltitude - prediction);
      } else if (coast) {
        fusedAltitude += fusedVelocity * dt;
        fusedVelocity *= expf(-dt / 0.35f);
      } else {
        fusedVelocity = 0.0f;
      }
      fusedAltitude = constrain(fusedAltitude, -0.30f, 12.0f);
    }

    // Invariant cuoi truoc khi publish: loi noi bo/so hoc khong duoc bien
    // thanh mot altitude hop le tren core dieu khien.
    if (!isfinite(fusedAltitude) || !isfinite(fusedVelocity)) {
      fusedAltitude = fusedVelocity = 0.0f;
      fusionSource = ALT_SOURCE_NONE;
      fusionInitialized = false;
      baroAligned = false;
    }

    if (newRange) fusionRangeSeenUs = lastRangeUs;
    if (newBaro) fusionBaroSeenMs = lastBmpGoodMs;
  }

public:
  void beginCalibration() {
    calStartMs = millis(); calRangeSum = calRangeSq = calPressureSum = 0.0;
    calRangeN = calPressureN = 0; calibrated = false;
    calFlowSumX = calFlowSumY = calFlowSqX = calFlowSqY = 0.0; calFlowN = 0;
    flowBiasX = flowBiasY = flowNoiseX = flowNoiseY = 0.0f;
    flowMedianX.reset(); flowMedianY.reset();
    flowEmaX = flowEmaY = 0.0f;
    flowValid = flowFilterInitialized = flowQualityLocked = false;
    lastFlowUs = lastFlowSensorMs = 0;
    fusedAltitude = fusedVelocity = 0.0f;
    lastFusionUs = fusionRangeSeenUs = fusionBaroSeenMs = lastBaroAlignMs = 0;
    fusionSource = ALT_SOURCE_NONE;
    fusionInitialized = baroAligned = false;
    lastCalRangeUs = lastCalBmpMs = 0;
  }

  void poll(uint32_t nowMs) {
    const uint32_t pollUs = micros();
    if (diagLastPollUs) {
      const uint32_t gap = pollUs - diagLastPollUs;
      if (gap > diagAltitudeGapMaxUs) diagAltitudeGapMaxUs = gap;
    }
    diagLastPollUs = pollUs;

    recordRates(pollUs);
    drainMtfFrames();
    updateBmp(nowMs);
    // BMP/I2C co the chan; xa UART lan nua truoc fusion/publication.
    drainMtfFrames();
    nowMs = millis();
    checkUartRecovery(nowMs);
    updateDiagnosticRates(nowMs);
#if FLOW_CAL_ENABLE
    if (calibrated && altitudeFlowCalAllowed) flowCalReport(nowMs);
    else flowCalWindowStartMs = 0;
#endif

    if (!calibrated) {
      const uint32_t elapsed = nowMs - calStartMs;
      if (elapsed >= 1000UL && elapsed < 4000UL) {
        if (lastRangeUs && lastRangeUs != lastCalRangeUs &&
            (uint32_t)(micros() - lastRangeUs) < RANGE_FRESH_MS * 1000UL) {
          calRangeSum += rangeEma; calRangeSq += (double)rangeEma * rangeEma; calRangeN++;
          lastCalRangeUs = lastRangeUs;
        }
        if (pressurePa > 0.0f && lastBmpGoodMs != lastCalBmpMs) {
          calPressureSum += pressurePa; calPressureN++; lastCalBmpMs = lastBmpGoodMs;
        }
      } else if (elapsed >= 4000UL) {
        if (calRangeN >= 100 && calPressureN >= 50) {
          const float mean = (float)(calRangeSum / calRangeN);
          const float variance = fmaxf(0.0f, (float)(calRangeSq / calRangeN) - mean * mean);
          if (sqrtf(variance) <= 0.03f) {
            groundRangeM = mean;
            pressureZeroPa = (float)(calPressureSum / calPressureN);
            if (calFlowN >= 50) {
              flowBiasX = (float)(calFlowSumX / calFlowN);
              flowBiasY = (float)(calFlowSumY / calFlowN);
              const float varianceX = fmaxf(0.0f,
                (float)(calFlowSqX / calFlowN) - flowBiasX * flowBiasX);
              const float varianceY = fmaxf(0.0f,
                (float)(calFlowSqY / calFlowN) - flowBiasY * flowBiasY);
              flowNoiseX = sqrtf(varianceX);
              flowNoiseY = sqrtf(varianceY);
              Serial.printf("[FLOW] zero X=%+.2f Y=%+.2f sigma=%.2f/%.2f (%lu mau)\n",
                            flowBiasX, flowBiasY, flowNoiseX, flowNoiseY,
                            (unsigned long)calFlowN);
            } else {
              Serial.printf("[FLOW] CANH BAO: chi %lu mau zero; dung bias 0.\n",
                            (unsigned long)calFlowN);
            }
            calibrated = true; baroEma = baroVelocity = baroOffset = 0.0f;
            baroCount = baroNext = 0;
            Serial.printf("[ALT] CAL OK ground=%.3fm P0=%.2fPa\n", groundRangeM, pressureZeroPa);
          } else Serial.printf("[ALT] CAL lap lai: range sigma %.3fm\n", sqrtf(variance));
        } else Serial.printf("[ALT] CAL lap lai: MTF=%lu BMP=%lu mau\n",
                             (unsigned long)calRangeN, (unsigned long)calPressureN);
        if (!calibrated) beginCalibration();
      }
    }

    const uint32_t rangeAge = lastRangeUs ? (uint32_t)(micros() - lastRangeUs) / 1000UL : UINT32_MAX;
    const uint32_t baroAge = lastBmpGoodMs ? nowMs - lastBmpGoodMs : UINT32_MAX;
    const uint32_t flowAge = lastFlowUs ? (uint32_t)(micros() - lastFlowUs) / 1000UL : UINT32_MAX;
    const bool rangeFresh = calibrated && rangeAge <= RANGE_FRESH_MS;
    const bool baroFresh = calibrated && baroAge <= BARO_FRESH_MS && pressurePa > 0.0f;
    const bool flowFresh = calibrated && flowValid && flowAge <= FLOW_FRESH_MS;
    // rangeEma van la khoang cach sensor-ground de scale flow. Lay chinh mat
    // dat da calibration lam zero; offset lap co dinh chi la fallback truoc khi
    // groundRangeM san sang. Cach nay loai sai so lap dat dang lam z tren san
    // lech khoang vai cm va gay xac nhan liftoff gia.
    const float rangeZeroM = groundRangeM > 0.0f
                           ? groundRangeM : MTF_SENSOR_TO_DRONE_BOTTOM_M;
    const float rangeAlt = rangeEma - rangeZeroM;
    if (calibrated)
      updateFusion(nowMs, rangeAge, baroAge, rangeFresh, baroFresh, rangeAlt);

    AltitudeSnapshot s = {};
    s.calibrated = calibrated; s.rangeFresh = rangeFresh; s.baroFresh = baroFresh;
    s.publishedMs = nowMs;
    s.rangeAltitudeM = rangeAlt; s.baroAltitudeM = baroEma + baroOffset;
    s.rangeAgeMs = rangeAge; s.baroAgeMs = baroAge; s.rangeStrength = rangeStrength;
    s.flowForwardMps = flowForwardMps; s.flowRightMps = flowRightMps;
    s.flowAgeMs = flowAge; s.flowQuality = flowQuality; s.flowFresh = flowFresh;
    s.flowBiasX = flowBiasX; s.flowBiasY = flowBiasY;
    s.mtfRateHz10 = diagMtfRateHz10;
    s.mtfGapMaxUs = pubMtfGapMaxUs;
    s.bmpRateHz10 = diagBmpRateHz10;
    s.bmpReadMaxUs = pubBmpReadMaxUs;
    s.auxWaitMaxUs = pubAuxWaitMaxUs;
    s.altitudeGapMaxUs = pubAltitudeGapMaxUs;
    s.uartBacklogMax = pubUartBacklogMax;
    s.mtfBadCrc = saturate16(parser.badCrc);
    s.mtfStale = saturate16(parser.stale);
    s.bmpReadFail = saturate16(diagBmpReadFail);
    s.auxLockMiss = saturate16(diagAuxLockMiss);
    if (fusionInitialized && fusionSource != ALT_SOURCE_NONE) {
      s.altitudeM = fusedAltitude;
      s.verticalSpeedMps = fusedVelocity;
      s.source = fusionSource;
    }

    altitudeSeq = altitudeSeq + 1; __sync_synchronize();
    altitudeShared = s;
    __sync_synchronize(); altitudeSeq = altitudeSeq + 1;
  }
};

static AltitudeEstimator altitudeEstimator;

static bool altitudeRead(AltitudeSnapshot *out) {
  for (uint8_t tries = 0; tries < 4; tries++) {
    const uint32_t s = altitudeSeq; if (s & 1U) continue;
    AltitudeSnapshot candidate;
    __sync_synchronize(); candidate = altitudeShared; __sync_synchronize();
    if (altitudeSeq == s) { *out = candidate; return true; }
  }
  return false;
}

static bool sanitizeAltitudeSnapshot(AltitudeSnapshot *s) {
  bool valid = true;
  if (!isfinite(s->rangeAltitudeM)) {
    s->rangeAltitudeM = 0.0f;
    s->rangeFresh = false; s->rangeAgeMs = UINT32_MAX;
    valid = false;
  }
  if (!isfinite(s->baroAltitudeM)) {
    s->baroAltitudeM = 0.0f;
    s->baroFresh = false; s->baroAgeMs = UINT32_MAX;
    valid = false;
  }
  if (!isfinite(s->flowForwardMps) || !isfinite(s->flowRightMps)) {
    s->flowForwardMps = s->flowRightMps = 0.0f;
    s->flowFresh = false; s->flowAgeMs = UINT32_MAX;
    valid = false;
  }
  if (s->source > ALT_SOURCE_COAST || !isfinite(s->altitudeM) ||
      !isfinite(s->verticalSpeedMps) || s->altitudeM < -0.30f ||
      s->altitudeM > 12.0f) {
    s->altitudeM = s->verticalSpeedMps = 0.0f;
    s->source = ALT_SOURCE_NONE;
    s->rangeFresh = s->baroFresh = s->flowFresh = false;
    s->rangeAgeMs = s->baroAgeMs = s->flowAgeMs = UINT32_MAX;
    valid = false;
  }
  return valid;
}

void altitudeTask(void *arg) {
  (void)arg;
  Serial.printf("[SCHED] altitude core=%d prio=%u\n", xPortGetCoreID(),
                (unsigned)uxTaskPriorityGet(NULL));
  altitudeEstimator.beginCalibration();
  for (;;) { altitudeEstimator.poll(millis()); vTaskDelay(pdMS_TO_TICKS(1)); }
}

// Goi trong setup() truoc khi tao altitudeTask, nen chua can mutex AUX.
static bool beginBmp388() {
  const uint8_t addresses[] = {0x77, 0x76};
  for (uint8_t address : addresses) {
    bmpAddress = address;
    uint8_t id = 0, err = 0, pwr = 0;
    if (!bmpReadRegs(BMP_REG_CHIP_ID, &id, 1) || (id != 0x50 && id != 0x60)) continue;
    if (!bmpWriteReg(BMP_REG_CMD, BMP_CMD_RESET)) continue;
    delay(10);
    bmpReadRegs(BMP_REG_ERR, &err, 1);   // ERR tu xoa khi doc
    uint8_t calib[21];
    if (!bmpReadRegs(BMP_REG_CALIB, calib, sizeof(calib))) continue;
    bmp3ParseCalib(calib, &bmpCal);
    // Cau hinh khi con o sleep, sau cung moi bat NORMAL.
    if (!bmpWriteReg(BMP_REG_OSR, BMP_OSR_P8_T1) ||
        !bmpWriteReg(BMP_REG_ODR, BMP_ODR_50HZ) ||
        !bmpWriteReg(BMP_REG_CONFIG, BMP_IIR_COEF_7) ||
        !bmpWriteReg(BMP_REG_PWR_CTRL, BMP_PWR_NORMAL)) continue;
    delay(5);
    if (!bmpReadRegs(BMP_REG_ERR, &err, 1) || !bmpReadRegs(BMP_REG_PWR_CTRL, &pwr, 1)) continue;
    if ((err & BMP_ERR_MASK) || pwr != BMP_PWR_NORMAL) {
      Serial.printf("[BMP388] LOI cau hinh @0x%02X: err=0x%02X pwr=0x%02X\n", address, err, pwr);
      continue;
    }
    bmpChipId = id;
    return true;
  }
  bmpAddress = 0;
  return false;
}

// ============================================================================
// 11. DRIVER ESC (LEDC) + TUYEN TINH HOA LUC DAY
// ESP32-S3 chi co LEDC low-speed. ledc_set_duty() ghi duty moi vao thanh ghi;
// duty_start + low_speed_update chot gia tri do o dau chu ky PWM ke tiep, nen
// khong co xung bi cat ngang. Day la phan ghi thanh ghi cua ledc_update_duty(),
// bo spinlock vi chi task loop goi escWriteAll().
// ============================================================================

#if !defined(CONFIG_IDF_TARGET_ESP32S3)
  #error "Firmware nay cho ESP32-S3-DevKitC-1 (FQBN esp32:esp32:esp32s3). Ban ESP32 classic nam trong backup/."
#endif

static_assert(ESC_PWM_BITS <= SOC_LEDC_TIMER_BIT_WIDTH,
              "ESC_PWM_BITS vuot do phan giai LEDC cua chip");
static_assert(1000000 / ESC_PWM_HZ >= ESC_MAX_US + 500,
              "ESC_PWM_HZ qua cao: chu ky PWM phai dai hon ESC_MAX_US it nhat 500 us");

#define ESC_LEDC_MODE   LEDC_LOW_SPEED_MODE
#define ESC_LEDC_TIMER  LEDC_TIMER_0

static inline uint32_t escUsToDuty(int us) {
  return (uint32_t)(((uint64_t)us * (1ULL << ESC_PWM_BITS) * ESC_PWM_HZ) / 1000000ULL);
}

static void escInitTimer() {
  ledc_timer_config_t tcfg = {};
  tcfg.speed_mode      = ESC_LEDC_MODE;
  tcfg.duty_resolution = (ledc_timer_bit_t)ESC_PWM_BITS;
  tcfg.timer_num       = ESC_LEDC_TIMER;
  tcfg.freq_hz         = ESC_PWM_HZ;
  tcfg.clk_cfg         = LEDC_AUTO_CLK;
  if (ledc_timer_config(&tcfg) != ESP_OK)
    Serial.printf("[ESC] LOI: LEDC khong chay duoc %d Hz / %d bit.\n", ESC_PWM_HZ, ESC_PWM_BITS);
}

// Chan phai co xung 1000us truoc khi ESC duoc cap dien, neu khong ESC tu choi arm.
static void escAttach(int pin, int ch) {
  ledc_channel_config_t ccfg = {};
  ccfg.gpio_num   = pin;
  ccfg.speed_mode = ESC_LEDC_MODE;
  ccfg.channel    = (ledc_channel_t)ch;
  ccfg.intr_type  = LEDC_INTR_DISABLE;
  ccfg.timer_sel  = ESC_LEDC_TIMER;
  ccfg.duty       = escUsToDuty(IDLE_THROTTLE);
  ccfg.hpoint     = 0;
  ledc_channel_config(&ccfg);
  ledc_update_duty(ESC_LEDC_MODE, (ledc_channel_t)ch);
}

static inline void escWriteOne(int ch, int us) {
  ledc_set_duty(ESC_LEDC_MODE, (ledc_channel_t)ch, escUsToDuty(us));
  ledc_ll_set_duty_start(&LEDC, ESC_LEDC_MODE, (ledc_channel_t)ch);
  ledc_ll_ls_channel_update(&LEDC, ESC_LEDC_MODE, (ledc_channel_t)ch);
}

// Diem DUY NHAT trong file ghi xung xuong ESC.
static void escWriteAll(int v1, int v2, int v3, int v4) {
  curM1 = v1; curM2 = v2; curM3 = v3; curM4 = v4;
  escWriteOne(ESC_CH_M1, v1);
  escWriteOne(ESC_CH_M2, v2);
  escWriteOne(ESC_CH_M3, v3);
  escWriteOne(ESC_CH_M4, v4);
}

// ============================================================================
// 11b. WATCHDOG VONG DIEU KHIEN
// esp_timer (core 0) kiem tra moi 10 ms. Chi co hieu luc khi khac DISARMED:
// DISARMED thi ESC da o 1000 us, va OTA chi chay khi DISARMED nen khong bi anh
// huong. Neu controlTick() treo, LEDC van phat duty cuoi; timer nay dung xung
// (chan ve muc thap, ESC mat tin hieu thi tat motor) roi khoi dong lai board.
// ============================================================================

static void controlWdtCheck(void *arg) {
  (void)arg;
  if (!controlWdtArmed) return;
  if ((uint32_t)(millis() - controlWdtLastMs) <= CONTROL_WDT_TIMEOUT_MS) return;
  ledc_stop(ESC_LEDC_MODE, (ledc_channel_t)ESC_CH_M1, 0);
  ledc_stop(ESC_LEDC_MODE, (ledc_channel_t)ESC_CH_M2, 0);
  ledc_stop(ESC_LEDC_MODE, (ledc_channel_t)ESC_CH_M3, 0);
  ledc_stop(ESC_LEDC_MODE, (ledc_channel_t)ESC_CH_M4, 0);
  controlWdtResetMagic = CONTROL_WDT_MAGIC;
  esp_restart();
}

static bool controlWdtBegin() {
  esp_timer_create_args_t args = {};
  args.callback = controlWdtCheck;
  args.name = "ctrl_wdt";
  return esp_timer_create(&args, &controlWdtTimer) == ESP_OK &&
         esp_timer_start_periodic(controlWdtTimer, 10000) == ESP_OK;
}

// Goi o cuoi moi controlTick(). Ghi moc thoi gian truoc roi moi bat co.
static inline void controlWdtFeed(FlightMode currentMode) {
  controlWdtLastMs = millis();
  controlWdtArmed = controlWdtReady && currentMode != FS_DISARMED;
}

// ============================================================================
// 11. MIXER (X-frame)
//   M1(FL)=T+P+R+Y  M2(FR)=T+P-R-Y  M3(BR)=T-P-R+Y  M4(BL)=T-P+R-Y
// Thu tu uu tien: pitch/roll -> yaw (co san toi thieu) -> throttle.
// Moi lan cat deu bat co trong mixLimit de PID khoa khau I dung truc o tick sau.
// ============================================================================

static inline int throttleBandFor(int hover) {
  int b = (int)lroundf((float)hover * THROTTLE_BAND_PCT);
  b = constrain(b, THROTTLE_BAND_MIN, THROTTLE_BAND_MAX);
  int room = hover - MOTOR_MIN_US;
  if (b > room) b = (room > THROTTLE_BAND_MIN) ? room : THROTTLE_BAND_MIN;
  return b;
}

// Moment feed-forward do CG lech phai tang dan cung luc nang. O MOTOR_MIN,
// compensation bang 0 de bon ESC khoi dong deu; tai hover no dat gia tri cau
// hinh. Khong extrapolate qua hover va luon kep boi hard safety bound.
static float cgCompensationScale(float throttle) {
  const float span = fmaxf(1.0f, (float)HOVER_THROTTLE - (float)MOTOR_MIN_US);
  return constrain((throttle - (float)MOTOR_MIN_US) / span, 0.0f, 1.0f);
}

static float cgPitchCompensation(float throttle) {
  return constrain(CG_PITCH_COMP_US_AT_HOVER, -CG_COMP_MAX_US, CG_COMP_MAX_US) *
         cgCompensationScale(throttle);
}

static float cgRollCompensation(float throttle) {
  return constrain(CG_ROLL_COMP_US_AT_HOVER, -CG_COMP_MAX_US, CG_COMP_MAX_US) *
         cgCompensationScale(throttle);
}

static float yawTorqueCompensation(float throttle) {
  return constrain(YAW_TORQUE_COMP_US_AT_HOVER, -YAW_TORQUE_COMP_MAX_US,
                   YAW_TORQUE_COMP_MAX_US) * cgCompensationScale(throttle);
}

static void motor_mix(float throttle, float p_ctrl, float r_ctrl, float y_ctrl,
                      int *m1, int *m2, int *m3, int *m4) {
  // Altitude controller phai co quyen ha base toi MOTOR_MIN_US de LAND.
  const int   minT  = MOTOR_MIN_US;
  const int   maxT  = min(ESC_MAX_US, HOVER_THROTTLE + throttleBand);
  const float avail = (float)(maxT - minT);

  mixLimit.roll = mixLimit.pitch = mixLimit.yaw = false;
  mixLimit.thr_lo = mixLimit.thr_hi = false;

  // (a) Yaw duoc giu truoc mot san tham quyen toi thieu.
  const float yFloor = avail * 0.5f * YAW_HEADROOM_PCT;
  const float yWant  = fabsf(y_ctrl);
  const float yKeep  = fminf(yWant, yFloor);

  // (b) Pitch/roll duoc phuc vu trong phan dai con lai.
  float p1 = +p_ctrl + r_ctrl;
  float p2 = +p_ctrl - r_ctrl;
  float p3 = -p_ctrl - r_ctrl;
  float p4 = -p_ctrl + r_ctrl;

  float pHi = fmaxf(fmaxf(p1, p2), fmaxf(p3, p4));
  float pLo = fminf(fminf(p1, p2), fminf(p3, p4));
  float spanPR   = pHi - pLo;
  float prBudget = avail - 2.0f * yKeep;
  if (prBudget < 0.0f) prBudget = 0.0f;

  if (spanPR > prBudget && spanPR > 0.0f) {
    float k = prBudget / spanPR;
    p1 *= k; p2 *= k; p3 *= k; p4 *= k;
    spanPR = prBudget;
    mixLimit.roll = mixLimit.pitch = true;
  }

  // (c) Yaw lay het phan dai con thua sau pitch/roll.
  float yRoom = fmaxf(0.5f * (avail - spanPR), yKeep);
  float y     = constrain(y_ctrl, -yRoom, yRoom);
  if (yWant - yRoom > 0.5f) mixLimit.yaw = true;

  float f1 = p1 + y, f2 = p2 - y, f3 = p3 + y, f4 = p4 - y;

  float hi = fmaxf(fmaxf(f1, f2), fmaxf(f3, f4));
  float lo = fminf(fminf(f1, f2), fminf(f3, f4));

  // (d) Tinh tien base vao dai hop le - hy sinh do cao de giu tu the.
  float base = throttle;
  if (base + hi > (float)maxT) { base = (float)maxT - hi; mixLimit.thr_hi = true; }
  if (base + lo < (float)minT) { base = (float)minT - lo; mixLimit.thr_lo = true; }

  *m1 = constrain((int)lroundf(base + f1) + TRIM_M1, minT, maxT);
  *m2 = constrain((int)lroundf(base + f2) + TRIM_M2, minT, maxT);
  *m3 = constrain((int)lroundf(base + f3) + TRIM_M3, minT, maxT);
  *m4 = constrain((int)lroundf(base + f4) + TRIM_M4, minT, maxT);
}

// Mixer rieng cho khung con bi san rang buoc: khong day base len de cuu motor
// phia thap, va khong motor nao vuot base takeoff + delta. Hy sinh authority
// tren san de tranh mot goc drone spool nhanh hon ramp collective.
static void motorMixGroundLimited(float throttle, float p_ctrl, float r_ctrl, float y_ctrl,
                                  int *m1, int *m2, int *m3, int *m4) {
  const int minT = MOTOR_MIN_US;
  const int normalMaxT = min(ESC_MAX_US, HOVER_THROTTLE + throttleBand);
  const int top = constrain((int)lroundf(throttle + TAKEOFF_GROUND_MOTOR_DELTA_US),
                            minT, normalMaxT);

  // Pitch/roll truoc: chi scale phan pitch/roll vao TAKEOFF_GROUND_MOTOR_DELTA_US.
  float f1 = +p_ctrl + r_ctrl;
  float f2 = +p_ctrl - r_ctrl;
  float f3 = -p_ctrl - r_ctrl;
  float f4 = -p_ctrl + r_ctrl;
  const float peakPR = fmaxf(fmaxf(fabsf(f1), fabsf(f2)),
                             fmaxf(fabsf(f3), fabsf(f4)));
  const float scale = peakPR > TAKEOFF_GROUND_MOTOR_DELTA_US
                    ? TAKEOFF_GROUND_MOTOR_DELTA_US / peakPR : 1.0f;
  f1 *= scale; f2 *= scale; f3 *= scale; f4 *= scale;
  // Yaw co dai rieng: cap cheo M1/M3 len, M2/M4 xuong can bang pitch/roll nen
  // khong lam lat drone tren san. Log 0xA41F1217: yaw chi lay phan con lai cua
  // TAKEOFF_GROUND_MOTOR_DELTA_US (~15 us) nen drone quay -50 do/s tren san.
  const float yawCap = TAKEOFF_GROUND_YAW_MAX_US + fabsf(yawTorqueCompensation(throttle));
  const float yRoom = yawCap;
  const float y = constrain(y_ctrl, -yRoom, yRoom);
  f1 += y; f2 -= y; f3 += y; f4 -= y;

  const int r1 = (int)lroundf(throttle + f1) + TRIM_M1;
  const int r2 = (int)lroundf(throttle + f2) + TRIM_M2;
  const int r3 = (int)lroundf(throttle + f3) + TRIM_M3;
  const int r4 = (int)lroundf(throttle + f4) + TRIM_M4;
  // top chan mot goc spool nhanh hon collective. Phan yaw nang ca cap cheo nen
  // duoc cong vao tran cua cap do; trung binh bon motor van bang throttle.
  const int yUp = (int)lroundf(fmaxf(0.0f, y));
  const int yDown = (int)lroundf(fmaxf(0.0f, -y));
  const int top13 = min(normalMaxT, top + yUp);
  const int top24 = min(normalMaxT, top + yDown);
  *m1 = constrain(r1, minT, top13); *m2 = constrain(r2, minT, top24);
  *m3 = constrain(r3, minT, top13); *m4 = constrain(r4, minT, top24);

  const bool clipped = scale < 0.999f || fabsf(y_ctrl) > yRoom + 0.5f ||
                       r1 < minT || r1 > top13 || r2 < minT || r2 > top24 ||
                       r3 < minT || r3 > top13 || r4 < minT || r4 > top24;
  mixLimit.roll = mixLimit.pitch = mixLimit.yaw = clipped;
  mixLimit.thr_lo = r1 < minT || r2 < minT || r3 < minT || r4 < minT;
  mixLimit.thr_hi = r1 > top13 || r2 > top24 || r3 > top13 || r4 > top24;
}

// Bu ga theo goc nghieng: thanh phan thang dung cua luc day giam theo cos(tilt).
static inline float angleBoost(float thr_us) {
#if ANGLE_BOOST_ON
  float ct = cosf(pitch * DEG_TO_RAD) * cosf(roll * DEG_TO_RAD);
  if (!isfinite(ct)) return thr_us;
  float inv   = constrain(10.0f * ct, 0.0f, 1.0f);       // gan lat ngang -> thoi boost
  float boost = 1.0f / constrain(ct, ANGLE_BOOST_COS_MIN, 1.0f);
  return (float)IDLE_THROTTLE + (thr_us - (float)IDLE_THROTTLE) * inv * boost;
#else
  return thr_us;
#endif
}

// Handover per-motor tu mixer ground (khong angle boost) sang mixer airborne.
// Alpha=0 trung dung output ground; alpha=1 trung dung output normal.
static void motorMixTakeoffTransfer(float throttle, float p_ctrl, float r_ctrl, float y_ctrl,
                                    float alpha, int *m1, int *m2, int *m3, int *m4) {
  int g1, g2, g3, g4, n1, n2, n3, n4;
  motorMixGroundLimited(throttle, p_ctrl, r_ctrl, y_ctrl, &g1, &g2, &g3, &g4);
  const MixLimits groundLimits = mixLimit;
  motor_mix(angleBoost(throttle), p_ctrl, r_ctrl, y_ctrl, &n1, &n2, &n3, &n4);
  const MixLimits normalLimits = mixLimit;
  alpha = constrain(alpha, 0.0f, 1.0f);
  *m1 = (int)lroundf((float)g1 + ((float)n1 - (float)g1) * alpha);
  *m2 = (int)lroundf((float)g2 + ((float)n2 - (float)g2) * alpha);
  *m3 = (int)lroundf((float)g3 + ((float)n3 - (float)g3) * alpha);
  *m4 = (int)lroundf((float)g4 + ((float)n4 - (float)g4) * alpha);
  mixLimit.roll = groundLimits.roll || normalLimits.roll;
  mixLimit.pitch = groundLimits.pitch || normalLimits.pitch;
  mixLimit.yaw = groundLimits.yaw || normalLimits.yaw;
  mixLimit.thr_lo = groundLimits.thr_lo || normalLimits.thr_lo;
  mixLimit.thr_hi = groundLimits.thr_hi || normalLimits.thr_hi;
}

// ============================================================================
// 12. AN TOAN, ARM, FAILSAFE
// ============================================================================

// Reset controller demand only. The position estimate remains relative to the
// post-calibration origin for the whole powered session.
static void resetHorizontalController() {
  positionIntegralForward = positionIntegralRight = 0.0f;
  positionPitchDeg = positionRollDeg = 0.0f;
  positionFlowConfirmS = 0.0f;
  positionFlowLostS = 0.0f;
  positionUnsafeS = 0.0f;
  positionHoldActive = false;
  positionHoldFirstLockDone = false;
  pitchSetpoint = constrain(PITCH_TRIM_DEG, -TRIM_DEG_MAX, TRIM_DEG_MAX);
  rollSetpoint = constrain(ROLL_TRIM_DEG, -TRIM_DEG_MAX, TRIM_DEG_MAX);
}

static void resetHorizontalReference() {
  positionForwardM = positionRightM = 0.0f;
  positionYawReferenceDeg = yawHeading;
  positionReferenceInitialized = false;
  resetHorizontalController();
}

static void resetControllers() {
  cascaded_reset(&pitchAxis);
  cascaded_reset(&rollAxis);
  pid_reset(&yawRatePid);
  yawHold = yawHeading;
  altitudeVelocitySetpointMps = 0.0f;
  altitudeIntegral = 0.0f;
  altitudeCorrectionUs = 0.0f;
  altitudeThrottleSlewLimited = false;
  resetHorizontalController();
}

static bool airborne() {
  return mode == FS_TAKEOFF || mode == FS_ALT_HOLD ||
         mode == FS_LANDING || mode == FS_FAILSAFE;
}

static const char *transitionPhaseName(TransitionPhase phase) {
  switch (phase) {
    case PHASE_TAKEOFF_SPOOL_UP:           return "SPOOL_UP";
    case PHASE_TAKEOFF_GROUND_TRANSITION:  return "GROUND_TRANSITION";
    case PHASE_TAKEOFF_CONTROLLED_ASCENT:  return "CONTROLLED_ASCENT";
    case PHASE_TAKEOFF_ALTITUDE_CAPTURE:   return "ALTITUDE_CAPTURE";
    case PHASE_LAND_CONTROLLED_DESCENT:    return "CONTROLLED_DESCENT";
    case PHASE_LAND_GROUND_APPROACH:       return "GROUND_APPROACH";
    case PHASE_LAND_TOUCHDOWN_DETECTION:   return "TOUCHDOWN_DETECTION";
    case PHASE_LAND_MOTOR_RAMP_DOWN:       return "MOTOR_RAMP_DOWN";
    default:                               return "NONE";
  }
}

static void setTransitionPhase(TransitionPhase next) {
  if (transitionPhase == next) return;
  transitionPhase = next;
  phaseElapsedS = 0.0f;
  Serial.printf("[PHASE] %s\n", transitionPhaseName(next));
}

static void captureLandingRampStart() {
  landingRampStartThrottle = throttleCmd;
  landingRampStartM1 = curM1; landingRampStartM2 = curM2;
  landingRampStartM3 = curM3; landingRampStartM4 = curM4;
}

static void beginTouchdownDetection() {
  if (transitionPhase == PHASE_LAND_TOUCHDOWN_DETECTION ||
      transitionPhase == PHASE_LAND_MOTOR_RAMP_DOWN) return;
  captureLandingRampStart();
  {
    const int startCap = (int)lroundf((float)HOVER_THROTTLE + altitudeIntegral -
                                      TOUCHDOWN_START_BELOW_HOVER_US);
    if (landingRampStartThrottle > startCap)
      landingRampStartThrottle = max(IDLE_THROTTLE, startCap);
  }
  touchdownCapM1 = curM1; touchdownCapM2 = curM2;
  touchdownCapM3 = curM3; touchdownCapM4 = curM4;
  landedConfirmS = 0.0f;
  altitudeVelocitySetpointMps = 0.0f;
  altitudeIntegral = altitudeCorrectionUs = 0.0f;
  // Sat dat khong con truy duoi moc XY bang lenh nghieng. Van giu attitude
  // PID de level than trong luc ha collective.
  resetHorizontalController();
  cascaded_reset(&pitchAxis);
  cascaded_reset(&rollAxis);
  pid_reset(&yawRatePid);
  yawHold = yawHeading;
  setTransitionPhase(PHASE_LAND_TOUCHDOWN_DETECTION);
}

static void beginLandingMotorRamp() {
  if (transitionPhase == PHASE_LAND_MOTOR_RAMP_DOWN) return;
  captureLandingRampStart();
  setTransitionPhase(PHASE_LAND_MOTOR_RAMP_DOWN);
}

static void tripSafety(const char *reason) {
  if (mode == FS_TRIPPED) return;
  mode        = FS_TRIPPED;
  transitionPhase = PHASE_NONE;
  takeoffAttitudeProfileActive = false;
  modeReason  = reason;
  tripRampT   = 0.0f;
  tripStartM1 = curM1; tripStartM2 = curM2;
  tripStartM3 = curM3; tripStartM4 = curM4;
  Serial.printf("\n[SAFETY] %s\n", reason);
}

static bool armConditionsMet() {
  if (mode == FS_TRIPPED)          { modeReason = "da khoa, phai RESET"; return false; }
  if (mode != FS_DISARMED)         { modeReason = "khong o DISARMED";    return false; }
  if (otaActive)                   { modeReason = "OTA dang bat";        return false; }
  if (!controlWdtReady)            { modeReason = "watchdog chua san sang"; return false; }
  if (!espnowReady || !linkUp)     { modeReason = "chua co link sender"; return false; }
  if (!imuCalibrated)              { modeReason = "chua hieu chuan";     return false; }
  if (!altitudeNow.calibrated)     { modeReason = "cao do chua CAL";     return false; }
  if (!altitudeNow.rangeFresh)     { modeReason = "MTF01P khong san sang"; return false; }
  if (!altitudeNow.baroFresh)      { modeReason = "BMP388 khong san sang"; return false; }
  if (!altitudeNow.flowFresh)      { modeReason = "flow khong san sang"; return false; }
  if (!positionReferenceInitialized) {
    modeReason = "moc vi tri chua san sang"; return false;
  }
  if (!isfinite(positionForwardM) || !isfinite(positionRightM)) {
    modeReason = "vi tri khong huu han"; return false;
  }
  if (!isfinite(altitudeNow.altitudeM) ||
      !isfinite(altitudeNow.rangeAltitudeM) ||
      !isfinite(altitudeNow.baroAltitudeM)) {
    modeReason = "cao do khong huu han"; return false;
  }
  if (fabsf(altitudeNow.altitudeM) > 0.12f) {
    modeReason = "cao do dat chua ve 0"; return false;
  }
  if (!isfinite(pitch) || !isfinite(roll) || !isfinite(pitchRate) ||
      !isfinite(rollRate) || !isfinite(yawRate) || !isfinite(yawHeading)) {
    modeReason = "attitude khong huu han"; return false;
  }
  if (!isfinite(pitchOffset) || !isfinite(rollOffset) ||
      !isfinite(vibHoldX) || !isfinite(vibHoldY) || !isfinite(vibHoldZ)) {
    modeReason = "pre-arm khong huu han"; return false;
  }
  if (fabsf(pitchOffset) > LEVEL_OFFSET_MAX || fabsf(rollOffset) > LEVEL_OFFSET_MAX) {
    modeReason = "offset LEVEL qua lon"; return false;
  }
  if (fabsf(pitch) > ARM_MAX_ANGLE || fabsf(roll) > ARM_MAX_ANGLE) {
    modeReason = "chua nam ngang"; return false;
  }
  if (fabsf(pitchRate) > ARM_MAX_RATE || fabsf(rollRate) > ARM_MAX_RATE ||
      fabsf(yawRate) > ARM_MAX_RATE) {
    modeReason = "con dang rung/di chuyen"; return false;
  }
  // Rung/clip chan ARM: bat loi co khi truoc khi roi dat.
  if (vibHoldX > ARM_VIB_MAX || vibHoldY > ARM_VIB_MAX || vibHoldZ > ARM_VIB_MAX) {
    modeReason = "rung qua nguong"; return false;
  }
  if (clipHold > (uint32_t)ARM_CLIP_MAX) { modeReason = "accel bao hoa"; return false; }
  return true;
}

static void updateAutoArm(float dt) {
  if (!armRequested) { armHoldT = 0.0f; return; }
  if ((uint32_t)(millis() - armRequestMs) > 10000UL) {
    armRequested = false; armHoldT = 0.0f; modeReason = "ARM timeout"; return;
  }
  if (!armConditionsMet()) { armHoldT = 0.0f; return; }

  float before = armHoldT;
  armHoldT  += dt;
  modeReason = "dang xac nhan ARM";

  int a = (int)(ARM_CONFIRM_S - before);
  int b = (int)(ARM_CONFIRM_S - armHoldT);
  if (b < a && b >= 0) Serial.printf("[ARM] Tu dong arm sau %ds...\n", b + 1);

  if (armHoldT >= ARM_CONFIRM_S) {
    resetControllers();
    armRequested = false;
    armHoldT    = 0.0f;
    spoolRatio  = 0.0f;
    tripAngleT  = 0.0f;
    throttleCmd = IDLE_THROTTLE;
    mode        = FS_ARMED_IDLE;
    transitionPhase = PHASE_NONE;
    takeoffAttitudeProfileActive = false;
    modeReason  = "ARMED IDLE - cho TAKEOFF";
    armedIdleStartMs = millis();
    Serial.println("[ARM] ARMED IDLE - motor spool toi 1050us, cho TAKEOFF.");
    Serial.printf("[FLOW] Zero luc ARM X=%+.2f Y=%+.2f (raw cm/s tai 1 m).\n",
                  altitudeNow.flowBiasX, altitudeNow.flowBiasY);
#if YAW_DRIFT_COMP_ENABLE
    if (!yawDriftReported) {
      yawDriftReported = true;
      if (yawDriftStillS >= YAW_DRIFT_MIN_S)
        Serial.printf("[YAW] Bu troi %+.3f deg/s (do %.0fs dung yen).\n",
                      constrain(yawDriftDps, -YAW_DRIFT_MAX_DPS, YAW_DRIFT_MAX_DPS),
                      yawDriftStillS);
      else
        Serial.printf("[YAW] Chua du %.0fs dung yen; khong bu troi.\n", YAW_DRIFT_MIN_S);
    }
#endif
  }
}

static void disarmNow(const char *reason) {
  mode = FS_DISARMED; modeReason = reason; armRequested = false;
  spoolRatio = armHoldT = 0.0f; altitudeSetpointM = 0.0f;
  transitionPhase = PHASE_NONE; phaseElapsedS = 0.0f;
  takeoffElapsedS = liftoffConfirmS = takeoffFallConfirmS = landedConfirmS = 0.0f;
  takeoffLiftConfirmed = takeoffReachedClearance = false;
  takeoffGroundUnsafeS = takeoffAttitudeTransferS = 0.0f;
  takeoffAttitudeProfileActive = false;
  altitudeThrottleSlewF = (float)IDLE_THROTTLE;
  resetControllers();
  escWriteAll(IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE);
}

static void startLanding(bool failsafe, const char *reason) {
  // LAND lap lai khong duoc reset phase/timeout, va LAND thuong khong duoc ha
  // cap mot FAILSAFE dang hoat dong. Chi cho phep nang mot LANDING len FAILSAFE.
  if (mode == FS_LANDING || mode == FS_FAILSAFE) {
    if (failsafe && mode == FS_LANDING) {
      mode = FS_FAILSAFE;
      modeReason = reason;
      fsLanding = true;
      Serial.printf("[FAILSAFE] %s (giu nguyen phase landing)\n", reason);
    }
    return;
  }
  if (!airborne()) return;
  const FlightMode priorMode = mode;
  takeoffAttitudeProfileActive = false;
  mode = failsafe ? FS_FAILSAFE : FS_LANDING;
  modeReason = reason; fsLanding = failsafe;
  altitudeSetpointM = fmaxf(altitudeNow.altitudeM, 0.0f);
  altitudeVelocitySetpointMps = 0.0f;
  altitudeIntegral = altitudeCorrectionUs = 0.0f;
  // Giu dung output hien tai; clamp ve hover o desired path va di qua slew,
  // khong tao buoc giam ngay tai bien mode.
  altitudeThrottleSlewF = (float)throttleCmd;
  altitudeThrottleSlewLimited = false;
  landedConfirmS = 0.0f; blindLandStartMs = 0;
  landingStartMs = millis();
  if (priorMode == FS_TAKEOFF && !takeoffLiftConfirmed) {
    // Abort khi chua roi dat: khong chay altitude controller nhu dang airborne.
    beginLandingMotorRamp();
  } else {
    setTransitionPhase(landingNearGround() ? PHASE_LAND_GROUND_APPROACH :
                                             PHASE_LAND_CONTROLLED_DESCENT);
  }
  Serial.printf("[%s] %s\n", failsafe ? "FAILSAFE" : "LAND", reason);
}

// ============================================================================
// 13. ESP-NOW
//   song -> callback WiFi (prio 23, core 0) -> queue -> espnowTask (prio 24)
// ============================================================================

#if ESP_ARDUINO_VERSION >= ESP_ARDUINO_VERSION_VAL(3, 0, 0)
void onEspNowRecv(const esp_now_recv_info_t *info, const uint8_t *data, int len) {
  const uint8_t *mac = info->src_addr;
#else
void onEspNowRecv(const uint8_t *mac, const uint8_t *data, int len) {
#endif
#if ONLY_FROM_PEER
  if (memcmp(mac, peerMac, 6) != 0) return;
#endif
  if (len <= 0 || espnowQueue == NULL) return;

  EspNowMsg m;
  m.len = (len < ESPNOW_MSG_MAX - 1) ? len : ESPNOW_MSG_MAX - 1;
  memcpy(m.buf, data, m.len);

  // Timeout 0: khong bao gio duoc chan task WiFi.
  if (xQueueSend(espnowQueue, &m, 0) != pdTRUE) espnowLost = espnowLost + 1;
}

void espnowTask(void *arg) {
  (void)arg;
  EspNowMsg m;

  for (;;) {
    if (xQueueReceive(espnowQueue, &m, portMAX_DELAY) != pdTRUE) continue;
    if (m.len != (int)sizeof(ControlPacket)) { espnowBad = espnowBad + 1; continue; }
    ControlPacket p;
    memcpy(&p, m.buf, sizeof(p));
    const uint16_t expected = crc16Ccitt((const uint8_t *)&p, sizeof(p) - sizeof(p.crc));
    if (p.magic != CMD_MAGIC || p.ver != CMD_VER || p.crc != expected ||
        p.command > CMD_OLED_LIVE) {
      espnowBad = espnowBad + 1;
      continue;
    }

    // Chi packet dung magic/version/CRC moi duoc refresh watchdog link.
    espnowLastMs = millis();
    if (p.command == CMD_HEARTBEAT) { espnowPing = espnowPing + 1; continue; }
    const uint32_t now = millis();
    if (haveActionSequence && p.sequence == lastActionSequence &&
        p.command == lastActionCommand && (uint32_t)(now - lastActionMs) < 2000UL) continue;
    bool published = false;
    if (p.command == CMD_KILL) {
      // KILL duoc phep thay the moi action chua claim; no khong co payload phu.
      __atomic_store_n(&pendingCommand, (uint8_t)CMD_KILL, __ATOMIC_RELEASE);
      published = true;
    } else if (__atomic_load_n(&pendingCommand, __ATOMIC_ACQUIRE) == CMD_HEARTBEAT) {
      // Single producer ghi payload truoc, roi CAS release moi cong bo command.
      // Neu control/producer doi mailbox trong luc nay, packet lap lai se thu lai.
      // targetCm cua goi lenh khong dung: muc cao co dinh la ALT_TARGET_M.
      pendingHoverUs = p.hoverUs;
      uint8_t expected = CMD_HEARTBEAT;
      published = __atomic_compare_exchange_n(&pendingCommand, &expected, p.command,
                                               false, __ATOMIC_RELEASE,
                                               __ATOMIC_RELAXED);
    }
    if (published) {
      haveActionSequence = true;
      lastActionSequence = p.sequence;
      lastActionCommand = p.command;
      lastActionMs = now;
      lastCommand = p.command;
    }
    espnowRx = espnowRx + 1;
  }
}

static bool espnowInit() {
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
#if DRONE_FIXED_MAC
  if (esp_wifi_set_mac(WIFI_IF_STA, DRONE_STA_MAC) != ESP_OK)
    Serial.println("[ESPNOW] CANH BAO: khong dat duoc MAC co dinh; sua peerMac trong sender.");
#endif
  esp_wifi_set_channel(WIFI_CHANNEL, WIFI_SECOND_CHAN_NONE);

  Serial.printf("[ESPNOW] MAC board nay: %s\n", WiFi.macAddress().c_str());
  Serial.printf("[ESPNOW] Nhan tu      : %02X:%02X:%02X:%02X:%02X:%02X\n",
                peerMac[0], peerMac[1], peerMac[2], peerMac[3], peerMac[4], peerMac[5]);

  espnowQueue = xQueueCreate(ESPNOW_QUEUE_LEN, sizeof(EspNowMsg));
  if (espnowQueue == NULL) {
    Serial.println("[ESPNOW] LOI: khong cap duoc queue.");
    return false;
  }
  if (xTaskCreatePinnedToCore(espnowTask, "espnow", ESPNOW_TASK_STACK, NULL,
                              ESPNOW_TASK_PRIO, &espnowTaskH, ESPNOW_TASK_CORE) != pdPASS) {
    Serial.println("[ESPNOW] LOI: khong tao duoc task.");
    return false;
  }
  if (esp_now_init() != ESP_OK) {
    Serial.println("[ESPNOW] LOI: esp_now_init that bai.");
    return false;
  }
  if (esp_now_set_pmk(espnowPmk) != ESP_OK) {
    Serial.println("[ESPNOW] LOI: khong dat duoc PMK.");
    return false;
  }
  esp_now_register_recv_cb(onEspNowRecv);

  esp_now_peer_info_t peer;
  memset(&peer, 0, sizeof(peer));
  memcpy(peer.peer_addr, peerMac, 6);
  peer.channel = WIFI_CHANNEL;
  memcpy(peer.lmk, espnowLmk, ESP_NOW_KEY_LEN);
  peer.encrypt = true;
  if (esp_now_add_peer(&peer) != ESP_OK) {
    Serial.println("[ESPNOW] CANH BAO: khong them duoc peer.");
    return false;
  }

  Serial.printf("[ESPNOW] San sang. Protocol nhi phan v%d + CRC | hover %d..%d\n",
                CMD_VER, HOVER_MIN_ALLOWED, HOVER_MAX_ALLOWED);
  return true;
}

// Che do OTA. Chay tren core 0 de viec bat WiFi khong lam tre vong dieu khien.
// ESP-NOW van chay song song tren cung WIFI_CHANNEL nen link va KILL van con.
void otaTask(void *arg) {
  (void)arg;
  WiFi.mode(WIFI_AP_STA);
  if (!WiFi.softAP(OTA_AP_SSID, OTA_PASSWORD, WIFI_CHANNEL, 0, 1)) {
    Serial.println("[OTA] LOI: khong bat duoc WiFi AP. Khoi dong lai.");
    delay(200);
    ESP.restart();
  }
  ArduinoOTA.setHostname(OTA_HOSTNAME);
  ArduinoOTA.setPassword(OTA_PASSWORD);
  ArduinoOTA.onStart([]() {
    otaInProgress = true;
    escWriteAll(IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE);
    modeReason = "OTA dang nap";
    Serial.println("[OTA] Bat dau nhan firmware. ESC giu 1000us.");
  });
  ArduinoOTA.onProgress([](unsigned int done, unsigned int total) {
    static int lastPct = -1;
    const int pct = total ? (int)(100ULL * done / total) : 0;
    if (pct / 10 != lastPct / 10) { lastPct = pct; Serial.printf("[OTA] %d%%\n", pct); }
  });
  ArduinoOTA.onEnd([]() {
    Serial.println("[OTA] Nap xong. Khoi dong lai vao firmware moi.");
  });
  ArduinoOTA.onError([](ota_error_t e) {
    Serial.printf("[OTA] LOI %u. Firmware cu van giu nguyen. Co the nap lai.\n", (unsigned)e);
    otaInProgress = false;
    otaWindowStartMs = millis();
    modeReason = "OTA san sang, nap qua WiFi";
  });
  ArduinoOTA.begin();
  Serial.printf("[OTA] San sang. WiFi %s, IP %s, host %s. Het han sau %lus.\n",
                OTA_AP_SSID, WiFi.softAPIP().toString().c_str(), OTA_HOSTNAME,
                (unsigned long)(OTA_WINDOW_MS / 1000UL));
  for (;;) {
    ArduinoOTA.handle();
    if (!otaInProgress && (uint32_t)(millis() - otaWindowStartMs) > OTA_WINDOW_MS) {
      Serial.println("[OTA] Het thoi gian cho, khoi dong lai voi firmware hien tai.");
      delay(200);
      ESP.restart();
    }
    vTaskDelay(pdMS_TO_TICKS(10));
  }
}

// Xu ly command o core dieu khien. Task WiFi chi validate + ghi mailbox.
static void handlePendingCommand() {
  // Doc payload trong khi mailbox con occupied. Producer khong duoc sua payload
  // cua non-KILL cho den khi exchange claim xong; KILL khong dung payload nay.
  const uint8_t preview = __atomic_load_n(&pendingCommand, __ATOMIC_ACQUIRE);
  if (preview == CMD_HEARTBEAT) return;
  const uint16_t commandHoverUs = pendingHoverUs;
  // Claim + clear cung mot thao tac. Command producer publish sau exchange van
  // con trong mailbox, ke ca KILL, thay vi bi control xoa nham.
  const uint8_t command = __atomic_exchange_n(&pendingCommand,
                                               (uint8_t)CMD_HEARTBEAT,
                                               __ATOMIC_ACQUIRE);
  if (command == CMD_HEARTBEAT) return;

  switch (command) {
    case CMD_ARM:
      if (otaActive) {
        Serial.println("[CMD] ARM bi tu choi: dang o che do OTA. Nap xong hoac reset.");
      } else if (mode == FS_DISARMED) {
        armRequested = true; armRequestMs = millis(); armHoldT = 0.0f;
        Serial.println("[CMD] ARM - bat dau kiem tra pre-arm 2 giay.");
      }
      break;
    case CMD_TAKEOFF:
      if (mode == FS_ARMED_IDLE && altitudeNow.rangeFresh && altitudeNow.baroFresh &&
          altitudeNow.flowFresh && positionReferenceInitialized && linkUp &&
          fabsf(altitudeNow.altitudeM) <= 0.12f &&
          fabsf(pitch) <= ARM_MAX_ANGLE && fabsf(roll) <= ARM_MAX_ANGLE &&
          fabsf(pitchRate) <= ARM_MAX_RATE && fabsf(rollRate) <= ARM_MAX_RATE &&
          fabsf(yawRate) <= ARM_MAX_RATE) {
        if (HOVER_THROTTLE <= TAKEOFF_GROUND_TRANSITION_US) {
          Serial.printf("[CMD] TAKEOFF bi tu choi: hover %dus phai > moc ground %dus.\n",
                        HOVER_THROTTLE, TAKEOFF_GROUND_TRANSITION_US);
          break;
        }
        if (fmaxf(fabsf(pitch), fabsf(roll)) > TAKEOFF_GROUND_MAX_TILT_DEG) {
          Serial.printf("[CMD] TAKEOFF bi tu choi: mat nghieng P/R %.1f/%.1f vuot %.1f deg.\n",
                        pitch, roll, TAKEOFF_GROUND_MAX_TILT_DEG);
          break;
        }
        resetControllers();
        takeoffGroundPitchDeg = pitch; takeoffGroundRollDeg = roll;
        takeoffAttitudePitchSpDeg = pitch; takeoffAttitudeRollSpDeg = roll;
        pitchSetpoint = pitch; rollSetpoint = roll;
        lpf_preset(&pitchAxis.sp_lpf, pitchSetpoint);
        lpf_preset(&rollAxis.sp_lpf, rollSetpoint);
        takeoffGroundUnsafeS = takeoffAttitudeTransferS = 0.0f;
        takeoffAttitudeProfileActive = true;
        spoolRatio = 0.0f;
        // Bat dau tu output ARMED_IDLE that, khong nhay thang den vung luc nang.
        takeoffThrottleF = (float)constrain(throttleCmd, IDLE_THROTTLE, HOVER_THROTTLE);
        altitudeThrottleSlewF = takeoffThrottleF;
        altitudeSetpointM = fmaxf(0.0f, altitudeNow.altitudeM);
        takeoffGroundAltitudeM = altitudeNow.rangeFresh
                               ? altitudeNow.rangeAltitudeM
                               : altitudeNow.altitudeM;
        takeoffElapsedS = phaseElapsedS = liftoffConfirmS = takeoffFallConfirmS = 0.0f;
        holdConfirmS = landedConfirmS = 0.0f;
        takeoffLiftConfirmed = takeoffReachedClearance = false;
        flightStartMs = millis(); fsLanding = false;
        { static char _takeoffMsg[32];
          snprintf(_takeoffMsg, sizeof(_takeoffMsg), "tu cat canh den %.2fm", ALT_TARGET_M);
          mode = FS_TAKEOFF; modeReason = _takeoffMsg; }
        setTransitionPhase(takeoffThrottleF < (float)TAKEOFF_GROUND_TRANSITION_US
                           ? PHASE_TAKEOFF_SPOOL_UP
                           : PHASE_TAKEOFF_GROUND_TRANSITION);
        Serial.printf("[CMD] TAKEOFF -> ramp tu %.0fus: spool %.0fus/s, sau moc %dus %.0fus/s.\n",
                      takeoffThrottleF, TAKEOFF_SPOOL_RAMP_US_PER_S,
                      TAKEOFF_GROUND_TRANSITION_US, TAKEOFF_RAMP_US_PER_S);
        Serial.printf("[TAKEOFF] Capture attitude P/R %.2f/%.2f deg; ground motor <= base+%.0fus.\n",
                      takeoffGroundPitchDeg, takeoffGroundRollDeg,
                      TAKEOFF_GROUND_MOTOR_DELTA_US);
      } else Serial.println("[CMD] TAKEOFF bi tu choi: chua ARMED IDLE/range/link.");
      break;
    case CMD_LAND:
      startLanding(false, "lenh LAND tu sender");
      break;
    case CMD_DISARM:
      if (mode == FS_ARMED_IDLE || mode == FS_DISARMED) disarmNow("DISARM tu sender");
      else Serial.println("[CMD] DISARM bi tu choi khi dang bay; dung LAND hoac KILL.");
      break;
    case CMD_KILL:
      tripSafety("KILL khan cap tu sender");
      tripStartM1 = tripStartM2 = tripStartM3 = tripStartM4 = IDLE_THROTTLE;
      break;
    case CMD_SET_HOVER:
      if (mode == FS_DISARMED && commandHoverUs >= HOVER_MIN_ALLOWED &&
          commandHoverUs <= HOVER_MAX_ALLOWED) {
        hoverTarget = commandHoverUs;
        Serial.printf("[CMD] hover base=%u us\n", (unsigned)commandHoverUs);
      } else Serial.println("[CMD] HOVER bi tu choi: chi doi hop le khi DISARMED.");
      break;
    case CMD_OLED_LIVE:
      if (mode != FS_DISARMED) {
        Serial.println("[CMD] OLED LIVE bi tu choi: chi doi khi DISARMED.");
      } else {
        oledLive = !oledLive;
        Serial.println(oledLive
          ? "[OLED] LIVE BAT: OLED ve ca khi bay, BMP388 mat mot so mau."
          : "[OLED] LIVE TAT: OLED chi ve khi DISARMED/ARMED_IDLE.");
      }
      break;
    case CMD_OTA:
      if (otaActive) {
        Serial.println("[CMD] OTA da bat san.");
      } else if (mode != FS_DISARMED || armRequested) {
        Serial.println("[CMD] OTA bi tu choi: chi bat duoc khi DISARMED va khong dang ARM.");
      } else {
        otaActive = true;
        otaWindowStartMs = millis();
        modeReason = "OTA san sang, nap qua WiFi";
        if (xTaskCreatePinnedToCore(otaTask, "ota", OTA_TASK_STACK, NULL,
                                    OTA_TASK_PRIO, &otaTaskH, OTA_TASK_CORE) != pdPASS) {
          otaActive = false;
          modeReason = "OTA loi tao task";
          Serial.println("[OTA] LOI: khong tao duoc task OTA.");
        }
      }
      break;
    default: break;
  }
}

// Cap nhat link va base hover. Link mat khi airborne chi duoc phep dan den LAND.
static void updateThrottleAndLink(float dt) {
  uint32_t age = millis() - espnowLastMs;
  bool up = (espnowLastMs != 0) && (age < LINK_TIMEOUT_MS);
  if (up != linkUp) {
    linkUp = up;
    if (up) {
      Serial.println(linkEverUp ? "[LINK] DA KET NOI LAI." : "[LINK] Bat duoc NODE B.");
      linkEverUp = true;
    } else {
      Serial.println("[LINK] *** MAT KET NOI voi NODE B ***");
    }
  }

  handlePendingCommand();
  if (!linkUp) {
    armRequested = false;
    if (mode == FS_ARMED_IDLE) disarmNow("mat link khi ARMED IDLE");
    else if (mode == FS_TAKEOFF || mode == FS_ALT_HOLD)
      startLanding(true, "mat link sender");
  }
  if (mode == FS_ARMED_IDLE &&
      (uint32_t)(millis() - armedIdleStartMs) > ARMED_IDLE_TIMEOUT_MS)
    disarmNow("ARMED IDLE timeout");

  const float step = HOVER_SLEW_US_PER_S * dt;
  if (hoverSlewF < hoverTarget) hoverSlewF = fminf(hoverSlewF + step, (float)hoverTarget);
  else if (hoverSlewF > hoverTarget) hoverSlewF = fmaxf(hoverSlewF - step, (float)hoverTarget);

  HOVER_THROTTLE = (int)lroundf(hoverSlewF);

  int band = throttleBandFor(HOVER_THROTTLE);
  if (band != throttleBand) {
    throttleBand = band;
    // throttleBand la headroom cua mixer, khong phai gain/output limit PID.
    // Gan truc tiep throttle band da vo hieu hoa RATE_OUT_LIMIT
    // khai bao luc init va tao chenh motor rat lon.
    const float prLimit = fminf((float)band, RATE_OUT_LIMIT);
    const float yawLimit = fminf((float)band, YAW_RATE_OUT_LIMIT);
    pitchAxis.rate.out_limit = prLimit;
    rollAxis.rate.out_limit  = prLimit;
    yawRatePid.out_limit     = yawLimit;
  }
}

// ============================================================================
// 14. TELEMETRY - seqlock giua core 1 (ghi) va core 0 (doc)
// ============================================================================

static inline uint16_t telemSat16(uint32_t v) {
  return (v > 65535UL) ? (uint16_t)65535 : (uint16_t)v;
}

static void telemPublish() {
  const float accWAvg = accWCount ? (accWSum / (float)accWCount) : 1.0f;

  telemSeq = telemSeq + 1;                 // -> le: dang ghi
  __sync_synchronize();

  telemShared.magic = TELEM_MAGIC;
  telemShared.ver   = TELEM_VER;
  telemShared.mode  = (uint8_t)mode;
  telemShared.flags = (uint8_t)((linkUp        ? 0x01 : 0) |
                                (loopOverrun   ? 0x02 : 0) |
                                (imuCalibrated ? 0x04 : 0) |
                                (clipCount     ? 0x08 : 0) |
                                (espnowReady   ? 0x10 : 0) |
                                (altitudeNow.flowFresh ? 0x20 : 0) |
                                (positionHoldActive    ? 0x40 : 0));
  telemShared.ms     = millis();
  telemShared.loopHz = loopHz;
  telemShared.seq    = ++telemCount;

  telemShared.pitch = pitch; telemShared.roll = roll; telemShared.yaw = yawHeading;
  telemShared.pitchRate = pitchRate; telemShared.rollRate = rollRate; telemShared.yawRate = yawRate;
  telemShared.outP = lastP; telemShared.outR = lastR; telemShared.outY = lastY;

  telemShared.iPitch = pitchAxis.rate.integral;
  telemShared.iRoll  = rollAxis.rate.integral;
  telemShared.iYaw   = yawRatePid.integral;

  telemShared.biasX = ahrs.bx * RAD_TO_DEG;
  telemShared.biasY = ahrs.by * RAD_TO_DEG;
  telemShared.biasZ = ahrs.bz * RAD_TO_DEG;

  telemShared.calBiasX = gyroBiasX; telemShared.calBiasY = gyroBiasY; telemShared.calBiasZ = gyroBiasZ;
  telemShared.pitchOffset = pitchOffset; telemShared.rollOffset = rollOffset;

  telemShared.vibX = vibX; telemShared.vibY = vibY; telemShared.vibZ = vibZ;
  telemShared.accW = accWAvg;
  // 255 = ho tro goc da tat vi flow va IMU mau thuan (FLOW_AID_FAULT_*).
  telemShared.flowAidPct = flowAidFault ? 255 : accWCount
    ? (uint8_t)((flowAidActiveCount * 100UL + accWCount / 2) / accWCount) : 0;

  // Thu motor bang tay: gui gia tri tinh (motor khong quay), reason "THU MOTOR (ao)".
  const bool preview = mode == FS_DISARMED && motorPreviewLocked;
  telemShared.m1 = (int16_t)(preview ? motorPreviewM1 : curM1);
  telemShared.m2 = (int16_t)(preview ? motorPreviewM2 : curM2);
  telemShared.m3 = (int16_t)(preview ? motorPreviewM3 : curM3);
  telemShared.m4 = (int16_t)(preview ? motorPreviewM4 : curM4);

  telemShared.throttle    = (int16_t)(preview ? motorPreviewThrottle : throttleCmd);
  telemShared.hover       = (int16_t)HOVER_THROTTLE;
  telemShared.hoverTarget = (int16_t)hoverTarget;

  telemShared.clip = telemSat16(clipCount);
  telemShared.rx   = telemSat16(espnowRx);
  telemShared.bad  = telemSat16(espnowBad);
  telemShared.lost = telemSat16(espnowLost);

  const char *reasonText = preview ? "THU MOTOR (ao)" : modeReason;
  strncpy(telemShared.reason, reasonText ? reasonText : "", sizeof(telemShared.reason) - 1);
  telemShared.reason[sizeof(telemShared.reason) - 1] = '\0';

  telemShared.altitudeM = altitudeNow.altitudeM;
  telemShared.verticalSpeedMps = altitudeNow.verticalSpeedMps;
  telemShared.altitudeSetpointM = preview ? motorPreviewRefAltM : altitudeSetpointM;
  telemShared.rangeAltitudeM = altitudeNow.rangeAltitudeM;
  telemShared.baroAltitudeM = altitudeNow.baroAltitudeM;
  telemShared.altitudeCorrectionUs = (int16_t)lroundf(altitudeCorrectionUs);
  telemShared.rangeAgeMs = telemSat16(altitudeNow.rangeAgeMs);
  telemShared.baroAgeMs = telemSat16(altitudeNow.baroAgeMs);
  telemShared.altitudeSource = altitudeNow.source;
  telemShared.rangeStrength = altitudeNow.rangeStrength;
  telemShared.lastCommand = lastCommand;
  telemShared.transitionPhase = (uint8_t)transitionPhase;
  telemShared.flowForwardMps = altitudeNow.flowForwardMps;
  telemShared.flowRightMps = altitudeNow.flowRightMps;
  telemShared.positionForwardM = preview ? positionForwardM - motorPreviewRefForwardM
                                         : positionForwardM;
  telemShared.positionRightM = preview ? positionRightM - motorPreviewRefRightM
                                       : positionRightM;
  telemShared.positionPitchDeg = preview ? motorPreviewTiltPitchDeg : positionPitchDeg;
  telemShared.positionRollDeg = preview ? motorPreviewTiltRollDeg : positionRollDeg;
  telemShared.flowAgeMs = telemSat16(altitudeNow.flowAgeMs);
  telemShared.flowQuality = altitudeNow.flowQuality;
  telemShared.flowAidPitchDeci = (int8_t)constrain(lroundf(flowAidErrPDeg * 10.0f), -127L, 127L);
  telemShared.flowAidRollDeci = (int8_t)constrain(lroundf(flowAidErrRDeg * 10.0f), -127L, 127L);
  telemShared.altitudeVelocitySetpointMps = altitudeVelocitySetpointMps;
  telemShared.altitudeIntegralUs = altitudeIntegral;
  telemShared.configSignature = FLIGHT_CONFIG_SIGNATURE;
  telemShared.controlDtUs = telemSat16(controlDtUs);
  telemShared.controlDtMaxUs = telemSat16(controlDtMaxUs);
  telemShared.controlOverruns = telemSat16(controlOverrunCount);
  telemShared.mtfRateHz10 = altitudeNow.mtfRateHz10;
  telemShared.mtfGapMaxUs = altitudeNow.mtfGapMaxUs;
  telemShared.bmpRateHz10 = altitudeNow.bmpRateHz10;
  telemShared.bmpReadMaxUs = altitudeNow.bmpReadMaxUs;
  telemShared.auxWaitMaxUs = altitudeNow.auxWaitMaxUs;
  telemShared.altitudeGapMaxUs = altitudeNow.altitudeGapMaxUs;
  telemShared.uartBacklogMax = altitudeNow.uartBacklogMax;
  telemShared.mtfBadCrc = altitudeNow.mtfBadCrc;
  telemShared.mtfStale = altitudeNow.mtfStale;
  telemShared.bmpReadFail = altitudeNow.bmpReadFail;
  telemShared.auxLockMiss = altitudeNow.auxLockMiss;

  __sync_synchronize();
  telemSeq = telemSeq + 1;                 // -> chan: ban chup lanh lan

  // Giu lai ban cuoi cho armConditionsMet truoc khi xoa bo tich luy.
  vibHoldX = vibX; vibHoldY = vibY; vibHoldZ = vibZ;
  clipHold = clipCount;

  vibX = vibY = vibZ = 0.0f;
  accWSum = 0.0f; accWCount = 0; clipCount = 0; flowAidActiveCount = 0;
}

static bool telemRead(TelemPacket *out) {
  for (int i = 0; i < 4; i++) {
    uint32_t s1 = telemSeq;
    if (s1 & 1u) continue;
    __sync_synchronize();
    *out = telemShared;
    __sync_synchronize();
    if (telemSeq == s1) return true;
  }
  return false;
}

void telemTask(void *arg) {
  (void)arg;
  TelemPacket p;
  const TickType_t period = pdMS_TO_TICKS(1000 / TELEM_HZ);
  TickType_t last = xTaskGetTickCount();

  for (;;) {
    vTaskDelayUntil(&last, period);
    if (!espnowReady) continue;
    if (!telemRead(&p)) continue;
    if (esp_now_send(peerMac, (const uint8_t *)&p, sizeof(p)) == ESP_OK) telemTxOk = telemTxOk + 1;
    else                                                                 telemTxFail = telemTxFail + 1;
  }
}

// ============================================================================
// 15. OLED - task rieng tren core 0 (display() chan ~29ms)
// ============================================================================

#if ENABLE_OLED

static const char *flightModeName(FlightMode m) {
  switch (m) {
    case FS_ARMED_IDLE: return "IDLE";
    case FS_TAKEOFF: return "TKOF";
    case FS_ALT_HOLD: return "HOLD";
    case FS_LANDING: return "LAND";
    case FS_FAILSAFE: return "FAIL";
    case FS_TRIPPED: return "SAFE";
    default: return "DISA";
  }
}

// Rut gon modeReason thanh ma <= 20 ky tu de biet dung nguyen nhan tren OLED.
static const char *oledReasonName(const char *reason) {
  if (!reason) return "UNKNOWN";
  if (strstr(reason, "OTA dang nap"))         return "OTA UPLOADING";
  if (strstr(reason, "OTA"))                  return "OTA READY";
  if (strstr(reason, "watchdog"))             return "WATCHDOG FAIL";
  if (strstr(reason, "mat link"))             return "LINK LOST";
  if (strstr(reason, "MTF01P mat"))           return "MTF LOST/STALE";
  if (strstr(reason, "vuot tran cao"))        return "OVER ALT MAX";
  if (strstr(reason, "qua thoi gian bay"))    return "FLIGHT TIMEOUT";
  if (strstr(reason, "khong phat hien"))      return "NO LIFT";
  if (strstr(reason, "takeoff timeout"))      return "TAKEOFF TIMEOUT";
  if (strstr(reason, "blind landing"))        return "NO ALT SENSOR";
  if (strstr(reason, "landing timeout"))      return "LAND TIMEOUT";
  if (strstr(reason, "KILL"))                 return "KILL COMMAND";
  if (strstr(reason, "Sai so goc"))           return "ATTITUDE ERROR";
  if (strstr(reason, "Goc NaN"))              return "ATTITUDE NAN";
  if (strstr(reason, "Attitude khong"))       return "ATTITUDE INVALID";
  if (strstr(reason, "MPU6050"))              return "MPU LOST";
  if (strstr(reason, "BMP388"))               return "BMP NOT READY";
  if (strstr(reason, "MTF01P khong"))         return "MTF NOT READY";
  if (strstr(reason, "flow khong"))           return "FLOW NOT READY";
  if (strstr(reason, "moc vi tri"))           return "POS ORIGIN WAIT";
  if (strstr(reason, "vi tri khong"))         return "POSITION INVALID";
  if (strstr(reason, "cao do chua CAL"))      return "ALT NOT CAL";
  if (strstr(reason, "chua co link"))         return "NO SENDER LINK";
  if (strstr(reason, "chua hieu chuan"))      return "IMU NOT CAL";
  if (strstr(reason, "cao do dat"))           return "GROUND NOT ZERO";
  if (strstr(reason, "nam ngang") || strstr(reason, "LEVEL")) return "NOT LEVEL";
  if (strstr(reason, "rung") || strstr(reason, "di chuyen")) return "MOVING/VIBRATION";
  if (strstr(reason, "bao hoa"))              return "ACCEL CLIPPED";
  if (strstr(reason, "ARM timeout"))           return "ARM TIMEOUT";
  if (strstr(reason, "da khoa"))               return "SAFETY LOCKED";
  if (strstr(reason, "failsafe landed"))       return "FAILSAFE LANDED";
  if (strstr(reason, "landed"))                return "LANDED";
  if (strstr(reason, "lenh LAND"))             return "LAND COMMAND";
  if (strstr(reason, "ARMED IDLE"))            return "WAIT TAKEOFF";
  if (strstr(reason, "xac nhan ARM"))          return "PREARM CHECK";
  if (strstr(reason, "tu cat canh"))           return "TAKEOFF";
  if (strstr(reason, "ALT HOLD"))              return "NORMAL";
  if (strstr(reason, "cho lenh ARM"))          return "WAIT ARM";
  if (strstr(reason, "mat flow"))              return "FLOW LOST";
  if (strstr(reason, "position/flow"))         return "POS UNSAFE";
  if (strstr(reason, "ground tilt") || strstr(reason, "ground attitude")) return "GROUND TILT/RATE";
  if (strstr(reason, "roi xuong"))             return "FALL ON TAKEOFF";
  return "SEE TERMINAL";
}

static const char *oledActionName(FlightMode mode) {
  if (otaActive) return "UPLOAD VIA WIFI";
  switch (mode) {
    case FS_FAILSAFE:  return "SLOW LAND";
    case FS_TRIPPED:   return "RESET REQUIRED";
    case FS_LANDING:   return "SLOW LAND";
    case FS_TAKEOFF:   return "CLIMB";
    case FS_ALT_HOLD:  return "HOLD";
    case FS_ARMED_IDLE:return "2=TAKEOFF";
    default:           return "CHECK THEN 1=ARM";
  }
}

static inline void oledPublish() {
  oledSeq = oledSeq + 1;
  __sync_synchronize();
  oledShared.altitudeM = altitudeNow.altitudeM;
  oledShared.altitudeSetpointM = altitudeSetpointM;
  oledShared.verticalSpeedMps = altitudeNow.verticalSpeedMps;
  oledShared.flowForwardMps = altitudeNow.flowForwardMps;
  oledShared.flowRightMps = altitudeNow.flowRightMps;
  oledShared.positionForwardM = positionForwardM;
  oledShared.positionRightM = positionRightM;
  oledShared.throttle = throttleCmd;
  oledShared.altitudeSource = altitudeNow.source;
  oledShared.flowQuality = altitudeNow.flowQuality;
  oledShared.mode = mode;
  oledShared.linkUp = linkUp;
  oledShared.flowFresh = altitudeNow.flowFresh;
  oledShared.positionHoldActive = positionHoldActive;
  oledShared.reason = modeReason;
  oledShared.pitch = pitch;
  oledShared.roll = roll;
  oledShared.yaw = yawHeading;
  oledShared.m1 = curM1; oledShared.m2 = curM2;
  oledShared.m3 = curM3; oledShared.m4 = curM4;
  oledShared.phase = (uint8_t)transitionPhase;
  oledShared.flowTestForwardM = flowTestForwardM;
  oledShared.flowTestRightM = flowTestRightM;
  oledShared.flowTestLifted = flowTestLifted;
  oledShared.previewLocked = mode == FS_DISARMED && motorPreviewLocked;
  oledShared.previewOffForwardM = motorPreviewOffForwardM;
  oledShared.previewOffRightM = motorPreviewOffRightM;
  oledShared.previewOffAltM = motorPreviewOffAltM;
  oledShared.previewOffYawDeg = motorPreviewOffYawDeg;
  oledShared.previewTiltPitchDeg = motorPreviewTiltPitchDeg;
  oledShared.previewTiltRollDeg = motorPreviewTiltRollDeg;
  oledShared.previewYawOut = lastY;
  oledShared.previewM1 = motorPreviewM1; oledShared.previewM2 = motorPreviewM2;
  oledShared.previewM3 = motorPreviewM3; oledShared.previewM4 = motorPreviewM4;
  oledShared.previewThrottle = motorPreviewThrottle;
  oledShared.previewThrottleDelta = motorPreviewThrottle - HOVER_THROTTLE;
  __sync_synchronize();
  oledSeq = oledSeq + 1;
}

static bool oledRead(OledSnap *out) {
  for (int i = 0; i < 4; i++) {
    uint32_t s1 = oledSeq;
    if (s1 & 1u) continue;
    __sync_synchronize();
    *out = oledShared;
    __sync_synchronize();
    if (oledSeq == s1) return true;
  }
  return false;
}

// Mot dong chu to (10 ky tu): chieu theo dau, roi do lon quang duong (m).
static void oledFlowTestLine(char *buf, size_t n, float meters,
                             const char *positiveWord, const char *negativeWord) {
  const float mag = fminf(fabsf(meters), 9.99f);
  const char *word = fabsf(meters) < FLOW_TEST_SHOW_MIN_M ? "----"
                   : (meters > 0.0f ? positiveWord : negativeWord);
  snprintf(buf, n, "%s %4.2fm", word, mag);
}

// Chu 4 ky tu theo dau cua v; nho hon minAbs thi "----".
static const char *oledDirWord(float v, const char *positiveWord, const char *negativeWord,
                               float minAbs) {
  return fabsf(v) < minAbs ? "----" : (v > 0.0f ? positiveWord : negativeWord);
}

void oledTask(void *arg) {
  (void)arg;
  if (!auxI2cMutex) {
    oledOK = false;
    Serial.println("[OLED] Tat task: AUX mutex khong ton tai.");
    vTaskDelete(NULL);
    return;
  }
  Serial.printf("[SCHED] oled core=%d prio=%u\n", xPortGetCoreID(),
                (unsigned)uxTaskPriorityGet(NULL));
  OledSnap s;
  for (;;) {
    if (oledRead(&s) && oledOK && s.mode == FS_DISARMED && s.previewLocked) {
      // Trang thu motor. Moi dong: lech so voi moc -> lenh keo ve.
      // Goc lenh duong (ngoc mui) lam drone lui ve sau nen ghi LUI.
      char line[24];
      display.clearDisplay();
      display.setCursor(0, 0);
      display.setTextSize(1);
      snprintf(line, sizeof(line), "THU MOTOR ao  Q:%3u", (unsigned)s.flowQuality);
      display.println(line);
      snprintf(line, sizeof(line), "%s%3.0fcm->%s%4.1f",
               oledDirWord(s.previewOffForwardM, "TIEN", "LUI ", 0.02f),
               fminf(fabsf(s.previewOffForwardM) * 100.0f, 999.0f),
               oledDirWord(s.previewTiltPitchDeg, "LUI ", "TIEN", 0.05f),
               fminf(fabsf(s.previewTiltPitchDeg), 99.9f));
      display.println(line);
      snprintf(line, sizeof(line), "%s%3.0fcm->%s%4.1f",
               oledDirWord(s.previewOffRightM, "PHAI", "TRAI", 0.02f),
               fminf(fabsf(s.previewOffRightM) * 100.0f, 999.0f),
               oledDirWord(s.previewTiltRollDeg, "PHAI", "TRAI", 0.05f),
               fminf(fabsf(s.previewTiltRollDeg), 99.9f));
      display.println(line);
      snprintf(line, sizeof(line), "%s%3.0fcm->GA%+5d",
               oledDirWord(s.previewOffAltM, "CAO ", "THAP", 0.01f),
               fminf(fabsf(s.previewOffAltM) * 100.0f, 999.0f), s.previewThrottleDelta);
      display.println(line);
      snprintf(line, sizeof(line), "XOAY%+4.0fd->Y%+5.0f",
               constrain(s.previewOffYawDeg, -999.0f, 999.0f),
               constrain(s.previewYawOut, -9999.0f, 9999.0f));
      display.println(line);
      snprintf(line, sizeof(line), "M1 %4d    M2 %4d", s.previewM1, s.previewM2);
      display.println(line);
      snprintf(line, sizeof(line), "M4 %4d    M3 %4d", s.previewM4, s.previewM3);
      display.println(line);
      snprintf(line, sizeof(line), "P%+5.1f R%+5.1f G%4d", s.pitch, s.roll, s.previewThrottle);
      display.print(line);
      if (xSemaphoreTake(auxI2cMutex, 0) == pdTRUE) {
        display.display();
        xSemaphoreGive(auxI2cMutex);
      }
    } else if (oledRead(&s) && oledOK && s.mode == FS_DISARMED && s.flowTestLifted) {
      // Trang thu dau flow: chu to, chieu viet bang chu de khoi nham dau.
      char line[24];
      display.clearDisplay();
      display.setCursor(0, 0);
      display.setTextSize(1);
      snprintf(line, sizeof(line), "THU DAU FLOW  Q:%3u", (unsigned)s.flowQuality);
      display.println(line);
      display.setTextSize(2);
      oledFlowTestLine(line, sizeof(line), s.flowTestForwardM, "TIEN", "LUI ");
      display.println(line);
      oledFlowTestLine(line, sizeof(line), s.flowTestRightM, "PHAI", "TRAI");
      display.println(line);
      display.setTextSize(1);
      snprintf(line, sizeof(line), "v %+.2f/%+.2f m/s%s", s.flowForwardMps, s.flowRightMps,
               s.flowFresh ? "" : " X");
      display.println(line);
      display.println("Mui->TIEN Phai->PHAI");
      display.print("Yen 1s: THU MOTOR");
      if (xSemaphoreTake(auxI2cMutex, 0) == pdTRUE) {
        display.display();
        xSemaphoreGive(auxI2cMutex);
      }
    } else if (oledLive && oledRead(&s) && oledOK) {
      // Trang truc tiep. Bo tri motor theo vi tri that: hang tren la mui.
      char line[24];
      display.clearDisplay();
      display.setCursor(0, 0);
      display.setTextSize(1);
      snprintf(line, sizeof(line), "LIVE %-8.8s T%4d", flightModeName(s.mode), s.throttle);
      display.println(line);
      snprintf(line, sizeof(line), "Z%5.2f SP%5.2f %s", s.altitudeM, s.altitudeSetpointM,
               s.linkUp ? "L" : "X");
      display.println(line);
      snprintf(line, sizeof(line), "P%+5.1f R%+5.1f", s.pitch, s.roll);
      display.println(line);
      snprintf(line, sizeof(line), "Y%+6.1f VZ%+5.2f", s.yaw, s.verticalSpeedMps);
      display.println(line);
      snprintf(line, sizeof(line), "M1 %4d  M2 %4d", s.m1, s.m2);
      display.println(line);
      snprintf(line, sizeof(line), "M4 %4d  M3 %4d", s.m4, s.m3);
      display.println(line);
      snprintf(line, sizeof(line), "%-14.14s%s", transitionPhaseName((TransitionPhase)s.phase),
               s.positionHoldActive ? " H" : (s.flowFresh ? " F" : " -"));
      display.println(line);
      display.print(oledReasonName(s.reason));
      if (xSemaphoreTake(auxI2cMutex, 0) == pdTRUE) {
        display.display();
        xSemaphoreGive(auxI2cMutex);
      }
    } else if (oledRead(&s) && oledOK &&
        (s.mode == FS_DISARMED || s.mode == FS_ARMED_IDLE)) {
      display.clearDisplay();
      display.setCursor(0, 0);
      display.setTextSize(1);

      // 1) Mode/link/throttle: phat hien failsafe va theo doi ramp 1350 -> hover.
      display.print(flightModeName(s.mode));
      display.print(s.linkUp ? " L " : " X ");
      display.print("T:"); display.println(s.throttle);

      // 2) Cao do hien tai / setpoint.
      display.print("Z:"); display.print(s.altitudeM, 2);
      display.print(" SP:"); display.println(s.altitudeSetpointM, 2);

      // 3) Van toc dung + nguon fused/MTF/BMP/coast/none.
      display.print("VZ:"); display.print(s.verticalSpeedMps, 2);
      display.print(" SRC:");
      display.println(s.altitudeSource == ALT_SOURCE_FUSED ? "F" :
                      s.altitudeSource == ALT_SOURCE_MTF ? "M" :
                      s.altitudeSource == ALT_SOURCE_BARO ? "B" :
                      s.altitudeSource == ALT_SOURCE_COAST ? "C" : "-");

      // 4) Van toc flow forward/right va quality.
      display.print("F:"); display.print(s.flowForwardMps, 2);
      display.print("/"); display.print(s.flowRightMps, 2);
      display.print(" Q:"); display.println(s.flowQuality);

      // 5) Vi tri drift forward/right; H chi khi controller da khoa that su.
      display.print("P:"); display.print(s.positionForwardM, 2);
      display.print("/"); display.print(s.positionRightM, 2);
      display.println(s.positionHoldActive ? " H" : (s.flowFresh ? " F" : " -"));

      // 6-7) Nguyen nhan + hanh dong: FAIL/SAFE khong con la ma mo ho.
      display.print("WHY:"); display.println(oledReasonName(s.reason));
      display.print("ACT:"); display.print(oledActionName(s.mode));
      if (xSemaphoreTake(auxI2cMutex, 0) == pdTRUE) {
        display.display();
        xSemaphoreGive(auxI2cMutex);
      }
    }
    vTaskDelay(pdMS_TO_TICKS(OLED_MS));
  }
}
#endif

// ============================================================================
// 16. CHAN DOAN SERIAL
// ============================================================================

#if TELEM_SERIAL
static void printTelemetry() {
  Serial.printf("%s T:%d %dHz | P:%.1f R:%.1f Yr:%.1f | o:%.0f,%.0f,%.0f | M:%d %d %d %d",
                (mode != FS_DISARMED && mode != FS_TRIPPED) ? "ARM " : "IDLE",
                throttleCmd, loopHz, pitch, roll, yawRate,
                lastP, lastR, lastY, curM1, curM2, curM3, curM4);
  Serial.printf(" | I:%.1f,%.1f B:%.2f,%.2f | V:%.2f/%.2f/%.2f C:%u",
                pitchAxis.rate.integral, rollAxis.rate.integral,
                ahrs.bx * RAD_TO_DEG, ahrs.by * RAD_TO_DEG,
                telemShared.vibX, telemShared.vibY, telemShared.vibZ, telemShared.clip);
  Serial.printf(" | H:%d %s/%u", HOVER_THROTTLE, linkUp ? "LINK" : "MAT-KN", espnowRx);
  if (fsLanding)    Serial.print(" [FAILSAFE-LAND]");
  if (loopOverrun)  Serial.print(" [overrun]");
  if (IMU_DRDY_ENABLE && !imuDrdyActive) Serial.print(" [IMU-TIMER]");
  if (imuDrdySkipped) Serial.printf(" [skip %lu]", (unsigned long)imuDrdySkipped);
  if (!airborne()) Serial.printf(" [%s]", modeReason);
  Serial.println();
}
#else
static inline void printTelemetry() {}
#endif

// ============================================================================
// 17. SETUP
// ============================================================================

void setup() {
  Serial.setTxBufferSize(SERIAL_TX_BUFFER);
  Serial.begin(115200);
  delay(200);
  Serial.println("\n=== DRONE_ALT_HOLD_1M (ESP32-S3) ===");
  Serial.printf("[BUILD] %s %s cfg=0x%08lX telem=v%u/%uB\n",
                __DATE__, __TIME__, (unsigned long)FLIGHT_CONFIG_SIGNATURE,
                (unsigned)TELEM_VER, (unsigned)sizeof(TelemPacket));
  Serial.printf("[SCHED] setup/loop core=%d prio=%u\n", xPortGetCoreID(),
                (unsigned)uxTaskPriorityGet(NULL));
  if (esp_reset_reason() == ESP_RST_SW && controlWdtResetMagic == CONTROL_WDT_MAGIC)
    Serial.printf("[WDT] Lan chay truoc bi reset: vong dieu khien treo qua %lums.\n",
                  (unsigned long)CONTROL_WDT_TIMEOUT_MS);
  controlWdtResetMagic = 0;

  // Tao xung idle truoc moi duong allocation/task co the dung han. Neu khoi tao
  // sau do that bai, ESC van nhan 1000 us thay vi de chan floating/khong xung.
  escInitTimer();
  escAttach(ESC_PIN_M1, ESC_CH_M1);
  escAttach(ESC_PIN_M2, ESC_CH_M2);
  escAttach(ESC_PIN_M3, ESC_CH_M3);
  escAttach(ESC_PIN_M4, ESC_CH_M4);
  escWriteAll(IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE);

  auxI2cMutex = xSemaphoreCreateMutex();
  if (!auxI2cMutex)
    Serial.println("[AUX] CANH BAO: khong tao duoc mutex; BMP tiep tuc, OLED bi tat.");
  I2C_AUX.begin(AUX_SDA, AUX_SCL, AUX_FREQ);
  I2C_AUX.setTimeOut(10);
  bmpReady = beginBmp388();
  if (bmpReady)
    Serial.printf("[BMP388] OK @0x%02X chip=%s, NORMAL 50Hz P x8 T x1 IIR 7\n", bmpAddress,
                  bmpChipId == 0x60 ? "BMP390" : "BMP388");
  else
    Serial.println("[BMP388] KHONG TIM THAY");
  // Phai dat truoc begin(); gia tri giu nguyen qua end()/begin() khi mo lai UART.
  MTFSerial.setRxBufferSize(MTF_RX_BUFFER);
  MTFSerial.begin(MTF_BAUD, SERIAL_8N1, MTF_RX_PIN, MTF_TX_PIN);
  Serial.println("[MTF01P] UART1 115200, protocol phai la Micolink.");

#if ENABLE_OLED
  oledOK = auxI2cMutex && display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR);
  if (oledOK) {
    // Mach v4 cam OLED xoay 180 do (hang chan o mep duoi).
    display.setRotation(OLED_ROTATION);
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    display.setTextSize(1);
    display.setCursor(0, 0);
    display.println("Khoi dong...");
    display.display();
  } else if (auxI2cMutex) {
    Serial.println("[WARN] Khong tim thay OLED.");
  } else {
    Serial.println("[OLED] Da tat vi AUX mutex khong san sang.");
  }
#endif

  if (xTaskCreatePinnedToCore(altitudeTask, "altitude", ALT_TASK_STACK, NULL,
                              ALT_TASK_PRIO, &altitudeTaskH, ALT_TASK_CORE) != pdPASS) {
    Serial.println("[FATAL] Khong tao duoc altitude task.");
    while (true) delay(500);
  }

  espnowReady = espnowInit();

  Wire.begin(MPU_SDA, MPU_SCL, MPU_FREQ);
  Wire.setTimeOut(5);
  if (!mpuInit()) {
    Serial.println("[FATAL] Khong tim thay MPU6050!");
    escWriteAll(IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE);
    while (true) delay(500);
  }
  Wire.setClock(MPU_FREQ);

  // Ngan sach thoi gian doc IMU: vuot 80% chu ky thi phai giam IMU_OVERSAMPLE.
  {
    uint32_t tSum = 0, tMax = 0;
    int nOk = 0;
    for (int i = 0; i < 50; i++) {
      ImuSample s;
      uint32_t t0 = micros();
      bool ok = mpuReadRaw(&s);
      uint32_t d = micros() - t0;
      if (ok) { tSum += d; if (d > tMax) tMax = d; nOk++; }
      delayMicroseconds(500);
    }
    if (nOk) {
      Serial.printf("[IMU] doc %luus TB / %luus dinh | ngan sach %luus\n",
                    (unsigned long)(tSum / nOk), (unsigned long)tMax, (unsigned long)SAMPLE_US);
      if (tMax * 5 > SAMPLE_US * 4)
        Serial.println("[IMU] CANH BAO: doc IMU chiem >80% chu ky - giam IMU_OVERSAMPLE.");
    }
  }

  lpf_init(&lpfPitchRate, GYRO_LPF_HZ,     LPF_ORDER_2);
  lpf_init(&lpfRollRate,  GYRO_LPF_HZ,     LPF_ORDER_2);
  lpf_init(&lpfYawRate,   GYRO_YAW_LPF_HZ, LPF_ORDER_2);
  lpf_init(&lpfAccX,      ACC_LPF_HZ,      LPF_ORDER_1);
  lpf_init(&lpfAccY,      ACC_LPF_HZ,      LPF_ORDER_1);
  lpf_init(&lpfAccZ,      ACC_LPF_HZ,      LPF_ORDER_1);

  cascaded_init(&pitchAxis, PITCH_ANGLE_KP, PITCH_RATE_KP, PITCH_RATE_KI, PITCH_RATE_KD);
  cascaded_init(&rollAxis,  ROLL_ANGLE_KP,  ROLL_RATE_KP,  ROLL_RATE_KI,  ROLL_RATE_KD);
  pid_init(&yawRatePid, YAW_RATE_KP, YAW_RATE_KI, YAW_RATE_KD,
           YAW_RATE_OUT_LIMIT, RATE_I_LIMIT_YAW, DTERM_LPF_HZ);

  madgwick_init(&ahrs, MADGWICK_BETA, MADGWICK_ZETA);
  accumReset(&imuAcc);

  if (!calibrateImu()) {
    Serial.println("[FATAL] Hieu chuan that bai - dung han.");
    while (true) delay(500);
  }

#if ENABLE_OLED
  if (oledOK &&
      xTaskCreatePinnedToCore(oledTask, "oled", OLED_TASK_STACK, NULL,
                              OLED_TASK_PRIO, &oledTaskHandle,
                              OLED_TASK_CORE) != pdPASS) {
    oledTaskHandle = NULL;
    oledOK = false;
    Serial.println("[OLED] CANH BAO: khong tao duoc task; OLED da tat.");
  }
#endif

  pitchSetpoint = constrain(PITCH_TRIM_DEG, -TRIM_DEG_MAX, TRIM_DEG_MAX);
  rollSetpoint  = constrain(ROLL_TRIM_DEG,  -TRIM_DEG_MAX, TRIM_DEG_MAX);
  if (PITCH_TRIM_DEG != pitchSetpoint || ROLL_TRIM_DEG != rollSetpoint)
    Serial.println("[TRIM] CANH BAO: trim vuot gioi han da bi kep - do la loi co khi.");

#if TELEM_ENABLE
  if (espnowReady) {
    if (xTaskCreatePinnedToCore(telemTask, "telem", TELEM_TASK_STACK, NULL,
                                TELEM_TASK_PRIO, &telemTaskH, TELEM_TASK_CORE) != pdPASS)
      Serial.println("[TELEM] LOI: khong tao duoc task.");
    else
      Serial.printf("[TELEM] Gui %dHz, %d byte/goi\n", TELEM_HZ, (int)sizeof(TelemPacket));
  }
#endif

  Serial.printf("[CFG] Dieu khien %luHz | IMU %luHz (TB %d mau)\n",
                (unsigned long)CONTROL_HZ, (unsigned long)SAMPLE_HZ, IMU_OVERSAMPLE);
  Serial.printf("[CFG] sqrt_ctrl accel_max=%.0f do/s^2 | angle_boost=%d\n",
                ANGLE_ACCEL_MAX, ANGLE_BOOST_ON);
  Serial.printf("[CFG] yaw headroom %.0f%% | trip khi sai so goc >%.0f do trong %.2fs\n",
                YAW_HEADROOM_PCT * 100.0f, SAFE_ANGLE_ERR, SAFE_ANGLE_HOLD_S);
  Serial.printf("[CFG] CG COMP @hover P/R=%+.1f/%+.1fus | angle trim P/R=%+.2f/%+.2fdeg\n",
                CG_PITCH_COMP_US_AT_HOVER, CG_ROLL_COMP_US_AT_HOVER,
                PITCH_TRIM_DEG, ROLL_TRIM_DEG);
  Serial.printf("[CFG] TILT TAKEOFF: admit %.0fdeg | abort %.0fdeg/%.0fdps %.2fs | "
                "level %.1fdeg/s | motor base+%.0fus | transfer %.2fs\n",
                TAKEOFF_GROUND_MAX_TILT_DEG, TAKEOFF_GROUND_ABORT_ANGLE_DEG,
                TAKEOFF_GROUND_ABORT_RATE_DPS, TAKEOFF_GROUND_ABORT_CONFIRM_S,
                TAKEOFF_LEVEL_SLEW_DEG_PER_S, TAKEOFF_GROUND_MOTOR_DELTA_US,
                TAKEOFF_ATTITUDE_TRANSFER_S);
  Serial.printf("[CFG] LAND: %.2fm/s, duoi %.0fcm -> %.2fm/s + ga giam %.0fus/s; timeout %.0fs.\n",
                ALT_LAND_SLEW_MPS, LAND_NEAR_GROUND_M * 100.0f,
                ALT_LAND_NEAR_SLEW_MPS, LAND_NEAR_THROTTLE_DOWN_US_PER_S,
                LAND_TIMEOUT_S);
  Serial.printf("[CFG] VERTICAL: takeoff sp %.2fm/s, vz up/down %.2f/%.2fm/s, accel %.2f/%.2fm/s2.\n",
                ALT_SETPOINT_SLEW_MPS, ALT_VEL_MAX_UP_MPS, ALT_VEL_MAX_DOWN_MPS,
                ALT_VEL_ACCEL_UP_MPS2, ALT_VEL_ACCEL_DOWN_MPS2);
  Serial.printf("[CFG] FLOW map SWAP=%d X=%+.0f Y=%+.0f | gyro comp FWD/RIGHT=%+.2f/%+.2f delay %lums%s | FLOWCAL=%d\n",
                FLOW_SWAP_XY, FLOW_X_SIGN, FLOW_Y_SIGN,
                FLOW_GYRO_GAIN_FWD, FLOW_GYRO_GAIN_RIGHT,
                (unsigned long)FLOW_GYRO_DELAY_MS,
                (FLOW_GYRO_GAIN_FWD == 0.0f && FLOW_GYRO_GAIN_RIGHT == 0.0f)
                  ? " (TAT - chay FLOWCAL de lay gain)" : "",
                FLOW_CAL_ENABLE);
  Serial.printf("[OK] Khong tu ARM. Gui ARM, doi %.0fs pre-arm, roi TAKEOFF. Muc cao %.2fm.\n",
                ARM_CONFIRM_S, ALT_TARGET_M);

  controlWdtReady = controlWdtBegin();
  Serial.printf("[WDT] Watchdog vong dieu khien %s, nguong %lums khi motor duoc phep quay.\n",
                controlWdtReady ? "OK" : "LOI (se chan ARM)",
                (unsigned long)CONTROL_WDT_TIMEOUT_MS);

#if IMU_DRDY_ENABLE
  imuDrdyActive = imuDrdyBegin();
#endif

  uint32_t t0 = micros();
  lastCtrlUs = lastRateUs = lastTelemUs = lastSerialUs = t0;
  nextSampleUs = t0 + SAMPLE_US;
}

// ============================================================================
// 18. VONG DIEU KHIEN
// ============================================================================

static float accelWeight(float magRatio) {
  float dev = fabsf(magRatio - 1.0f);
  if (dev <= ACC_DEV_FULL) return 1.0f;
  if (dev >= ACC_DEV_ZERO) return 0.0f;
  return (ACC_DEV_ZERO - dev) / (ACC_DEV_ZERO - ACC_DEV_FULL);
}

static void trackVibration(const ImuSample *s) {
  float dx = fabsf(s->ax - lpfAccX.y1);
  float dy = fabsf(s->ay - lpfAccY.y1);
  float dz = fabsf(s->az - lpfAccZ.y1);
  if (dx > vibX) vibX = dx;
  if (dy > vibY) vibY = dy;
  if (dz > vibZ) vibZ = dz;
}

// Trip khi SAI SO goc (muc tieu - thuc te) vuot nguong va KEO DAI.
// Goc tuyet doi se bao nham ngay khi them dieu khien nghieng tu NODE B.
static void checkAttitudeError(float dt) {
  if (!airborne()) { tripAngleT = 0.0f; return; }

  float errP = fabsf(pitchSetpoint - pitch);
  float errR = fabsf(rollSetpoint - roll);
  if (fmaxf(errP, errR) > SAFE_ANGLE_ERR) {
    tripAngleT += dt;
    if (tripAngleT >= SAFE_ANGLE_HOLD_S) tripSafety("Sai so goc qua lon - mat dieu khien");
  } else {
    tripAngleT = 0.0f;
  }
}

// Goc pitch/roll suy tu mot vecto accel, cung cong thuc va offset level nhu goc
// uoc luong trong estimateAttitude().
static void accelTiltDeg(float ax, float ay, float az, float *pitchDeg, float *rollDeg) {
#if MPU_MOUNT_Y_FORWARD
  *pitchDeg = atan2f( ay, sqrtf(ax * ax + az * az)) * RAD_TO_DEG - pitchOffset;
  *rollDeg  = atan2f(-ax, az) * RAD_TO_DEG - rollOffset;
#else
  *pitchDeg = atan2f( ax, sqrtf(ay * ay + az * az)) * RAD_TO_DEG - pitchOffset;
  *rollDeg  = atan2f( ay, az) * RAD_TO_DEG - rollOffset;
#endif
}

// Tra ve true khi flow dang sua goc; khi do Madgwick bo buoc accel.
// Accel do (gia toc thang - trong luc). Gia toc ngang lay tu dao ham van toc
// flow, nen goc that: pitch = pitch_accel - atan(aF/g), roll = roll_accel + atan(aR/g).
// Kiem chung dau: bay toi thi accel Y tang nhu khi ngoc mui; sang phai thi accel
// X tang nhu khi nghieng trai.
static bool updateFlowAidedTilt(float axf, float ayf, float azf, float rateMaxDps,
                                float dt, float *corrPitchDps, float *corrRollDps) {
  *corrPitchDps = *corrRollDps = 0.0f;
#if FLOW_AIDED_ATT_ENABLE
  if (mode == FS_DISARMED) { flowAidFault = false; flowAidFaultS = 0.0f; }
  const bool aidOk = !flowAidFault && airborne() &&
                     !(mode == FS_TAKEOFF && !takeoffLiftConfirmed) &&
                     altitudeNow.flowFresh && altitudeNow.rangeFresh &&
                     altitudeNow.altitudeM >= POS_HOLD_MIN_ALT_M &&
                     rateMaxDps < FLOW_AID_MAX_RATE_DPS;
  if (!aidOk) {
    flowAidActive = false;
    flowAidErrPDeg = flowAidErrRDeg = 0.0f;
    return false;
  }
  const float vF = altitudeNow.flowForwardMps;
  const float vR = altitudeNow.flowRightMps;
  if (!flowAidActive) {
    // Bat dau tu trang thai hien tai: gia toc 0, loc accel dat bang vecto trong
    // luc cua uoc luong (mot mau accel luc rung co the lech hang chuc do).
    float gvx, gvy, gvz;
    madgwick_gravity(&ahrs, &gvx, &gvy, &gvz);
    flowAidVelF = vF; flowAidVelR = vR;
    flowAidAx1 = flowAidAx2 = gvx;
    flowAidAy1 = flowAidAy2 = gvy;
    flowAidAz1 = flowAidAz2 = gvz;
    flowAidEstP1 = flowAidEstP2 = pitch;
    flowAidEstR1 = flowAidEstR2 = roll;
    flowAidActiveS = 0.0f;
    flowAidFaultS = 0.0f;
    flowAidActive = true;
  }
  flowAidActiveCount++;
  flowAidActiveS += dt;

  // Dao ham van toc flow trong truc than. Than quay yaw (duong = CCW) lam vecto
  // van toc co dinh doi huong trong truc than: a = dv/dt + w x v.
  const float kd = 1.0f - expf(-dt / FLOW_AID_DERIV_TAU_S);
  const float prevVelF = flowAidVelF, prevVelR = flowAidVelR;
  flowAidVelF += kd * (vF - flowAidVelF);
  flowAidVelR += kd * (vR - flowAidVelR);
  const float wz = yawRate * DEG_TO_RAD;
  const float aF = (flowAidVelF - prevVelF) / dt + wz * flowAidVelR;
  const float aR = (flowAidVelR - prevVelR) / dt - wz * flowAidVelF;

  // Hai tang loc cho accel va goc uoc luong: tre ~0.24 s, bang tre cua chuoi
  // flow (cam bien + median + FLOW_FILTER_TAU_S + FLOW_AID_DERIV_TAU_S).
  // Loc cung loai bo phan lon rung.
  const float km = 1.0f - expf(-dt / FLOW_AID_MATCH_TAU_S);
  flowAidAx1 += km * (axf - flowAidAx1); flowAidAx2 += km * (flowAidAx1 - flowAidAx2);
  flowAidAy1 += km * (ayf - flowAidAy1); flowAidAy2 += km * (flowAidAy1 - flowAidAy2);
  flowAidAz1 += km * (azf - flowAidAz1); flowAidAz2 += km * (flowAidAz1 - flowAidAz2);
  flowAidEstP1 += km * (pitch - flowAidEstP1); flowAidEstP2 += km * (flowAidEstP1 - flowAidEstP2);
  flowAidEstR1 += km * (roll - flowAidEstR1);  flowAidEstR2 += km * (flowAidEstR1 - flowAidEstR2);

  if (fabsf(aF) > FLOW_AID_MAX_ACCEL_MPS2 || fabsf(aR) > FLOW_AID_MAX_ACCEL_MPS2 ||
      !isfinite(aF) || !isfinite(aR)) {
    // Flow nhay: giu goc theo gyro trong chu ky nay, khong de Madgwick keo ve accel.
    return true;
  }
  float accP, accR;
  accelTiltDeg(flowAidAx2, flowAidAy2, flowAidAz2, &accP, &accR);
  const float measP = accP - atanf(aF / GRAVITY_MPS2) * RAD_TO_DEG;
  const float measR = accR + atanf(aR / GRAVITY_MPS2) * RAD_TO_DEG;
  flowAidErrPDeg = constrain(measP - flowAidEstP2, -FLOW_AID_ERR_LIMIT_DEG, FLOW_AID_ERR_LIMIT_DEG);
  flowAidErrRDeg = constrain(measR - flowAidEstR2, -FLOW_AID_ERR_LIMIT_DEG, FLOW_AID_ERR_LIMIT_DEG);
  const bool bigErr = fmaxf(fabsf(flowAidErrPDeg), fabsf(flowAidErrRDeg)) > FLOW_AID_FAULT_ERR_DEG;
  flowAidFaultS = (bigErr && flowAidActiveS >= FLOW_AID_FAULT_ARM_S) ? flowAidFaultS + dt : 0.0f;
  if (flowAidFaultS >= FLOW_AID_FAULT_S) {
    // Flow khong tin duoc: tat ca ho tro goc lan giu vi tri, ha canh.
    flowAidFault = true;
    flowAidActive = false;
    Serial.printf("[AID] Flow va IMU mau thuan %.1f/%.1f do trong %.1fs: tat ho tro goc.\n",
                  flowAidErrPDeg, flowAidErrRDeg, flowAidFaultS);
    startLanding(true, "flow/IMU mau thuan");
    return false;
  }
  *corrPitchDps = FLOW_AID_GAIN_PER_S * flowAidErrPDeg;
  *corrRollDps = FLOW_AID_GAIN_PER_S * flowAidErrRDeg;
  return true;
#else
  (void)axf; (void)ayf; (void)azf; (void)rateMaxDps; (void)dt;
  return false;
#endif
}

static void estimateAttitude(const ImuSample *m, float dt) {
  float gcx = m->gx - gyroBiasX;
  float gcy = m->gy - gyroBiasY;
  float gcz = m->gz - gyroBiasZ;

  float axf = lpf_update(&lpfAccX, m->ax, dt);
  float ayf = lpf_update(&lpfAccY, m->ay, dt);
  float azf = lpf_update(&lpfAccZ, m->az, dt);

  float magRatio = sqrtf(axf * axf + ayf * ayf + azf * azf) / accMagRef;
  float accW = accelWeight(magRatio);
  accWSum += accW; accWCount++;

  // Chi hoc bias gyro khi accel tin duoc va drone gan dung yen.
  // Them: chi hoc khi DISARMED. Khi motor quay, rung va gia toc lam gradient
  // Madgwick lech nen bias hoc trong bay la sai; dong bang no tu luc ARM.
  float rateMax = fmaxf(fabsf(gcx), fmaxf(fabsf(gcy), fabsf(gcz)));
  float wBias = (mode == FS_DISARMED && accW >= 1.0f && rateMax < BIAS_LEARN_MAX_RATE)
              ? 1.0f : 0.0f;

  // Goc co flow ho tro: sai so goc dua vao Madgwick nhu mot toc do quay them,
  // chi cho buoc tich phan cua AHRS; rate PID van dung gyro goc.
  float corrPitchDps = 0.0f, corrRollDps = 0.0f;
  float madgwickW = accW;
  if (updateFlowAidedTilt(axf, ayf, azf, rateMax, dt, &corrPitchDps, &corrRollDps))
    madgwickW = 0.0f;
  float ahrsGx = gcx, ahrsGy = gcy;
#if MPU_MOUNT_Y_FORWARD
  ahrsGx += corrPitchDps; ahrsGy += corrRollDps;
#else
  ahrsGy -= corrPitchDps; ahrsGx += corrRollDps;
#endif

  madgwick_update(&ahrs, ahrsGx * DEG_TO_RAD, ahrsGy * DEG_TO_RAD, gcz * DEG_TO_RAD,
                  axf, ayf, azf, madgwickW, wBias, dt);
  const float biasMaxRad = GYRO_ONLINE_BIAS_MAX_DPS * DEG_TO_RAD;
  ahrs.bx = constrain(ahrs.bx, -biasMaxRad, biasMaxRad);
  ahrs.by = constrain(ahrs.by, -biasMaxRad, biasMaxRad);
  ahrs.bz = constrain(ahrs.bz, -biasMaxRad, biasMaxRad);

  // A03: AHRS da tru bias online; rate PID va yaw heading phai dung CUNG mot
  // gyro da hieu chinh, neu khong tich phan yaw troi theo phan bias con du.
  gcx -= ahrs.bx * RAD_TO_DEG;
  gcy -= ahrs.by * RAD_TO_DEG;
  gcz -= ahrs.bz * RAD_TO_DEG;

  // Dung yen: ca ba truc quay cham hon YAW_DRIFT_STILL_DPS va accel tin cay.
  // Dung chung cho bu troi yaw va hoc lai zero flow (A11).
  imuStill = accW >= 1.0f &&
             fmaxf(fabsf(gcx), fmaxf(fabsf(gcy), fabsf(gcz))) < YAW_DRIFT_STILL_DPS;

#if YAW_DRIFT_COMP_ENABLE
  // Do troi con du khi DISARMED va dung yen; ap dung khi khong DISARMED. Khong
  // tru luc dang do de uoc luong khong tu triet tieu chinh no.
  if (mode == FS_DISARMED) {
    if (imuStill) {
      // Trung binh cong trong YAW_DRIFT_TAU_S dau, sau do loc mu cung cua so.
      yawDriftStillS = fminf(yawDriftStillS + dt, 60.0f);
      const float a = fmaxf(1.0f - expf(-dt / YAW_DRIFT_TAU_S), dt / yawDriftStillS);
      yawDriftDps += a * (gcz - yawDriftDps);
    }
    yawDriftReported = false;
  } else {
    if (yawDriftStillS >= YAW_DRIFT_MIN_S)
      gcz -= constrain(yawDriftDps, -YAW_DRIFT_MAX_DPS, YAW_DRIFT_MAX_DPS);
  }
#endif

  float gvx, gvy, gvz;
  madgwick_gravity(&ahrs, &gvx, &gvy, &gvz);
#if MPU_MOUNT_Y_FORWARD
  pitch = atan2f( gvy, sqrtf(gvx * gvx + gvz * gvz)) * RAD_TO_DEG - pitchOffset;
  roll  = atan2f(-gvx, gvz) * RAD_TO_DEG - rollOffset;
  float pitchRateRaw = gcx;
  float rollRateRaw  = gcy;
#else
  pitch = atan2f( gvx, sqrtf(gvy * gvy + gvz * gvz)) * RAD_TO_DEG - pitchOffset;
  roll  = atan2f( gvy, gvz) * RAD_TO_DEG - rollOffset;
  float pitchRateRaw = -gcy;
  float rollRateRaw  =  gcx;
#endif

  pitchRate = lpf_update(&lpfPitchRate, pitchRateRaw, dt);
  rollRate  = lpf_update(&lpfRollRate,  rollRateRaw,  dt);
  yawRate   = lpf_update(&lpfYawRate,   gcz,          dt);

  // Khong co la ban: huong yaw se troi cham theo bias con du.
  yawHeading = wrap180(yawHeading + yawRate * dt);

  if (!isfinite(pitch) || !isfinite(roll) || !isfinite(pitchRate) ||
      !isfinite(rollRate) || !isfinite(yawRate) || !isfinite(yawHeading))
    tripSafety("Attitude khong huu han");
  else checkAttitudeError(dt);
}

static void runTripRamp(float dt) {
  tripRampT += dt;
  float k = 1.0f - constrain(tripRampT / TRIP_RAMP_S, 0.0f, 1.0f);
  escWriteAll(IDLE_THROTTLE + (int)((tripStartM1 - IDLE_THROTTLE) * k),
              IDLE_THROTTLE + (int)((tripStartM2 - IDLE_THROTTLE) * k),
              IDLE_THROTTLE + (int)((tripStartM3 - IDLE_THROTTLE) * k),
              IDLE_THROTTLE + (int)((tripStartM4 - IDLE_THROTTLE) * k));
  resetControllers();
  lastP = lastR = lastY = 0.0f;
  throttleCmd = IDLE_THROTTLE;
}

static void runArmedIdle(float dt) {
  spoolRatio = fminf(spoolRatio + dt / SPOOL_UP_S, 1.0f);
  throttleCmd = IDLE_THROTTLE + (int)lroundf((MOTOR_MIN_US - IDLE_THROTTLE) * spoolRatio);
  escWriteAll(throttleCmd, throttleCmd, throttleCmd, throttleCmd);
  resetControllers();
  lastP = lastR = lastY = 0.0f;
}

static void updateAltitudeSafety(float dt) {
  if (!airborne()) return;

  if ((mode == FS_TAKEOFF || mode == FS_ALT_HOLD) &&
      altitudeNow.rangeAgeMs > RANGE_FAILSAFE_MS)
    startLanding(true, "MTF01P mat/qua cu");

  if ((mode == FS_TAKEOFF || mode == FS_ALT_HOLD) &&
      altitudeNow.source && altitudeNow.altitudeM > ALT_MAX_M)
    startLanding(true, "vuot tran cao ALT_MAX_M");

  if ((mode == FS_TAKEOFF || mode == FS_ALT_HOLD) && flightStartMs &&
      (uint32_t)(millis() - flightStartMs) > (uint32_t)(MAX_FLIGHT_S * 1000.0f))
    startLanding(true, "qua thoi gian bay toi da");

  if ((mode == FS_TAKEOFF || mode == FS_ALT_HOLD) && takeoffLiftConfirmed &&
      positionHoldActive && altitudeNow.flowFresh) {
    const float radiusM = hypotf(positionForwardM, positionRightM);
    const float speedMps = hypotf(altitudeNow.flowForwardMps,
                                  altitudeNow.flowRightMps);
    const bool positionUnsafe = radiusM >= POS_HOLD_ABORT_RADIUS_M ||
                                speedMps >= POS_HOLD_ABORT_SPEED_MPS ||
                                positionFlowLostS >= 1.0f;
    positionUnsafeS = positionUnsafe ? positionUnsafeS + dt : 0.0f;
    if (positionUnsafeS >= POS_HOLD_ABORT_CONFIRM_S)
      startLanding(true, "position/flow mat an toan");
  } else {
    // Neu flow bi mat qua lau nhung khong airborne hoac chua handover, van nen the hien an toan.
    if ((mode == FS_TAKEOFF || mode == FS_ALT_HOLD) && positionFlowLostS > 1.5f) {
      startLanding(true, "mat flow qua 1.5s");
    }
    positionUnsafeS = 0.0f;
  }

  if ((mode == FS_LANDING || mode == FS_FAILSAFE) && landingStartMs &&
      (uint32_t)(millis() - landingStartMs) > (uint32_t)(LAND_TIMEOUT_S * 1000.0f))
    tripSafety("landing timeout");
}

// Moc (0,0) duoc tao mot lan tai vi tri sau khi altitude/flow calibration xong.
// Odometry tiep tuc theo moc nay ca khi DISARMED; vi vay khong di chuyen drone
// sau calib neu muon diem calib la diem giu. Mat flow chi dong bang estimate,
// khong duoc phep am tham tao moc moi.
// Tich phan van toc flow truc than khi drone duoc cam tay luc DISARMED.
static void updateFlowSignTest(float dt) {
  if (mode != FS_DISARMED || !altitudeNow.calibrated ||
      altitudeNow.altitudeM < FLOW_TEST_RESET_ALT_M) {
    flowTestLifted = false;
    flowTestForwardM = flowTestRightM = 0.0f;
    return;
  }
  if (altitudeNow.altitudeM >= FLOW_TEST_LIFT_ALT_M) flowTestLifted = true;
  if (flowTestLifted && altitudeNow.flowFresh) {
    flowTestForwardM += altitudeNow.flowForwardMps * dt;
    flowTestRightM += altitudeNow.flowRightMps * dt;
  }
}

static void updateHorizontalOdometry(float dt) {
  if (!altitudeNow.calibrated) {
    if (positionReferenceInitialized) resetHorizontalReference();
    return;
  }
  if (!positionReferenceInitialized) {
    positionForwardM = positionRightM = 0.0f;
    positionYawReferenceDeg = yawHeading;
    positionReferenceInitialized = true;
    Serial.printf("[POS] Moc calib da khoa, yaw=%.1f deg, flow=%s.\n",
                  positionYawReferenceDeg,
                  altitudeNow.flowFresh ? "OK" : "CHO");
    return;
  }
  if (!altitudeNow.flowFresh) return;

  // yawHeading tang khi quay nguoc kim dong ho (gcz, chip Z huong len). Drone quay
  // trai psi thi mui lech trai so voi moc: than -> moc
  //   F_moc =  cos(psi) * F_than + sin(psi) * R_than
  //   R_moc = -sin(psi) * F_than + cos(psi) * R_than
  // Truoc 0xA41F1219 dau sin bi nguoc: sai so xoay bang 2*psi. Moc yaw lay lai luc
  // roi dat; bay 15/16 yaw doi toi 13/20 do sau do, tuc lech 26/40 do.
  const float yawDelta = wrap180(yawHeading - positionYawReferenceDeg) * DEG_TO_RAD;
  const float cy = cosf(yawDelta), sy = sinf(yawDelta);
  const float velocityRefForward = cy * altitudeNow.flowForwardMps +
                                   sy * altitudeNow.flowRightMps;
  const float velocityRefRight = -sy * altitudeNow.flowForwardMps +
                                 cy * altitudeNow.flowRightMps;
  positionForwardM += velocityRefForward * dt;
  positionRightM += velocityRefRight * dt;

  // Numerical guard only; 2 m is not a mission envelope. Preserve direction
  // rather than clamping each axis into a square.
  const float estimateRadius = hypotf(positionForwardM, positionRightM);
  if (!isfinite(estimateRadius)) {
    resetHorizontalReference();
  } else if (estimateRadius > POS_HOLD_ESTIMATE_LIMIT_M) {
    const float scale = POS_HOLD_ESTIMATE_LIMIT_M / estimateRadius;
    positionForwardM *= scale;
    positionRightM *= scale;
  }
}

static void applyHorizontalSetpoint(float basePitchDeg, float baseRollDeg,
                                    float totalLimitDeg) {
  const float limit = fmaxf(POS_HOLD_MAX_TILT_DEG, totalLimitDeg);
  pitchSetpoint = constrain(basePitchDeg + positionPitchDeg, -limit, limit);
  rollSetpoint = constrain(baseRollDeg + positionRollDeg, -limit, limit);
}

// Sai so van toc (truc than, m/s) cua vong giu vi tri. posForwardM/posRightM la
// vi tri so voi moc, trong truc moc (yaw luc calib). Dung chung cho bay that va
// trang thu motor de hai noi cung mot luat.
static void positionVelocityError(float posForwardM, float posRightM,
                                  float *errorForward, float *errorRight) {
  const float yawDelta = wrap180(yawHeading - positionYawReferenceDeg) * DEG_TO_RAD;
  const float cy = cosf(yawDelta), sy = sinf(yawDelta);

  // Sai so bang met nhan gain 1/s thanh velocity m/s. Khong chia cho target
  // cao do: do cao va dung sai vi tri ngang la hai dai luong doc lap.
  float desiredRefForward = -POS_HOLD_KP_PER_S * posForwardM;
  float desiredRefRight = -POS_HOLD_KP_PER_S * posRightM;
  const float desiredMagnitude = hypotf(desiredRefForward, desiredRefRight);
  if (desiredMagnitude > POS_HOLD_MAX_VEL_MPS) {
    const float velocityScale = POS_HOLD_MAX_VEL_MPS / desiredMagnitude;
    desiredRefForward *= velocityScale;
    desiredRefRight *= velocityScale;
  }
  // Truc moc -> than (nghich dao phep xoay trong updateHorizontalOdometry).
  const float desiredForward = cy * desiredRefForward - sy * desiredRefRight;
  const float desiredRight = sy * desiredRefForward + cy * desiredRefRight;
  *errorForward = desiredForward - altitudeNow.flowForwardMps;
  *errorRight = desiredRight - altitudeNow.flowRightMps;
}

// Quality vua qua nguong dat 40% tham quyen; quality >=70 dat 100%.
static float positionFlowConfidence() {
  return constrain(
    0.40f + ((float)altitudeNow.flowQuality - (float)FLOW_MIN_QUALITY) / 50.0f,
    0.35f, 1.0f);
}

// Optical flow da la m/s bat bien theo target cao do. Vong
// position(m) -> velocity(m/s) -> tilt tao correction nho cho PID attitude.
// Trong handover sau liftoff, correction duoc cong vao attitude takeoff dang
// slew thay vi ghi de no; authority tang cung mixer transfer de khong tao buoc.
static void updatePositionHold(float dt, bool suppressHold,
                               float basePitchDeg, float baseRollDeg,
                               float authorityScale, float totalLimitDeg) {
  authorityScale = constrain(authorityScale, 0.0f, 1.0f);
  const float tiltStep = POS_HOLD_TILT_SLEW_DEG_PER_S * dt;

  // A01: tach suc khoe du lieu (flowHealthy) khoi dieu kien duoc phep dieu khien
  // (holdEligible). Ban cu cong positionFlowLostS ca khi hold bi CHAN co chu y
  // (ground transition, duoi POS_HOLD_MIN_ALT_M, touchdown), nen TAKEOFF bi
  // failsafe "mat flow qua 1.5s" sau 1.5 s, truoc ca moc ga 1380 us.
  const bool holdEligible = !suppressHold && positionReferenceInitialized &&
                            altitudeNow.altitudeM >= POS_HOLD_MIN_ALT_M;
  const bool flowHealthy = altitudeNow.flowFresh && altitudeNow.rangeFresh;
  const bool flowOk = holdEligible && flowHealthy;
  if (!flowOk) {
    positionFlowLostS = holdEligible ? positionFlowLostS + dt : 0.0f;
    // Cho phep coasting 0.35s giu nguyen goc phanh truoc khi reset hoan toan
    if (holdEligible && positionHoldActive && positionFlowLostS < 0.35f) {
      applyHorizontalSetpoint(basePitchDeg, baseRollDeg, totalLimitDeg);
      return;
    }
    // Mat flow that su: giu estimate theo moc calib, nhung xoa demand controller
    // va slew goc ve trim. Khi flow lai tot, confirm 0.20s truoc khi tro lai moc cu.
    positionIntegralForward = positionIntegralRight = 0.0f;
    positionFlowConfirmS = 0.0f;
    positionHoldActive = false;
    positionPitchDeg += constrain(-positionPitchDeg, -tiltStep, tiltStep);
    positionRollDeg += constrain(-positionRollDeg, -tiltStep, tiltStep);
    applyHorizontalSetpoint(basePitchDeg, baseRollDeg, totalLimitDeg);
    return;
  }
  positionFlowLostS = 0.0f;

  // Khong khoa vi tri ngay tren frame flow dau tien sau mot dot mat du lieu.
  positionFlowConfirmS = fminf(positionFlowConfirmS + dt, POS_HOLD_FLOW_CONFIRM_S);
  if (!positionHoldActive) {
    positionPitchDeg += constrain(-positionPitchDeg, -tiltStep, tiltStep);
    positionRollDeg += constrain(-positionRollDeg, -tiltStep, tiltStep);
    applyHorizontalSetpoint(basePitchDeg, baseRollDeg, totalLimitDeg);
    if (positionFlowConfirmS < POS_HOLD_FLOW_CONFIRM_S) return;
    // Lan dau khoa hold sau liftoff: xoa odometry tich luy khi leo (noise).
    // Cac lan flow recovery sau: GIU NGUYEN odometry de khong mat vi tri that.
    if (!positionHoldFirstLockDone) {
      positionForwardM = positionRightM = 0.0f;
      positionHoldFirstLockDone = true;
      Serial.println("[POS] First lock: reset odometry to (0,0).");
    }
    positionIntegralForward = positionIntegralRight = 0.0f;
    positionPitchDeg = positionRollDeg = 0.0f;
    positionFlowLostS = 0.0f;
    positionHoldActive = true;
  }

  float errorForward, errorRight;
  positionVelocityError(positionForwardM, positionRightM, &errorForward, &errorRight);

  float rawForward = POS_HOLD_VEL_KP_DEG_PER_MPS * errorForward + positionIntegralForward;
  float rawRight = POS_HOLD_VEL_KP_DEG_PER_MPS * errorRight + positionIntegralRight;
  // Anti-windup: chi tich phan khi chua cham tran hoac sai so dang go I-term ve 0.
  if (fabsf(rawForward) < POS_HOLD_MAX_TILT_DEG || rawForward * errorForward < 0.0f)
    positionIntegralForward = constrain(positionIntegralForward +
      POS_HOLD_VEL_KI_DEG_PER_M * errorForward * dt * authorityScale,
      -POS_HOLD_I_LIMIT_DEG, POS_HOLD_I_LIMIT_DEG);
  if (fabsf(rawRight) < POS_HOLD_MAX_TILT_DEG || rawRight * errorRight < 0.0f)
    positionIntegralRight = constrain(positionIntegralRight +
      POS_HOLD_VEL_KI_DEG_PER_M * errorRight * dt * authorityScale,
      -POS_HOLD_I_LIMIT_DEG, POS_HOLD_I_LIMIT_DEG);

  rawForward = POS_HOLD_VEL_KP_DEG_PER_MPS * errorForward + positionIntegralForward;
  rawRight = POS_HOLD_VEL_KP_DEG_PER_MPS * errorRight + positionIntegralRight;
  const float flowConfidence = positionFlowConfidence();
  const float targetPitch = POS_HOLD_PITCH_SIGN * flowConfidence * authorityScale *
    constrain(rawForward, -POS_HOLD_MAX_TILT_DEG, POS_HOLD_MAX_TILT_DEG);
  const float targetRoll = POS_HOLD_ROLL_SIGN * flowConfidence * authorityScale *
    constrain(rawRight, -POS_HOLD_MAX_TILT_DEG, POS_HOLD_MAX_TILT_DEG);
  positionPitchDeg += constrain(targetPitch - positionPitchDeg, -tiltStep, tiltStep);
  positionRollDeg += constrain(targetRoll - positionRollDeg, -tiltStep, tiltStep);
  applyHorizontalSetpoint(basePitchDeg, baseRollDeg, totalLimitDeg);
}

// ---------------------------------------------------------------------------
// Thu motor bang tay (MOTOR_PREVIEW_*). Chi tinh, khong ghi ESC.
// PID goc va yaw dung ban sao rieng de trang thai PID bay that khong doi.
// ---------------------------------------------------------------------------
static CascadedAxis previewPitchAxis, previewRollAxis;
static PIDController previewYawPid;
static MixLimits previewMixLimit = {};

static void motorPreviewReset() {
  motorPreviewLocked = false;
  motorPreviewStillS = 0.0f;
  motorPreviewTiltPitchDeg = motorPreviewTiltRollDeg = 0.0f;
  motorPreviewM1 = motorPreviewM2 = motorPreviewM3 = motorPreviewM4 = IDLE_THROTTLE;
  motorPreviewThrottle = IDLE_THROTTLE;
}

static void updateMotorPreview(float dt) {
  if (!flowTestLifted || !altitudeNow.rangeFresh || !positionReferenceInitialized) {
    motorPreviewReset();
    return;
  }
  if (!motorPreviewLocked) {
    const bool still = altitudeNow.flowFresh &&
      hypotf(altitudeNow.flowForwardMps, altitudeNow.flowRightMps) < MOTOR_PREVIEW_STILL_MPS &&
      fabsf(altitudeNow.verticalSpeedMps) < MOTOR_PREVIEW_STILL_MPS &&
      fabsf(pitchRate) < MOTOR_PREVIEW_STILL_DPS && fabsf(rollRate) < MOTOR_PREVIEW_STILL_DPS &&
      fabsf(yawRate) < MOTOR_PREVIEW_STILL_DPS;
    motorPreviewStillS = still ? motorPreviewStillS + dt : 0.0f;
    if (motorPreviewStillS < MOTOR_PREVIEW_LOCK_S) return;
    motorPreviewRefForwardM = positionForwardM;
    motorPreviewRefRightM = positionRightM;
    motorPreviewRefAltM = altitudeNow.altitudeM;
    motorPreviewRefYawDeg = yawHeading;
    previewPitchAxis = pitchAxis; cascaded_reset(&previewPitchAxis);
    previewRollAxis = rollAxis;   cascaded_reset(&previewRollAxis);
    previewYawPid = yawRatePid;   pid_reset(&previewYawPid);
    previewMixLimit = {};
    motorPreviewLocked = true;
    Serial.printf("[THU MOTOR] Chot moc: z=%.2fm yaw=%.1f. Motor KHONG quay, chi tinh.\n",
                  motorPreviewRefAltM, motorPreviewRefYawDeg);
  }

  // Lech so voi moc, trong truc moc (giong positionForwardM khi bay).
  const float posF = positionForwardM - motorPreviewRefForwardM;
  const float posR = positionRightM - motorPreviewRefRightM;
  const float yawDelta = wrap180(yawHeading - positionYawReferenceDeg) * DEG_TO_RAD;
  const float cy = cosf(yawDelta), sy = sinf(yawDelta);
  motorPreviewOffForwardM = cy * posF - sy * posR;     // truc than, de nguoi doc
  motorPreviewOffRightM = sy * posF + cy * posR;
  motorPreviewOffAltM = altitudeNow.altitudeM - motorPreviewRefAltM;
  motorPreviewOffYawDeg = wrap180(yawHeading - motorPreviewRefYawDeg);

  // 1) Giu vi tri: cung ham sai so va hang so voi updatePositionHold, bo khau I
  //    va slew (cam tay lau thi khau I tich sai).
  motorPreviewTiltPitchDeg = motorPreviewTiltRollDeg = 0.0f;
  if (altitudeNow.flowFresh && altitudeNow.altitudeM >= POS_HOLD_MIN_ALT_M) {
    float errF, errR;
    positionVelocityError(posF, posR, &errF, &errR);
    const float conf = positionFlowConfidence();
    motorPreviewTiltPitchDeg = POS_HOLD_PITCH_SIGN * conf *
      constrain(POS_HOLD_VEL_KP_DEG_PER_MPS * errF, -POS_HOLD_MAX_TILT_DEG, POS_HOLD_MAX_TILT_DEG);
    motorPreviewTiltRollDeg = POS_HOLD_ROLL_SIGN * conf *
      constrain(POS_HOLD_VEL_KP_DEG_PER_MPS * errR, -POS_HOLD_MAX_TILT_DEG, POS_HOLD_MAX_TILT_DEG);
  }
  const float pitchSp = constrain(constrain(PITCH_TRIM_DEG, -TRIM_DEG_MAX, TRIM_DEG_MAX) +
                                  motorPreviewTiltPitchDeg,
                                  -POS_HOLD_MAX_TILT_DEG, POS_HOLD_MAX_TILT_DEG);
  const float rollSp = constrain(constrain(ROLL_TRIM_DEG, -TRIM_DEG_MAX, TRIM_DEG_MAX) +
                                 motorPreviewTiltRollDeg,
                                 -POS_HOLD_MAX_TILT_DEG, POS_HOLD_MAX_TILT_DEG);

  // 2) PID goc va giu huong, khau I khoa (iGate 0).
  const float outP = cascaded_compute(&previewPitchAxis, pitchSp, pitch, pitchRate, dt,
                                      previewMixLimit.pitch, 0.0f);
  const float outR = cascaded_compute(&previewRollAxis, rollSp, roll, rollRate, dt,
                                      previewMixLimit.roll, 0.0f);
  float yawSp = 0.0f;
  if (YAW_ANGLE_KP > 0.0f)
    yawSp = constrain(sqrt_controller(wrap180(motorPreviewRefYawDeg - yawHeading),
                                      YAW_ANGLE_KP, ANGLE_ACCEL_MAX, dt),
                      -MAX_YAW_RATE, MAX_YAW_RATE);
  previewYawPid.i_gate = 0.0f;
  const float outY = pid_compute(&previewYawPid, yawSp, yawRate, dt, previewMixLimit.yaw);

  // 3) Giu cao: luat P cua altitudeThrottle() quanh moc, khong khau I, khong slew.
  const float posErr = soft_deadband(motorPreviewRefAltM - altitudeNow.altitudeM,
                                     ALT_POS_DEADBAND_M);
  const float vsp = constrain(ALT_POS_KP * posErr, -ALT_VEL_MAX_DOWN_MPS, ALT_VEL_MAX_UP_MPS);
  const float velErr = soft_deadband(vsp - altitudeNow.verticalSpeedMps, ALT_VEL_DEADBAND_MPS);
  const float corr = constrain(ALT_VEL_KP_US_PER_MPS * velErr,
                               -ALT_CORRECTION_DOWN_US, ALT_CORRECTION_UP_US);
  const float thr = constrain((float)HOVER_THROTTLE + corr, (float)MOTOR_MIN_US,
                              (float)HOVER_MAX_ALLOWED);

  // 4) Mixer bay that. Giu nguyen mixLimit cua vong bay.
  const float pMix = outP * MIX_PITCH_SIGN + cgPitchCompensation(thr);
  const float rMix = outR * MIX_ROLL_SIGN + cgRollCompensation(thr);
  const float yMix = outY * MIX_YAW_SIGN + yawTorqueCompensation(thr);
  const MixLimits savedLimit = mixLimit;
  int m1, m2, m3, m4;
  motor_mix(angleBoost(thr), pMix, rMix, yMix, &m1, &m2, &m3, &m4);
  previewMixLimit = mixLimit;
  mixLimit = savedLimit;

  motorPreviewM1 = m1; motorPreviewM2 = m2; motorPreviewM3 = m3; motorPreviewM4 = m4;
  motorPreviewThrottle = (int)lroundf(thr);
  lastP = outP; lastR = outR; lastY = outY;   // telemetry uPRY
}

// Bo quan sat bac hai moi truc. e = v_flow - v_du_doan. Neu drone bay toi nhanh
// hon du doan (e > 0) thi goc that chuc mui hon goc MPU: b_pitch giam.
static void updateAttitudeTrimObserver(float dt, bool suppress) {
#if ATT_TRIM_LEARN_ENABLE
  const float vF = altitudeNow.flowForwardMps;
  const float vR = altitudeNow.flowRightMps;
  const bool learnOk = !suppress &&
                       (mode == FS_TAKEOFF || mode == FS_ALT_HOLD) &&
                       takeoffLiftConfirmed &&
                       altitudeNow.flowFresh && altitudeNow.rangeFresh &&
                       altitudeNow.altitudeM >= POS_HOLD_MIN_ALT_M &&
                       fabsf(pitchRate) < ATT_TRIM_LEARN_MAX_RATE_DPS &&
                       fabsf(rollRate) < ATT_TRIM_LEARN_MAX_RATE_DPS &&
                       hypotf(vF, vR) < ATT_TRIM_LEARN_MAX_SPEED_MPS;
  if (!learnOk) { attTrimObsActive = false; return; }
  if (!attTrimObsActive) {
    attTrimObsForward = vF; attTrimObsRight = vR;
    attTrimObsActive = true;
    return;
  }
  const float eF = vF - attTrimObsForward;
  const float eR = vR - attTrimObsRight;
  if (fabsf(eF) > ATT_TRIM_INNOVATION_GATE_MPS || fabsf(eR) > ATT_TRIM_INNOVATION_GATE_MPS) {
    attTrimObsForward = vF; attTrimObsRight = vR;
    return;
  }
  const float pTrue = constrain(pitch + attTrimPitchDeg, -30.0f, 30.0f) * DEG_TO_RAD;
  const float rTrue = constrain(roll + attTrimRollDeg, -30.0f, 30.0f) * DEG_TO_RAD;
  const float aF = -GRAVITY_MPS2 * tanf(pTrue);
  const float aR =  GRAVITY_MPS2 * tanf(rTrue);
  // Than quay yaw (Z len, duong = CCW) lam van toc truc than doi huong.
  const float wz = yawRate * DEG_TO_RAD;
  attTrimObsForward += (aF - wz * attTrimObsRight + ATT_TRIM_OBS_L1_PER_S * eF) * dt;
  attTrimObsRight   += (aR + wz * attTrimObsForward + ATT_TRIM_OBS_L1_PER_S * eR) * dt;
  attTrimPitchDeg = constrain(attTrimPitchDeg - ATT_TRIM_OBS_L2_DEG_PER_M * eF * dt,
                              -ATT_TRIM_MAX_DEG, ATT_TRIM_MAX_DEG);
  attTrimRollDeg = constrain(attTrimRollDeg + ATT_TRIM_OBS_L2_DEG_PER_M * eR * dt,
                             -ATT_TRIM_MAX_DEG, ATT_TRIM_MAX_DEG);
#else
  (void)dt; (void)suppress;
#endif
}

static float moveToward(float value, float target, float maxStep) {
  return value + constrain(target - value, -maxStep, maxStep);
}

// Reference capture/leveling rieng cho TAKEOFF. Estimator reference phai duoc
// calibrate tren mat phang truoc; pitchOffset/rollOffset khong tach duoc mount
// bias khoi do nghieng cua mat dat neu boot truc tiep tren mat nghieng.
static bool updateTakeoffAttitudeProfile(float dt) {
  if (mode != FS_TAKEOFF || !takeoffAttitudeProfileActive) return true;

  const bool beforeLift = !takeoffLiftConfirmed;
  if (beforeLift) {
    const bool unsafeAngle = fmaxf(fabsf(pitch), fabsf(roll)) >
                             TAKEOFF_GROUND_ABORT_ANGLE_DEG;
    const bool unsafeRate = fmaxf(fabsf(pitchRate), fabsf(rollRate)) >
                            TAKEOFF_GROUND_ABORT_RATE_DPS;
    takeoffGroundUnsafeS = (unsafeAngle || unsafeRate)
                         ? takeoffGroundUnsafeS + dt : 0.0f;
    if (takeoffGroundUnsafeS >= TAKEOFF_GROUND_ABORT_CONFIRM_S) {
      startLanding(true, unsafeAngle ? "ground tilt vuot gioi han"
                                    : "ground attitude rate qua lon");
      return false;
    }
  } else {
    takeoffGroundUnsafeS = 0.0f;
    takeoffAttitudeTransferS = fminf(TAKEOFF_ATTITUDE_TRANSFER_S,
                                     takeoffAttitudeTransferS + dt);
  }

  const float trimPitch = constrain(PITCH_TRIM_DEG, -TRIM_DEG_MAX, TRIM_DEG_MAX);
  const float trimRoll = constrain(ROLL_TRIM_DEG, -TRIM_DEG_MAX, TRIM_DEG_MAX);
  if (transitionPhase == PHASE_TAKEOFF_SPOOL_UP && beforeLift) {
    takeoffAttitudePitchSpDeg = takeoffGroundPitchDeg;
    takeoffAttitudeRollSpDeg = takeoffGroundRollDeg;
  } else {
    const float step = TAKEOFF_LEVEL_SLEW_DEG_PER_S * dt;
    takeoffAttitudePitchSpDeg = moveToward(takeoffAttitudePitchSpDeg, trimPitch, step);
    takeoffAttitudeRollSpDeg = moveToward(takeoffAttitudeRollSpDeg, trimRoll, step);
  }
  pitchSetpoint = takeoffAttitudePitchSpDeg;
  rollSetpoint = takeoffAttitudeRollSpDeg;

  if (!beforeLift && takeoffAttitudeTransferS >= TAKEOFF_ATTITUDE_TRANSFER_S &&
      fabsf(takeoffAttitudePitchSpDeg - trimPitch) < 0.01f &&
      fabsf(takeoffAttitudeRollSpDeg - trimRoll) < 0.01f) {
    takeoffAttitudeProfileActive = false;
    Serial.println("[TAKEOFF] Attitude transfer complete; normal authority.");
  }
  return true;
}

static bool landingNearGround() {
  // Uu tien clearance MTF da tru 12 cm; khi mat MTF dung BMP trong cua so fallback.
  if (altitudeNow.rangeFresh) return altitudeNow.rangeAltitudeM <= LAND_NEAR_GROUND_M;
  if (altitudeNow.source) return altitudeNow.altitudeM <= LAND_NEAR_GROUND_M;
  return false;
}

static bool landingModeActive() {
  return mode == FS_LANDING || mode == FS_FAILSAFE;
}

static void updateLandingPhaseFromAltitude(float dt) {
  (void)dt;
  if (!landingModeActive() || transitionPhase == PHASE_LAND_TOUCHDOWN_DETECTION ||
      transitionPhase == PHASE_LAND_MOTOR_RAMP_DOWN) return;
  const bool touchdownCommit = altitudeNow.rangeFresh &&
                               altitudeNow.rangeAltitudeM <= ALT_LANDED_M &&
                               altitudeNow.verticalSpeedMps <= 0.05f;
  if (touchdownCommit) {
    // O <=10 cm va khong bay len: commit ha collective nhung van giu attitude.
    // Khong cho altitude PID keo drone bay len lai de tim vz=0.
    beginTouchdownDetection();
  } else if (transitionPhase != PHASE_LAND_GROUND_APPROACH && landingNearGround()) {
    setTransitionPhase(PHASE_LAND_GROUND_APPROACH);
  } else if (transitionPhase == PHASE_NONE) {
    setTransitionPhase(PHASE_LAND_CONTROLLED_DESCENT);
  }
}

static int touchdownMotorCommand(int startUs, float elapsedS) {
  const int reduced = startUs - (int)lroundf(LAND_TOUCHDOWN_DOWN_US_PER_S * elapsedS);
  // Ramp collective ve MOTOR_MIN; attitude mixer van chay o phia sau.
  return startUs > MOTOR_MIN_US ? max(MOTOR_MIN_US, reduced) : startUs;
}

static int touchdownThrottleCommand(float dt) {
  phaseElapsedS += dt;
  throttleCmd = touchdownMotorCommand(landingRampStartThrottle, phaseElapsedS);
  altitudeThrottleSlewF = (float)throttleCmd;
  altitudeThrottleSlewLimited = false;
  altitudeVelocitySetpointMps = 0.0f;
  altitudeIntegral = altitudeCorrectionUs = 0.0f;

  const bool stable = altitudeNow.rangeFresh &&
                      altitudeNow.rangeAltitudeM <= ALT_LANDED_M &&
                      fabsf(altitudeNow.verticalSpeedMps) <= ALT_LANDED_VZ_MPS;
  landedConfirmS = stable ? landedConfirmS + dt : 0.0f;
  if (landedConfirmS >= ALT_LANDED_CONFIRM_S ||
      phaseElapsedS >= LAND_TOUCHDOWN_TIMEOUT_S)
    beginLandingMotorRamp();
  return throttleCmd;
}

static void runLandingMotorRamp(float dt) {
  phaseElapsedS += dt;
  const float k = 1.0f - constrain(phaseElapsedS / LAND_MOTOR_RAMP_S, 0.0f, 1.0f);
  throttleCmd = IDLE_THROTTLE +
                (int)lroundf((landingRampStartThrottle - IDLE_THROTTLE) * k);
  escWriteAll(IDLE_THROTTLE + (int)lroundf((landingRampStartM1 - IDLE_THROTTLE) * k),
              IDLE_THROTTLE + (int)lroundf((landingRampStartM2 - IDLE_THROTTLE) * k),
              IDLE_THROTTLE + (int)lroundf((landingRampStartM3 - IDLE_THROTTLE) * k),
              IDLE_THROTTLE + (int)lroundf((landingRampStartM4 - IDLE_THROTTLE) * k));
  resetControllers();
  lastP = lastR = lastY = 0.0f;
  if (phaseElapsedS >= LAND_MOTOR_RAMP_S)
    disarmNow(fsLanding ? "failsafe landed" : "landed");
}

static int altitudeThrottle(float dt) {
  if (landingModeActive() && transitionPhase == PHASE_LAND_TOUCHDOWN_DETECTION)
    return touchdownThrottleCommand(dt);

  if (mode == FS_TAKEOFF) {
    takeoffElapsedS += dt;
    phaseElapsedS += dt;
    const float liftDeltaM = altitudeNow.rangeAltitudeM - takeoffGroundAltitudeM;
    // Khong cho nhieu range tren san kich liftoff som. Khung nay chi co luc
    // nang sau 1350 us, nen phai vua qua moc ground-transition vua tang cao
    // tuong doi so voi chinh mat dat luc nhan TAKEOFF.
    const bool liftPredicate = altitudeNow.rangeFresh &&
                               takeoffThrottleF >= (float)TAKEOFF_GROUND_TRANSITION_US &&
                               (liftDeltaM >= TAKEOFF_LIFTOFF_M ||
                                (liftDeltaM >= 0.025f &&
                                 altitudeNow.verticalSpeedMps >= TAKEOFF_LIFTOFF_VZ_MPS));
    liftoffConfirmS = liftPredicate ? liftoffConfirmS + dt : 0.0f;

    if (!takeoffLiftConfirmed) {
      if (liftoffConfirmS >= TAKEOFF_LIFTOFF_CONFIRM_S) {
        takeoffLiftConfirmed = true;
        takeoffAttitudeTransferS = 0.0f;
        spoolRatio = 1.0f;
        altitudeSetpointM = fmaxf(0.0f, altitudeNow.altitudeM);
        altitudeVelocitySetpointMps = 0.0f;
        // Ga roi dat cao hon ga bay tu do vi phai thoat mat dat. Nap san I-term
        // de desired = ga roi dat - TAKEOFF_BREAKAWAY_US ngay tick dau, khong
        // nhay ve HOVER_THROTTLE co dinh co the cao hon hover that.
        takeoffLiftThrottleUs = takeoffThrottleF - TAKEOFF_BREAKAWAY_US;
        altitudeIntegral = constrain(takeoffLiftThrottleUs - (float)HOVER_THROTTLE,
                                     -ALT_I_LIMIT_US, ALT_I_LIMIT_US);
        altitudeCorrectionUs = altitudeIntegral;
        altitudeThrottleSlewF = takeoffThrottleF;
        altitudeThrottleSlewLimited = false;
        // Optical flow chi cho van toc tuong doi. Moc (0,0) dung de giu phai
        // duoc tao tai diem cat canh that, khong phai vi tri calibration cu.
        positionForwardM = positionRightM = 0.0f;
        positionYawReferenceDeg = yawHeading;
        positionReferenceInitialized = true;
        resetHorizontalController();
        positionHoldFirstLockDone = false;  // cho phep 1 lan reset odometry khi hold bat lan dau
        setTransitionPhase(PHASE_TAKEOFF_CONTROLLED_ASCENT);
        Serial.printf("[TAKEOFF] Xac nhan roi dat %.2fs tai %.0fus, dz=%.3fm; reset moc XY.\n",
                      liftoffConfirmS, takeoffThrottleF, liftDeltaM);
      } else {
        // SPOOL_UP tang nhe toc do khoi dong; GROUND_TRANSITION van dung ramp
        // cham gan liftoff. Dat hover ma chua lift thi giu output va PI=0,
        // khong tich setpoint dich trong luc van con cham dat.
        const float groundRampUsPerS = transitionPhase == PHASE_TAKEOFF_SPOOL_UP
                                      ? TAKEOFF_SPOOL_RAMP_US_PER_S
                                      : TAKEOFF_RAMP_US_PER_S;
        const bool risingBeforeConfirm =
          transitionPhase == PHASE_TAKEOFF_GROUND_TRANSITION &&
          altitudeNow.rangeFresh &&
          altitudeNow.verticalSpeedMps > TAKEOFF_RAMP_HOLD_VZ_MPS;
        if (!risingBeforeConfirm)
          takeoffThrottleF = fminf((float)HOVER_THROTTLE,
                                  takeoffThrottleF + groundRampUsPerS * dt);
        if (transitionPhase == PHASE_TAKEOFF_SPOOL_UP &&
            takeoffThrottleF >= (float)TAKEOFF_GROUND_TRANSITION_US)
          setTransitionPhase(PHASE_TAKEOFF_GROUND_TRANSITION);
        const float span = fmaxf(1.0f, (float)HOVER_THROTTLE - (float)MOTOR_MIN_US);
        spoolRatio = constrain((takeoffThrottleF - (float)MOTOR_MIN_US) / span, 0.0f, 1.0f);
        altitudeSetpointM = fmaxf(0.0f, altitudeNow.altitudeM);
        altitudeVelocitySetpointMps = 0.0f;
        altitudeIntegral = altitudeCorrectionUs = 0.0f;
        altitudeThrottleSlewF = takeoffThrottleF;
        altitudeThrottleSlewLimited = false;

        if (transitionPhase == PHASE_TAKEOFF_GROUND_TRANSITION &&
            phaseElapsedS >= TAKEOFF_NO_RISE_S)
          startLanding(true, "khong phat hien roi dat");
        else if (takeoffElapsedS >= TAKEOFF_TIMEOUT_S)
          startLanding(true, "takeoff timeout");
        return (int)lroundf(takeoffThrottleF);
      }
    }
  }

  if (mode == FS_TAKEOFF) {
    // CONTROLLED_ASCENT dung trajectory hien co; ALTITUDE_CAPTURE chi doi phase,
    // khong tao buoc setpoint/velocity moi.
    altitudeSetpointM = fminf(ALT_TARGET_M, altitudeSetpointM + ALT_SETPOINT_SLEW_MPS * dt);
    // Drone leo nhanh hon setpoint thi setpoint bam theo do cao da dat (chi tang,
    // khong vuot ALT_TARGET_M). Neu drone bat dau roi, loi vi tri duong lap tuc
    // keo ga len thay vi vsp bi kep 0 (bay 09:24 roi tu 0.48 m xuong dat).
    if (takeoffLiftConfirmed && altitudeNow.source != ALT_SOURCE_COAST)
      altitudeSetpointM = fmaxf(altitudeSetpointM,
                                fminf(altitudeNow.altitudeM, ALT_TARGET_M));
    if (altitudeNow.altitudeM >= TAKEOFF_CLEARANCE_ARM_M)
      takeoffReachedClearance = true;
    if (transitionPhase == PHASE_TAKEOFF_CONTROLLED_ASCENT &&
        (altitudeSetpointM >= ALT_TARGET_M - ALT_HOLD_TOLERANCE_M ||
         altitudeNow.altitudeM >= ALT_TARGET_M - ALT_HOLD_TOLERANCE_M))
      setTransitionPhase(PHASE_TAKEOFF_ALTITUDE_CAPTURE);

    const bool fallingAfterClearance = takeoffReachedClearance && altitudeNow.source &&
                                       altitudeNow.altitudeM < TAKEOFF_FALL_ALT_M &&
                                       altitudeNow.verticalSpeedMps < TAKEOFF_FALL_VZ_MPS;
    takeoffFallConfirmS = fallingAfterClearance
                        ? takeoffFallConfirmS + dt : 0.0f;
    if (takeoffFallConfirmS >= TAKEOFF_FALL_CONFIRM_S)
      startLanding(true, "roi xuong khi cat canh");
    else if (takeoffElapsedS >= TAKEOFF_TIMEOUT_S)
      startLanding(true, "takeoff timeout");

    if (mode == FS_TAKEOFF &&
        fabsf(ALT_TARGET_M - altitudeNow.altitudeM) < ALT_HOLD_TOLERANCE_M &&
        fabsf(altitudeNow.verticalSpeedMps) < 0.15f) {
      holdConfirmS += dt;
      if (holdConfirmS >= 0.6f) {
        mode = FS_ALT_HOLD; modeReason = "ALT HOLD";
        transitionPhase = PHASE_NONE;
        phaseElapsedS = 0.0f;
        altitudeSetpointM = ALT_TARGET_M;
      }
    } else holdConfirmS = 0.0f;
  } else if (mode == FS_LANDING || mode == FS_FAILSAFE) {
    phaseElapsedS += dt;
    const float landRate = transitionPhase == PHASE_LAND_GROUND_APPROACH
                           ? ALT_LAND_NEAR_SLEW_MPS : ALT_LAND_SLEW_MPS;
    altitudeSetpointM = fmaxf(0.0f, altitudeSetpointM - landRate * dt);
  } else {
    altitudeSetpointM = ALT_TARGET_M;
  }

  if (altitudeNow.source == ALT_SOURCE_NONE) {
    // Giua ALT_COAST_MS va RANGE_FAILSAFE_MS, giu nguyen ga; safety se chuyen
    // sang LAND neu MTF that su mat qua 800 ms. Khong dap ga theo moi khe packet.
    if (mode != FS_LANDING && mode != FS_FAILSAFE) return throttleCmd;
    if (!blindLandStartMs) {
      blindLandStartMs = millis();
      blindLandStartThrottle = throttleCmd;
    }
    const float elapsed = (millis() - blindLandStartMs) * 0.001f;
    throttleCmd = max(MOTOR_MIN_US,
                      (int)lroundf(blindLandStartThrottle -
                                   BLIND_THROTTLE_DOWN_US_PER_S * elapsed));
    altitudeThrottleSlewF = (float)throttleCmd;
    altitudeThrottleSlewLimited = true;
    if ((uint32_t)(millis() - blindLandStartMs) >= BLIND_LAND_MS)
      tripSafety("blind landing timeout");
    return throttleCmd;
  }
  blindLandStartMs = 0;

  const float posError = soft_deadband(altitudeSetpointM - altitudeNow.altitudeM,
                                       ALT_POS_DEADBAND_M);
  float rawVelocitySp = constrain(ALT_POS_KP * posError,
                                  -ALT_VEL_MAX_DOWN_MPS, ALT_VEL_MAX_UP_MPS);
  // Khi TAKEOFF van o duoi dich cuoi, khong duoc bien viec bay nhanh hon
  // trajectory thanh lenh ha xuong. vsp=0 van cho velocity PID ha ga de ham
  // toc do di len, nhung khong keo drone quay lai setpoint trung gian.
  if (mode == FS_TAKEOFF && altitudeNow.altitudeM < ALT_TARGET_M)
    rawVelocitySp = fmaxf(0.0f, rawVelocitySp);
  if (landingModeActive() && landingNearGround())
    rawVelocitySp = fmaxf(rawVelocitySp, -ALT_LAND_NEAR_MAX_DOWN_MPS);
  const float velocityStep = (rawVelocitySp >= altitudeVelocitySetpointMps
                              ? ALT_VEL_ACCEL_UP_MPS2 : ALT_VEL_ACCEL_DOWN_MPS2) * dt;
  altitudeVelocitySetpointMps += constrain(rawVelocitySp - altitudeVelocitySetpointMps,
                                           -velocityStep, velocityStep);
  const float velocityError = soft_deadband(
    altitudeVelocitySetpointMps - altitudeNow.verticalSpeedMps, ALT_VEL_DEADBAND_MPS);
  // Co slew cua tick truoc cung la bao hoa actuator; neu bo qua, I-term se tich
  // luy trong luc PWM dang bi gioi han toc do va lai gay vot ga sau do.
  const bool saturated = mixLimit.thr_hi || mixLimit.thr_lo ||
                         altitudeThrottleSlewLimited;
  const float pre = ALT_VEL_KP_US_PER_MPS * velocityError + altitudeIntegral;
  const bool ownHigh = pre >= ALT_CORRECTION_UP_US;
  const bool ownLow = pre <= -ALT_CORRECTION_DOWN_US;
  // COAST chi la ngoai suy tu Vz cu, khong phai phep do: khong tich phan tren
  // du lieu do, giu nguyen I de khi sensor quay lai khong co buoc ga.
  const bool measured = altitudeNow.source != ALT_SOURCE_COAST;
  const bool takeoffTransient = mode == FS_TAKEOFF &&
                                velocityError <= -TAKEOFF_I_MAX_VERR_MPS;
  if (measured && !takeoffTransient &&
      ((!saturated && !ownHigh && !ownLow) || (ownHigh && velocityError < 0.0f) ||
       (ownLow && velocityError > 0.0f) ||
       (saturated && altitudeIntegral * velocityError < 0.0f))) {
    altitudeIntegral += ALT_VEL_KI_US_PER_M * velocityError * dt;
    altitudeIntegral = constrain(altitudeIntegral, -ALT_I_LIMIT_US, ALT_I_LIMIT_US);
  }
  altitudeCorrectionUs = constrain(ALT_VEL_KP_US_PER_MPS * velocityError + altitudeIntegral,
                                   -ALT_CORRECTION_DOWN_US, ALT_CORRECTION_UP_US);

  const bool landing = mode == FS_LANDING || mode == FS_FAILSAFE;
  float desiredThrottle = (float)HOVER_THROTTLE + altitudeCorrectionUs;
  if (landing) {
    const float landingHeadroom = landingNearGround()
                                ? LAND_NEAR_THROTTLE_HEADROOM_US
                                : LAND_THROTTLE_HEADROOM_US;
    desiredThrottle = fminf(desiredThrottle,
                            fminf((float)HOVER_THROTTLE + landingHeadroom,
                                  LAND_THROTTLE_MAX_US));
  } else {
    // Slew van chan thay doi dot ngot; cho PID dung het authority ha de sua
    // hover feed-forward dang cao hon thuc te, thay vi khoa cung tai H-35 us.
    desiredThrottle = fmaxf(desiredThrottle,
                            (float)HOVER_THROTTLE - ALT_CORRECTION_DOWN_US);
    if (mode == FS_TAKEOFF && takeoffLiftConfirmed &&
        altitudeNow.altitudeM < TAKEOFF_SUPPORT_ALT_M &&
        phaseElapsedS < TAKEOFF_SUPPORT_TIME_S) {
      desiredThrottle = fmaxf(desiredThrottle,
                              takeoffLiftThrottleUs - TAKEOFF_SUPPORT_MARGIN_US);
    }
  }
  desiredThrottle = constrain(desiredThrottle, (float)MOTOR_MIN_US,
                              (float)HOVER_MAX_ALLOWED);

  // Slew hai chieu. Landing van co quyen tang nhe de ham roi, nhung khong con
  // nhay tuc thoi len ga cao; tran tuyet doi landing mac dinh la 1470 us.
  const bool arrestLandingFall = landing && altitudeNow.rangeFresh &&
                                 altitudeNow.rangeAltitudeM > LAND_FALL_ARREST_MIN_ALT_M &&
                                 altitudeNow.verticalSpeedMps < LAND_FALL_ARREST_VZ_MPS;
  const float upRate = landing
                     ? (arrestLandingFall ? LAND_FALL_ARREST_UP_US_PER_S
                                          : LAND_THROTTLE_UP_US_PER_S)
                     : ALT_THROTTLE_UP_US_PER_S;
  const float downRate = landing
    ? (landingNearGround() ? LAND_NEAR_THROTTLE_DOWN_US_PER_S
                           : LAND_THROTTLE_DOWN_US_PER_S)
    : ALT_THROTTLE_DOWN_US_PER_S;
  const float maxStep = (desiredThrottle >= altitudeThrottleSlewF ? upRate : downRate) * dt;
  const float throttleDelta = desiredThrottle - altitudeThrottleSlewF;
  altitudeThrottleSlewLimited = fabsf(throttleDelta) > maxStep + 0.01f;
  altitudeThrottleSlewF += constrain(throttleDelta, -maxStep, maxStep);
  altitudeThrottleSlewF = constrain(altitudeThrottleSlewF, (float)MOTOR_MIN_US,
                                    (float)HOVER_MAX_ALLOWED);
  return (int)lroundf(altitudeThrottleSlewF);
}

static void runFlightControl(float dt) {
  if (landingModeActive()) {
    updateLandingPhaseFromAltitude(dt);
    if (transitionPhase == PHASE_LAND_MOTOR_RAMP_DOWN) {
      runLandingMotorRamp(dt);
      return;
    }
  }

  throttleCmd = altitudeThrottle(dt);
  if (!airborne()) {
    escWriteAll(IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE);
    lastP = lastR = lastY = 0.0f;
    return;
  }
  // altitudeThrottle() co the kich abort pre-lift ngay trong tick nay.
  if (landingModeActive() && transitionPhase == PHASE_LAND_MOTOR_RAMP_DOWN) {
    runLandingMotorRamp(dt);
    return;
  }

  const bool groundTransition = mode == FS_TAKEOFF && !takeoffLiftConfirmed;
  if (!updateTakeoffAttitudeProfile(dt)) {
    if (landingModeActive() && transitionPhase == PHASE_LAND_MOTOR_RAMP_DOWN)
      runLandingMotorRamp(dt);
    return;
  }
  const bool attitudeTransfer = mode == FS_TAKEOFF && takeoffLiftConfirmed &&
                                takeoffAttitudeTransferS < TAKEOFF_ATTITUDE_TRANSFER_S;
  float positionBasePitch = constrain(PITCH_TRIM_DEG, -TRIM_DEG_MAX, TRIM_DEG_MAX);
  float positionBaseRoll = constrain(ROLL_TRIM_DEG, -TRIM_DEG_MAX, TRIM_DEG_MAX);
  float positionAuthority = 1.0f;
  float positionTotalLimit = POS_HOLD_MAX_TILT_DEG;
  if (mode == FS_TAKEOFF && takeoffAttitudeProfileActive) {
    // Giu nguyen attitude profile lam nen. Sau khi lift, dua correction ngang
    // vao theo cung alpha voi handover mixer; tren dat authority van bang 0.
    positionBasePitch = takeoffAttitudePitchSpDeg;
    positionBaseRoll = takeoffAttitudeRollSpDeg;
    positionAuthority = takeoffLiftConfirmed
      ? constrain(takeoffAttitudeTransferS / TAKEOFF_ATTITUDE_TRANSFER_S, 0.0f, 1.0f)
      : 0.0f;
    positionTotalLimit = TAKEOFF_GROUND_ABORT_ANGLE_DEG;
  }
  // Giu XY trong controlled landing/failsafe neu flow con tot. Khi touchdown,
  // tat correction XY nhung van chay attitude PID de giu than level.
  const bool touchdownPhase = landingModeActive() &&
                              transitionPhase == PHASE_LAND_TOUCHDOWN_DETECTION;
  // flowAidFault: flow va IMU mau thuan, giu vi tri theo flow co the day sai chieu.
  updatePositionHold(dt, groundTransition || touchdownPhase || flowAidFault,
                     positionBasePitch, positionBaseRoll,
                     positionAuthority, positionTotalLimit);
  updateAttitudeTrimObserver(dt, groundTransition || touchdownPhase);
  {
    // Bu lech goc MPU: tren san/touchdown khong bu, luc handover tang dan.
    const float trimScale = (groundTransition || touchdownPhase) ? 0.0f : positionAuthority;
    pitchSetpoint = constrain(pitchSetpoint - trimScale * attTrimPitchDeg,
                              -ATT_TRIM_SETPOINT_LIMIT_DEG, ATT_TRIM_SETPOINT_LIMIT_DEG);
    rollSetpoint = constrain(rollSetpoint - trimScale * attTrimRollDeg,
                             -ATT_TRIM_SETPOINT_LIMIT_DEG, ATT_TRIM_SETPOINT_LIMIT_DEG);
  }
  const float iGate = (groundTransition || attitudeTransfer || touchdownPhase) ? 0.0f : 1.0f;

  lastP = cascaded_compute(&pitchAxis, pitchSetpoint, pitch, pitchRate, dt,
                           mixLimit.pitch, iGate);
  lastR = cascaded_compute(&rollAxis,  rollSetpoint,  roll,  rollRate,  dt,
                           mixLimit.roll,  iGate);

  // Giu huong: dang spool hoac co lenh xoay thi moc bam theo huong hien tai.
  float yawSp = constrain(yawRateSetpoint, -MAX_YAW_RATE, MAX_YAW_RATE);
  if (YAW_ANGLE_KP > 0.0f) {
    if (groundTransition || fabsf(yawRateSetpoint) > 1.0f) {
      yawHold = yawHeading;
    } else {
      yawSp = constrain(sqrt_controller(wrap180(yawHold - yawHeading),
                                        YAW_ANGLE_KP, ANGLE_ACCEL_MAX, dt),
                        -MAX_YAW_RATE, MAX_YAW_RATE);
    }
  }
  yawRatePid.i_gate = iGate;
  lastY = pid_compute(&yawRatePid, yawSp, yawRate, dt, mixLimit.yaw);

  int m1, m2, m3, m4;
  // PID xu ly sai so dong; feed-forward xu ly moment tai tinh do pin/CG lech.
  // Tach hai thanh phan tranh dung angle trim (gay gia toc ngang) hoac tang
  // Kp/Kd (gay rung) de chua mot tai gan nhu hang dinh.
  const float pMix = lastP * MIX_PITCH_SIGN + cgPitchCompensation((float)throttleCmd);
  const float rMix = lastR * MIX_ROLL_SIGN + cgRollCompensation((float)throttleCmd);
  const float yMix = lastY * MIX_YAW_SIGN + yawTorqueCompensation((float)throttleCmd);
  if (groundTransition) {
    motorMixGroundLimited((float)throttleCmd, pMix, rMix, yMix, &m1, &m2, &m3, &m4);
  } else if (attitudeTransfer) {
    const float alpha = takeoffAttitudeTransferS / TAKEOFF_ATTITUDE_TRANSFER_S;
    motorMixTakeoffTransfer((float)throttleCmd, pMix, rMix, yMix, alpha,
                            &m1, &m2, &m3, &m4);
  } else {
    motor_mix(angleBoost((float)throttleCmd), pMix, rMix, yMix, &m1, &m2, &m3, &m4);
  }
  if (touchdownPhase) {
    // Touchdown latch: attitude PID van chay nhung chi duoc GIAM tung motor.
    // Bat co bao hoa de khau I (da khoa bang iGate=0) khong hoc tu phan bi cat.
    const bool cut = m1 > touchdownCapM1 || m2 > touchdownCapM2 ||
                     m3 > touchdownCapM3 || m4 > touchdownCapM4;
    m1 = min(m1, touchdownCapM1); m2 = min(m2, touchdownCapM2);
    m3 = min(m3, touchdownCapM3); m4 = min(m4, touchdownCapM4);
    touchdownCapM1 = m1; touchdownCapM2 = m2; touchdownCapM3 = m3; touchdownCapM4 = m4;
    if (cut) mixLimit.roll = mixLimit.pitch = mixLimit.yaw = mixLimit.thr_hi = true;
  }
  escWriteAll(m1, m2, m3, m4);
}

// Mot chu ky dieu khien. Thu tu ArduPilot: uoc luong -> dieu khien -> XUAT MOTOR,
// moi viec phu (telemetry/serial/OLED) day xuong sau cung.
static void controlTick(uint32_t nowUs) {
  const uint32_t rawDtUs = nowUs - lastCtrlUs;
  controlDtUs = rawDtUs;
  if (rawDtUs > controlDtWindowMaxUs) controlDtWindowMaxUs = rawDtUs;
  float dt = (float)rawDtUs * 1e-6f;
  lastCtrlUs = nowUs;
  dt = constrain(dt, 0.0005f, 0.05f);

  // Doc that bai 4 lan (core 0 dang ghi) thi giu ban doc gan nhat; tuoi mau
  // duoc kiem tra ngay ben duoi.
  altitudeRead(&altitudeNow);
  sanitizeAltitudeSnapshot(&altitudeNow);
  if (!altitudeNow.publishedMs ||
      (uint32_t)(millis() - altitudeNow.publishedMs) > ALTITUDE_SNAPSHOT_STALE_MS) {
    altitudeNow.source = ALT_SOURCE_NONE;
    altitudeNow.rangeFresh = altitudeNow.baroFresh = altitudeNow.flowFresh = false;
    altitudeNow.rangeAgeMs = altitudeNow.baroAgeMs = altitudeNow.flowAgeMs = UINT32_MAX;
  }
  updateThrottleAndLink(dt);

  ImuSample mean;
  bool imuOk = accumMean(&imuAcc, &mean);
  clipCount += imuAcc.clip;
  accumReset(&imuAcc);

  if (imuOk) {
    ctrlCount++;
    estimateAttitude(&mean, dt);
    altitudeTiltCos = (isfinite(pitch) && isfinite(roll))
                    ? cosf(pitch * DEG_TO_RAD) * cosf(roll * DEG_TO_RAD)
                    : 1.0f;
    altitudeGyroPitchDps = isfinite(pitchRate) ? pitchRate : 0.0f;
    altitudeGyroRollDps = isfinite(rollRate) ? rollRate : 0.0f;
    altitudeGyroYawDps = isfinite(yawRate) ? yawRate : 0.0f;
    if (isfinite(pitch) && isfinite(roll)) {
      const float cp = fmaxf(FLOW_TILT_COS_MIN, cosf(pitch * DEG_TO_RAD));
      const float cr = fmaxf(FLOW_TILT_COS_MIN, cosf(roll * DEG_TO_RAD));
      altitudePitchCos2 = cp * cp;
      altitudeRollCos2 = cr * cr;
    }
  }
  altitudeFlowCalAllowed = (mode == FS_DISARMED);
  altitudeImuStill = imuOk && imuStill && mode == FS_DISARMED;

  // Odometry chay doc lap flight mode de moc ngang la vi tri calib, khong phai
  // frame flow dau tien sau khi da roi dat.
  updateHorizontalOdometry(dt);
  updateFlowSignTest(dt);

  updateAltitudeSafety(dt);
  if (mode != FS_DISARMED && motorPreviewLocked) motorPreviewReset();

  if (mode == FS_TRIPPED) {
    runTripRamp(dt);
  } else if (mode == FS_DISARMED) {
    escWriteAll(IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE);
    lastP = lastR = lastY = 0.0f;
    // Thu motor bang tay: chi tinh de hien thi, ESC giu IDLE_THROTTLE o tren.
    if (imuOk) updateMotorPreview(dt);
    else motorPreviewReset();
    if (imuOk) updateAutoArm(dt);
  } else if (mode == FS_ARMED_IDLE) {
    runArmedIdle(dt);
  } else if (imuOk && airborne()) {
    runFlightControl(dt);
  }

  if (nowUs - lastRateUs >= 1000000UL) {
    lastRateUs = nowUs;
    loopHz     = ctrlCount;
    ctrlCount  = 0;
    controlDtMaxUs = controlDtWindowMaxUs;
    controlDtWindowMaxUs = 0;
  }
  if (nowUs - lastTelemUs >= TELEM_US) {
    lastTelemUs = nowUs;
    telemPublish();
#if ENABLE_OLED
    // OLED ve 4 lan/s; chup du lieu cung nhip telemetry, khong can 250 Hz.
    oledPublish();
#endif
  }
  if (nowUs - lastSerialUs >= SERIAL_US) {
    lastSerialUs = nowUs;
    printTelemetry();
  }
  controlWdtFeed(mode);
}

void loop() {
  if (otaInProgress) {
    // Dang ghi flash: khong chay dieu khien, chi giu ESC o IDLE.
    escWriteAll(IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE, IDLE_THROTTLE);
    delay(20);
    return;
  }
  uint32_t nowUs;
#if IMU_DRDY_ENABLE
  if (imuDrdyActive) {
    // Ngu toi khi ISR bao co mau moi. Gia tri tra ve la so xung tu lan truoc:
    // lon hon 1 nghia la vong lap tre va da bo qua mau.
    const uint32_t pulses = ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(IMU_DRDY_TIMEOUT_MS));
    nowUs = micros();
    if (pulses == 0) {
      imuDrdyActive = false;
      detachInterrupt(digitalPinToInterrupt(MPU_INT_PIN));
      nextSampleUs = nowUs + SAMPLE_US;
      Serial.println("[IMU] CANH BAO: mat xung INT, chuyen sang doc theo micros().");
    } else if (pulses > 1) {
      loopOverrun = true;
      controlOverrunCount++;
      imuDrdySkipped += pulses - 1;
    } else {
      loopOverrun = false;
    }
  } else
#endif
  {
    nowUs = micros();
    if ((int32_t)(nowUs - nextSampleUs) < 0) return;

    if ((int32_t)(nowUs - nextSampleUs) > (int32_t)SAMPLE_US) {
      nextSampleUs = nowUs + SAMPLE_US;      // tre qua 1 chu ky -> bo nhip lo
      loopOverrun  = true;
      controlOverrunCount++;
    } else {
      nextSampleUs += SAMPLE_US;
      loopOverrun   = false;
    }
  }

  ImuSample s;
  if (mpuReadRaw(&s)) {
    sensorFailCount = 0;
    trackVibration(&s);
    accumAdd(&imuAcc, &s);
  } else if (++sensorFailCount >= SENSOR_FAIL_LIMIT) {
    tripSafety("Mat ket noi MPU6050");
  }

  if (++sampleTick >= IMU_OVERSAMPLE) {
    sampleTick = 0;
    controlTick(nowUs);
  }
}

