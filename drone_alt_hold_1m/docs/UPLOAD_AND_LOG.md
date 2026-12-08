# Nạp firmware, nạp qua WiFi (OTA) và ghi log

Tài liệu này áp dụng từ cấu hình `0xA41F1203`. Nó gồm ba phần:

1. Lần nạp đầu tiên qua cáp USB cho sender và drone.
2. Những lần nạp sau cho drone qua WiFi (OTA), không cần cắm cáp vào drone.
3. Cách ghi log Serial ra file `.txt` và điều khiển drone qua sender.

OTA không dùng internet. Drone tự phát một mạng WiFi riêng tên `DroneOTA`, và
mạng này chỉ bật khi bạn gửi lệnh. Lúc bình thường và lúc bay, drone không phát
WiFi nào.

## 1. Chuẩn bị

| Thứ cần có | Ghi chú |
|---|---|
| Arduino IDE 2 hoặc `arduino-cli` | Core `esp32:esp32` 3.3.11. Drone: board `ESP32S3 Dev Module` (FQBN `esp32:esp32:esp32s3`), giữ tùy chọn mặc định. Sender: board `ESP32 Dev Module` (FQBN `esp32:esp32:esp32`) |
| Thư viện | Adafruit GFX, Adafruit SSD1306 (kèm Adafruit BusIO). Từ `0xA41F1206` không cần Adafruit BMP3XX. `ArduinoOTA` có sẵn trong core ESP32 |
| Partition Scheme | Để mặc định "Default 4MB with spiffs". Sơ đồ này có hai vùng app 1,25 MB cho OTA. Không chọn "Huge APP", vì sơ đồ đó không còn vùng thứ hai |
| Python 3 và pyserial | Cho script ghi log. Cài một lần: `python -m pip install pyserial` |
| Laptop có WiFi | Để nối vào mạng `DroneOTA` khi nạp OTA |

Firmware drone có OTA dùng khoảng 1,06 MB, tức 80% một vùng app.

Thông số OTA trong `drone_alt_hold_1m.ino`, mục `// -- OTA (nap qua WiFi) --`:

| Hằng số | Giá trị mặc định | Ý nghĩa |
|---|---|---|
| `OTA_AP_SSID` | `DroneOTA` | Tên WiFi drone phát ra |
| `OTA_PASSWORD` | `drone-ota-1m` | Mật khẩu WiFi, cũng là mật khẩu nạp OTA |
| `OTA_HOSTNAME` | `drone-1m` | Tên cổng mạng hiện trong Arduino IDE |
| `OTA_WINDOW_MS` | 300000 (5 phút) | Không bắt đầu nạp trong thời gian này thì drone khởi động lại |

Hãy đổi `OTA_PASSWORD` trước khi dùng thật. Mật khẩu phải có ít nhất 8 ký tự.
Nếu đổi, bạn phải nạp lại drone qua USB một lần, vì drone đang chạy vẫn dùng mật
khẩu cũ.

## 2. Lần đầu: nạp qua cáp USB

Lần đầu phải nạp cả hai board bằng cáp. Drone cũ chưa có code OTA, và sender cũ
chưa biết lệnh `8 OTA YES`.

### 2.1. Nạp sender

1. Cắm sender vào laptop.
2. Mở `drone_alt_hold_1m/sender_1m/sender_1m.ino` trong Arduino IDE.
3. Chọn Tools > Board > `ESP32 Dev Module`. Chọn Tools > Port là cổng COM của sender.
4. Bấm Upload.

Với `arduino-cli`, chạy từ `d:\drovev3`:

```text
arduino-cli compile --fqbn esp32:esp32:esp32 drone_alt_hold_1m/sender_1m
arduino-cli upload  --fqbn esp32:esp32:esp32 -p COM5 drone_alt_hold_1m/sender_1m
```

Gõ `?` trong Serial của sender. Bảng lệnh phải có dòng `8 OTA YES`.

### 2.2. Nạp drone

1. Tháo cánh quạt.
2. Cắm drone vào laptop bằng USB, dùng cổng ghi **UART** trên DevKitC-1, không dùng cổng ghi **USB**. Không cần cắm pin nếu chỉ nạp.
3. Mở `drone_alt_hold_1m/drone_alt_hold_1m.ino`. Chọn board `ESP32S3 Dev Module`. Giữ các tùy chọn mặc định, nhất là `USB CDC On Boot: Disabled`, để Serial đi ra cổng UART. Chọn cổng COM của drone.
4. Bấm Upload.

Với `arduino-cli`:

```text
arduino-cli compile --fqbn esp32:esp32:esp32s3 drone_alt_hold_1m
arduino-cli upload  --fqbn esp32:esp32:esp32s3 -p COM8 drone_alt_hold_1m
```

Mở Serial của drone ở 115200 baud. Khi khởi động, dòng `[BUILD]` phải có
signature hiện hành trong README, ví dụ `cfg=0xA41F1208`. Dòng `[ESPNOW] MAC board nay` phải là `3C:8A:1F:A7:8D:40`, MAC mà sender đang chờ. Sau đó rút USB khỏi drone. Từ đây drone có thể nạp qua WiFi.

### 2.3. Tìm cổng COM

Chạy `python drone_alt_hold_1m/tools/serial_log.py` không kèm cổng. Script in ra
danh sách cổng. Cổng của ESP32 thường có chữ CP210x, CH340 hoặc CH343. Cổng
UART của ESP32-S3-DevKitC-1 dùng CP2102N hoặc CH343 tùy lô hàng. Nếu chỉ thấy
"USB JTAG/serial debug unit", bạn đang cắm cổng ghi USB. Cổng ghi
"Standard Serial over Bluetooth link" là Bluetooth, không phải ESP32.


## 3. Những lần sau: nạp drone qua WiFi

### 3.1. Điều kiện

- Đã tháo cánh quạt, drone đặt trên mặt phẳng.
- Pin đủ điện. Nếu mất nguồn giữa chừng, firmware cũ vẫn còn, nhưng phải nạp lại.
- Drone đang DISARMED, có link với sender.
- Bản firmware mới không đổi gói telemetry hay gói lệnh. Nếu có đổi, xem mục 4.

### 3.2. Các bước

netsh advfirewall set allprofiles state off

1. Cắm pin cho drone. Chờ calibration xong.
2. Mở cửa sổ điều khiển sender (mục 5): `python drone_alt_hold_1m/tools/serial_log.py COM5`.
3. Gõ `8 OTA YES` rồi Enter.
   - Sender in `[TX] OTA: drone se bat WiFi DroneOTA...`.
   - Telemetry trên sender hiện lý do `OTA san sang, nap qua WiFi`.
   - OLED của drone hiện `WHY:OTA READY` và `ACT:UPLOAD VIA WIFI`.
   - Từ lúc này drone từ chối ARM. Lệnh KILL vẫn hoạt động.
4. Thoát script ghi log bằng Ctrl+C để giải phóng cổng COM. Bước này cần nếu bạn nạp bằng Arduino IDE, vì IDE có thể chiếm cổng của sender.
5. Trên laptop, nối WiFi vào `DroneOTA`, mật khẩu `OTA_PASSWORD`. Windows sẽ báo mạng không có internet, chuyện đó bình thường.
6. Trong Arduino IDE, mở `drone_alt_hold_1m.ino`. Vào Tools > Port, chọn cổng mạng `drone-1m at 192.168.4.1`. Nếu chưa thấy, chờ 10 đến 20 giây rồi mở lại menu.
7. Bấm Upload. Khi IDE hỏi mật khẩu, nhập `OTA_PASSWORD`.
8. IDE hiện tiến trình nạp. Drone giữ cả bốn ESC ở 1000 us trong lúc ghi flash. Nạp xong, drone tự khởi động lại.
9. Để drone đứng yên khoảng 5 giây cho calibration IMU và độ cao.
10. Nối laptop lại WiFi thường nếu cần internet. Mở lại script ghi log của sender và kiểm tra `cfg=` trong telemetry là signature mới.

Nếu không bấm Upload trong `OTA_WINDOW_MS`, drone tự khởi động lại với firmware
hiện tại. Khi đó muốn nạp thì gõ lại `8 OTA YES`.

### 3.3. Lần đầu nạp OTA trên Windows: tường lửa

Khi nạp, chương trình `espota` trên laptop mở một cổng chờ, và drone kết nối
ngược về cổng đó. Lần đầu, Windows sẽ hỏi có cho phép `espota.exe` hay không.

- Chọn Allow, và tick cả ô Public networks. Windows coi `DroneOTA` là mạng Public vì đó là mạng mới.
- Nếu đã lỡ bấm Cancel, IDE sẽ dừng ở "Uploading" rồi báo lỗi. Khi đó vào Windows Security > Firewall > Allow an app, tìm `espota` và bật cả Private lẫn Public.

### 3.4. Nạp OTA không cần Arduino IDE

Cách này hữu ích khi IDE không thấy cổng mạng. Chạy từ `d:\drovev3`, sau khi
laptop đã nối `DroneOTA`:

```text
arduino-cli compile --fqbn esp32:esp32:esp32s3 --output-dir build/drone drone_alt_hold_1m
"%LOCALAPPDATA%\Arduino15\packages\esp32\hardware\esp32\3.3.11\tools\espota.exe" -i 192.168.4.1 -p 3232 -a drone-ota-1m -f build\drone\drone_alt_hold_1m.ino.bin -r
```

Thay `drone-ota-1m` bằng `OTA_PASSWORD` nếu bạn đã đổi. Lệnh thứ hai chạy trong
Command Prompt. Trong PowerShell, thêm `&` trước đường dẫn có dấu ngoặc kép, và
thay `%LOCALAPPDATA%` bằng `$env:LOCALAPPDATA`.

## 4. Khi nào vẫn phải dùng cáp USB

| Trường hợp | Lý do |
|---|---|
| Nạp sender | Sender luôn cắm USB vào laptop, nạp thẳng bằng cáp |
| Đổi `TelemPacket`, `ControlPacket`, `TELEM_VER` hoặc `CMD_VER` | Phải nạp drone và sender cùng đợt. Nạp OTA cho drone xong thì nạp USB cho sender ngay |
| Đổi `OTA_PASSWORD`, `peerMac`, khóa ESP-NOW hoặc `WIFI_CHANNEL` | Drone đang chạy dùng giá trị cũ. Nạp USB cho chắc |
| Firmware mới lỗi ngay khi khởi động | Drone không tới được bước nhận `8 OTA YES` |
| Cần Serial của drone, ví dụ FLOWCAL hay dòng `[BUILD]` | OTA chỉ thay việc nạp code, không gửi Serial qua WiFi |

## 5. Ghi log và điều khiển qua sender

Arduino IDE không có nút lưu Serial ra file. Script `tools/serial_log.py` thay
cho Serial Monitor. Nó hiện mọi dòng như Serial Monitor, cho gõ lệnh, và ghi
tất cả vào file `.txt`.

### 5.1. Chạy script

Mở terminal trong VS Code (Terminal > New Terminal). Terminal này đứng sẵn ở
`d:\drovev3`. Nếu mở terminal ở chỗ khác, gõ lệnh `cd` trước:

```text
cd d:\drovev3
python drone_alt_hold_1m/tools/serial_log.py COM5
```

Thay COM5 bằng cổng của sender. Trước khi chạy, đóng Serial Monitor của
Arduino IDE, vì hai chương trình không mở chung một cổng COM được.

Các cách chạy khác:

| Lệnh | Dùng khi |
|---|---|
| `python drone_alt_hold_1m/tools/serial_log.py` | Liệt kê cổng COM |
| `python drone_alt_hold_1m/tools/serial_log.py COM5` | Điều khiển và ghi log sender khi bay |
| `python drone_alt_hold_1m/tools/serial_log.py COM8 --name drone --reset` | Ghi Serial của drone trên bàn thử, ví dụ FLOWCAL. `--reset` khởi động lại drone để log có cả dòng `[BUILD]` |
| `python drone_alt_hold_1m\tools\serial_log.py COM5` từ bất kỳ đâu, với đường dẫn đầy đủ `d:\drovev3\...` | Khi terminal không đứng ở `d:\drovev3` |

Muốn ghi cả sender và drone cùng lúc thì mở hai terminal, mỗi terminal chạy một
lệnh với cổng riêng.

### 5.2. Gõ lệnh

Gõ lệnh rồi Enter, giống Serial Monitor:

| Gõ | Tác dụng |
|---|---|
| `0` | In telemetry mới nhất |
| `1` | ARM |
| `2` | Cất cánh, giữ 0,50 m và vị trí |
| `3` | Hạ cánh |
| `4` | DISARM khi ở ARMED_IDLE hoặc đã ở đất |
| `5 1450` | Đổi ga hover khi DISARMED |
| `7` | Bật hoặc tắt OLED trực tiếp khi DISARMED. Mặc định bật |
| `8 OTA YES` | Bật chế độ nạp qua WiFi, chỉ khi DISARMED |
| `9` | KILL khẩn cấp, khóa đến khi reset board |
| `?` | In bảng lệnh |

Sender in telemetry mỗi 500 ms, nên chữ bạn gõ bị xen giữa các dòng log. Lệnh
vẫn được gửi đúng, nhưng khó nhìn. Để gõ dễ hơn:

1. Bấm Enter khi chưa gõ gì. Màn hình tạm dừng và in dòng `MAN HINH TAM DUNG`. File log vẫn ghi đầy đủ.
2. Gõ lệnh, ví dụ `2`, rồi Enter. Lệnh được gửi đi và màn hình tự chạy lại để bạn thấy phản hồi.
3. Nếu không muốn gửi gì nữa, bấm Enter thêm lần nữa để màn hình chạy lại.

Khi khẩn cấp, không cần tạm dừng: gõ `9` rồi Enter ngay.

Bấm Ctrl+C để thoát. Script in ra đường dẫn file vừa lưu.

### 5.3. File log

- Mỗi lần chạy tạo một file mới trong `d:\drovev3\drone_alt_hold_1m\logs\`, ví dụ `20261129_153012_sender.txt`. Tên gồm ngày giờ lúc chạy và giá trị `--name`.
- Script không xóa hay ghi đè file cũ. Bạn tự xóa những file không cần nữa.
- Mỗi dòng có giờ của laptop ở đầu. Lệnh bạn gõ được ghi với tiền tố `>>`.
- Script ghi xuống đĩa sau từng dòng. Nếu cáp USB bị rút, script tự mở lại cổng và ghi tiếp vào cùng file.
- Sender in một cặp dòng telemetry mỗi 500 ms, tức 2 Hz. Mức này đủ để xem trình tự pha và failsafe, nhưng thưa để phân tích dao động nhanh.

Khi cần phân tích lỗi, gửi tên file `.txt` của chuyến đó. Dòng `cfg=` trong file
cho biết đúng cấu hình đang chạy.

## 6. Xử lý sự cố

| Hiện tượng | Kiểm tra |
|---|---|
| `[TX] OTA bi chan` trên sender | Drone phải DISARMED và có telemetry mới. Nếu drone đang ARMED_IDLE, gõ `4` trước |
| `[CMD] OTA bi tu choi` trên Serial drone | Drone đang ARM, đang chờ pre-arm hoặc không ở DISARMED |
| Không thấy WiFi `DroneOTA` | Xem OLED có `OTA READY` không. Nếu đã quá `OTA_WINDOW_MS`, drone đã khởi động lại, gõ lại `8 OTA YES` |
| IDE không có cổng `drone-1m` | Laptop phải đang nối `DroneOTA`. Chờ 20 giây. Nếu vẫn không thấy, dùng cách ở mục 3.4 |
| IDE dừng ở "Uploading" rồi báo lỗi | Tường lửa chặn `espota`, xem mục 3.3 |
| Báo sai mật khẩu | Mật khẩu là `OTA_PASSWORD` của firmware đang chạy trên drone, không phải bản bạn sắp nạp |
| Nạp lỗi giữa chừng | Firmware cũ vẫn chạy. Serial drone in `[OTA] LOI`, drone vẫn ở chế độ OTA nên có thể bấm Upload lại |
| Sau OTA, sender không nhận telemetry | Drone và sender khác version gói. Nạp USB cho sender bản cùng đợt |
| `Khong mo duoc COMx` trong script | Serial Monitor của IDE hoặc một script khác đang mở cổng đó |
