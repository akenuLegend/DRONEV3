# Mạch in drone

Bản dùng để làm mạch là [v4](v4/README.md): một lớp, 80 x 80 mm, làm bằng ủi mực.
Firmware đi kèm là `drone_alt_hold_1m` cấu hình `0xA41F1208` trở đi.

| Thư mục | Nội dung |
|---|---|
| `v4/print/` | File PDF in ủi mực, trang A4 có hai bản mạch, cắt đôi theo đường nét đứt |
| `v4/preview/` | Hình xem trước, khung đỏ đánh dấu linh kiện dán ở mặt đồng |
| `v4/gerber/`, `v4/eagle/`, `v4/bom/` | File gia công, file EAGLE, danh sách linh kiện và netlist |
| `v4/tools/` | Script Python sinh lại toàn bộ file của v4 |
| `old/v2/` | Mạch một lớp v2, chân cũ, firmware `0xA41F1207` |
| `old/v3/` | Mạch hai lớp v3, chân cũ, firmware `0xA41F1207` |
| `old/altium/` | Hai project Altium: `PCB_Drone` và bản nhập từ file EAGLE của v2 |

Các thư mục trong `old/` chỉ để tham khảo. Mạch v2 và v3 không chạy với firmware
`0xA41F1208`.
