# DRONEV3

Quadcopter X dùng ESP32 tự cất cánh, giữ 1,00 m từ đáy drone tới mặt đất và giữ
vị trí ngang bằng optical flow. Cảm biến: MPU6050, MTF01P (ToF và optical flow),
BMP388. Lệnh và telemetry đi qua ESP-NOW tới một ESP32 làm trạm sender.

Firmware hiện hành là `drone_alt_hold_1m`, cấu hình `0xA41F1206`. Bản này đã biên
dịch nhưng chưa bay thử.

## Bắt đầu từ đâu

| Muốn | Mở |
|---|---|
| Đọc tổng quan hệ thống trong trình duyệt | [docs/drone_manual/drone-alt-hold-manual.html](docs/drone_manual/drone-alt-hold-manual.html) |
| Build, nạp, vận hành, đọc OLED | [drone_alt_hold_1m/README.md](drone_alt_hold_1m/README.md) |
| Thiết kế chi tiết | [drone_alt_hold_1m/docs/ARCHITECTURE.md](drone_alt_hold_1m/docs/ARCHITECTURE.md) |
| Giá trị mọi tham số | [drone_alt_hold_1m/docs/PARAMETERS.md](drone_alt_hold_1m/docs/PARAMETERS.md) |
| Quy trình thử trước khi bay | [drone_alt_hold_1m/docs/TEST_PLAN.md](drone_alt_hold_1m/docs/TEST_PLAN.md) |
| Lịch sử bay và các lần sửa | [drone_alt_hold_1m/docs/HISTORY.md](drone_alt_hold_1m/docs/HISTORY.md) |

```sh
arduino-cli compile --fqbn esp32:esp32:esp32 drone_alt_hold_1m
arduino-cli compile --fqbn esp32:esp32:esp32 drone_alt_hold_1m/sender_1m
```

## Thư mục

| Thư mục | Nội dung |
|---|---|
| `drone_alt_hold_1m/` | Firmware bay, sketch sender, tài liệu, công cụ `gen_params.py` và `serial_log.py`, log, bản cũ trong `backup/` |
| `docs/drone_manual/` | Sổ tay HTML gọn (bản hiện hành) và sách 13 chương cũ cùng mã học tập |
| `firmware_lab/` | Firmware tham khảo (Flix fork trên XIAO ESP32-S3). Phần cứng khác, chỉ để học cách làm |
| `main/` | Firmware ESP-NOW đời đầu, sketch hiệu chuẩn ESC `cali` và `PIN_MAPPING.md` |
| `graphify-out/` | Knowledge graph của repo, sinh bằng `graphify` |

Nội dung repo này trước ngày 30-11-2026 (firmware `0xA41F1001` đặt ở gốc repo)
được chuyển nguyên vẹn vào `drone_alt_hold_1m/backup/github_cfgA41F1001/`.

## Lưu ý

Mật khẩu OTA và hai khóa ESP-NOW trong code là khóa mẫu để bring-up. Repo này
công khai, nên đổi chúng trên cả drone và sender trước khi bay ở nơi có người lạ.
