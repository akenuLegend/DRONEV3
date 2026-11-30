# TASK — Thiết kế lại drone và viết sách hướng dẫn học/build

## 1. Mục tiêu và phạm vi

Khảo sát project drone trong workspace, thiết kế lại hệ thống giữ độ cao 80–100 cm và giữ vị trí ngang, sau đó viết **một quyển manual tiếng Việt đầy đủ để chủ project học, hiểu và tự xây dựng hệ thống**.

Bối cảnh: code `main` được mô tả là chỉ giúp cất cánh; các phiên bản `hold` chưa hoạt động như mong muốn. Repo chứa code, sơ đồ, tài liệu và có thể có log. Phải tìm đúng file và đối chiếu, không coi mô tả này là kết quả đã kiểm chứng.

**Đầu ra chính là thiết kế đủ để triển khai và quyển sách hoàn chỉnh.** Kèm mã tham chiếu, cấu hình mẫu và công cụ nhỏ khi cần để người học thực hiện. Không tự thay thế firmware gốc trong task này. Tuning, đo phần cứng, bay và nghiệm thu do người dùng thực hiện sau; nhiệm vụ của agent là viết hướng dẫn chi tiết cho các phần đó. **Không dừng việc thiết kế/viết sách để chờ người dùng bay hoặc gửi log mới.**

Ưu tiên chiều sâu kỹ thuật và tính nhất quán. Có thể chạy lâu; tránh tạo nhiều báo cáo trùng nhau, khảo sát lặp lại hoặc kéo dài sách bằng nội dung chung chung.

## 2. Phân công model và sub-agent

| Vai trò | Model yêu cầu | Công việc |
|---|---|---|
| Chủ trì kỹ thuật | **GPT-6.1 Sol, Extra High** | Định hướng khảo sát, giải quyết mâu thuẫn, chốt thiết kế, giao việc và kiểm duyệt kỹ thuật cuối |
| Khảo sát A | **GPT-6.1 Sol, Extra High** | Phần cứng, nguồn, pin map, driver, cảm biến, dữ liệu và ước lượng trạng thái |
| Khảo sát B | **GPT-6.1 Sol, Extra High** | Main/hold, điều khiển, timing, mixer, chế độ hoạt động, log và nguyên nhân thất bại |
| Tác giả sách | **GPT-6.1 Sol, High** | Viết chương, ví dụ, mã tham chiếu và minh họa từ thiết kế đã chốt |
| Biên tập | **GPT-6.1 Sol, High** | Ghép sách, thống nhất thuật ngữ, kiểm tra hình, liên kết, công thức và chất lượng trình bày |

Đây là cách phân bổ công việc được yêu cầu, không phải yêu cầu mở tất cả agent cùng lúc:

- Pha khảo sát: chủ trì Sol 6.1 Extra High + tối đa 2 sub-agent Sol 6.1 Extra High làm hai phạm vi độc lập.
- Pha viết: tối đa 3 sub-agent Sol 6.1 High, mỗi agent phụ trách một nhóm chương không trùng file; một agent High làm biên tập sau khi các chương sẵn sàng. Tái sử dụng agent khi phù hợp.
- Nhóm Extra High xử lý câu hỏi thiết kế và review kỹ thuật; nhóm High phụ trách viết sách và định dạng. Trong các pha bên dưới, “Sol viết sách/biên tập” là nhóm High.
- Giao mỗi agent: mục tiêu, đầu vào cụ thể, file được ghi, tiêu chí hoàn thành. Nhận về kết luận ngắn kèm đường dẫn đầu ra; không đổ toàn bộ log vào hội thoại chính.
- Dùng model `gpt-6.1-sol`; chọn reasoning effort `xhigh` cho khảo sát/thiết kế/review và `high` cho viết/biên tập. Ghi model và effort thực tế vào `PROGRESS.md`; tên vai trò trong prompt không thay thế cấu hình thật.
- Nếu công cụ không đặt được effort riêng cho sub-agent, cho phép kế thừa Extra High để tiếp tục công việc và ghi rõ; không cần dừng chỉ để hạ effort. Nếu model/effort yêu cầu không khả dụng, lưu bàn giao và báo đúng giới hạn. Nếu không có sub-agent, làm tuần tự theo các vai trò, không giả vờ đã chạy song song.

## 3. Luồng thực hiện

### Pha A — Sol 6.1 Extra High khảo sát và chẩn đoán

Đọc quy tắc workspace, lập bản đồ repo và khảo sát toàn bộ nội dung liên quan: source, cấu hình build, sơ đồ/ảnh, tài liệu, log và các phiên bản thử. Bỏ qua dependency/cache/file sinh tự động nếu không liên quan; ghi ngắn phần chưa đọc được.

Hai sub-agent khảo sát độc lập, sau đó chủ trì đối chiếu các kết luận với code/tài liệu gốc. Tạo `AUDIT.md` gồm:

- Phần cứng và firmware hiện tại; phần nào có bằng chứng, phần nào chưa xác nhận.
- Luồng dữ liệu từ cảm biến tới motor; khác biệt main/hold và các bản thử quan trọng.
- Vấn đề được chứng minh từ code/log, giả thuyết chưa xác nhận và vì sao chúng ảnh hưởng khả năng hold.
- Bảng giữ lại / sửa / thay thế, kèm lý do. Không mặc định viết lại mọi thứ hoặc quy mọi lỗi về PID.

Mỗi kết luận quan trọng cần đường dẫn file/vị trí code hoặc nguồn log. Thông số thiết bị tra đúng datasheet/tài liệu chính thức và lưu nguồn; thiếu truy cập thì đánh dấu cần xác minh.

### Pha B — Sol 6.1 Extra High chốt thiết kế và bàn giao

Tạo `DESIGN.md` làm **nguồn kỹ thuật thống nhất để viết sách**, đủ cụ thể cho người khác triển khai:

1. Mục tiêu đo được, môi trường dự kiến, mốc độ cao và vị trí. Phân biệt giữ tư thế, giữ độ cao và giữ vị trí ngang; 80–100 cm là vùng độ cao mong muốn, không tự coi là dung sai.
2. BOM, cơ khí, nguồn, sơ đồ đấu nối và pin map theo phần cứng thật; chỉ ra phần cần đổi/bổ sung nếu cấu hình hiện tại chưa đáp ứng.
3. Quy ước trục, dấu, đơn vị; trạng thái cần đo/ước lượng; driver, calibration, timestamp, chất lượng dữ liệu, lọc/fusion và xử lý mất dữ liệu.
4. Cấu trúc điều khiển, phương trình rời rạc, setpoint, mixer, giới hạn, tích phân, chuyển chế độ và failsafe. Giải thích tại sao chọn phương án này, điều kiện áp dụng và giới hạn.
5. Kiến trúc firmware: module, giao diện dữ liệu, lịch chạy/timing, luồng xử lý, cấu hình và logging. Ánh xạ thiết kế mới tới file cũ: tái sử dụng gì, viết mới gì.
6. Trình tự build từng phần; cách kiểm tra ở mỗi bước; quy trình tuning và đánh giá do người dùng thực hiện. Các tham số cần đo phải có phương pháp xác định, không điền bộ giá trị “bay được” giả định.

Chủ trì cho một sub-agent Sol 6.1 Extra High review chéo thiết kế: tính nhất quán nguồn/chân, trục/dấu/đơn vị, khả năng quan sát x/y/z, thời gian xử lý và sự tương thích giữa estimator–controller–mixer. Giải quyết các lỗi ảnh hưởng kiến trúc trước khi giao Sol viết các chương liên quan.

Cuối `DESIGN.md`, thêm **bàn giao cho tác giả**: phiên bản thiết kế, thuật ngữ/ký hiệu, các quyết định đã chốt, câu hỏi còn mở, mục lục sách, hình cần làm và nguồn cho từng nhóm chương. Không ép Sol khảo sát lại toàn repo.

Thiếu số đo thực tế: ghi giả định, giới hạn áp dụng và cách người dùng xác minh sau, rồi tiếp tục. Nếu thiếu thông tin làm thay đổi căn bản thiết kế, ghi rõ các phương án có điều kiện và câu hỏi cần trả lời; hoàn thành phần còn lại. Không biến điều chưa biết thành một sơ đồ đấu nối chắc chắn.

### Pha C — Sol viết sách và tạo minh họa

Các tác giả đọc task, `DESIGN.md` và phần `AUDIT.md` liên quan; chỉ mở source gốc khi cần diễn giải chi tiết. Chia nhóm chương theo nội dung, giữ cùng ký hiệu và phiên bản thiết kế.

Sol được mở rộng phần giảng giải, ví dụ, bài tập và hình ảnh; mọi thay đổi kiến trúc phải trả về Sol 6.1 Extra High quyết định. Nếu thiết kế thay đổi, cập nhật các chương và hình bị ảnh hưởng trước khi ghép sách.

Viết đủ các chương ở mục 4, tạo hình thật và mã ví dụ cần thiết. Biên tập thành sách đọc liền mạch. **Không giao một dàn ý, tập hợp báo cáo agent hay bản nháp thiếu chương rồi gọi là manual hoàn chỉnh.**

### Pha D — Review và xuất sách

Sol kiểm tra văn phong, liên kết, hình và bản xuất. Sol 6.1 Extra High review các chương kỹ thuật cùng ví dụ/phương trình quan trọng, đặc biệt phần giữ độ cao, giữ vị trí và chuyển chế độ. Sol sửa lỗi; Sol 6.1 Extra High xác nhận những sửa đổi kỹ thuật ảnh hưởng thiết kế.

Hoàn thành khi nội dung đã đủ, nhất quán với thiết kế và hình hiển thị đúng. Việc chưa tuning/bay không ngăn hoàn thành sách; phải phân biệt rõ thiết kế được phân tích với hệ thống đã kiểm chứng trên phần cứng.

## 4. Yêu cầu quyển manual

**Người đọc:** có nền tảng lập trình nhưng cần học cách một drone được xây dựng và điều khiển từ đầu. Viết giải thích cặn kẽ bằng tiếng Việt, thuật ngữ tiếng Anh trong ngoặc ở lần đầu; không giả định người đọc đã biết điều khiển tự động.

| Phần | Nội dung phải học và làm được |
|---|---|
| 1. Hiểu bài toán | Drone cần làm gì; giữ tư thế/độ cao/vị trí khác nhau thế nào; hệ thống cũ gặp vấn đề gì |
| 2. Cơ sở vật lý và toán | Lực, moment, trọng tâm, trục tọa độ, roll/pitch/yaw, chuyển hệ trục, góc/vận tốc/gia tốc, tích phân và sai số tích lũy |
| 3. Điều khiển cơ bản | Vòng kín, PID qua trực giác và công thức, lấy mẫu/dt, lọc và độ trễ, cascade, saturation và anti-windup; gắn với thiết kế được chọn |
| 4. Phần cứng | Vai trò và cách chọn linh kiện thật, cơ khí, motor/ESC/cánh, nguồn, giao tiếp, cách lắp và ảnh hưởng rung/nhiễu |
| 5. Lắp ráp và đấu nối | BOM, sơ đồ nguồn/tín hiệu, bảng chân, hướng lắp cảm biến/motor, kiểm tra từng bước |
| 6. Công cụ và firmware | Toolchain, build/nạp, cấu trúc module, luồng chạy, timing, giao diện dữ liệu và cấu hình |
| 7. Cảm biến | Nguyên lý của từng cảm biến đang dùng, đọc dữ liệu, đơn vị, calibration, chất lượng mẫu, giới hạn và bài thực hành |
| 8. Ước lượng trạng thái | Từ dữ liệu raw tới tư thế/độ cao/chuyển động ngang; thuật toán đã chọn, diễn giải từng bước, ví dụ số và mã tham chiếu |
| 9. Điều khiển tư thế và motor | Các vòng liên quan, mixer, dấu, giới hạn, chuyển mode, failsafe; theo dõi một chu kỳ tính toán hoàn chỉnh |
| 10. Giữ độ cao 80–100 cm | Mốc đo, setpoint, cấu trúc điều khiển, tích hợp vào hệ thống và cách kiểm tra từng thành phần |
| 11. Giữ vị trí ngang | Nguồn thông tin x/y, hệ tọa độ, giới hạn quan sát/độ trôi, các vòng điều khiển và phối hợp với giữ độ cao |
| 12. Thực hành hoàn thiện | Trình tự từ lắp ráp tới full hold; cách người dùng lấy log, tuning từng nhóm tham số, đánh giá và nghiệm thu |
| 13. Tra lỗi và tự học | Triệu chứng → dữ liệu cần xem → nguyên nhân khả dĩ → cách phân biệt → hướng sửa; bài tập, lời giải và tài liệu đọc tiếp |

Với mỗi chủ đề kỹ thuật quan trọng, đi theo mạch: **trực giác → cơ chế/công thức → ví dụ số → áp dụng vào drone này → code/sơ đồ → bài thực hành → cách kiểm tra**. Công thức phải định nghĩa biến, đơn vị, dấu và giả định. Ví dụ số không phải thông số tuning đã xác nhận.

Mỗi bài thực hành phải nêu đồ dùng/đầu vào, thao tác đánh số, kết quả cần quan sát và cách nhận biết sai. Phần tuning cần dạy cách ra quyết định từ log/đồ thị, thứ tự chỉnh, điều kiện quay lại bước trước và bảng ghi kết quả; không chỉ ghi “tune PID cho ổn định”. Phần nghiệm thu hướng dẫn phép đo tham chiếu độc lập khi phù hợp, tiêu chí đề xuất và biểu mẫu trống để người dùng điền.

Mã tham chiếu phải thống nhất với thiết kế; ghi rõ mã chạy được hay pseudocode. Kiểm tra build/chạy các ví dụ độc lập khi môi trường cho phép, báo chính xác phần chưa kiểm tra. Không biến sách thành đống code thiếu diễn giải.

### Hình ảnh bắt buộc

Tạo và chèn hình vào đúng đoạn giảng giải: toàn hệ thống; lắp ráp/vị trí linh kiện; nguồn và dây tín hiệu; trục và hướng quay; luồng dữ liệu cảm biến; cấu trúc vòng điều khiển; mixer; timeline xử lý; trạng thái vận hành; đồ thị đáp ứng/tra lỗi.

Dùng SVG/PNG hoặc sơ đồ kỹ thuật được render để người đọc nhìn thấy ngay. Lưu cả nguồn có thể chỉnh sửa. Ưu tiên ảnh thật có chú thích từ repo cho phần cứng; thiếu ảnh thì vẽ minh họa có nhãn, không giả là ảnh lắp thật. Không để toàn bộ hình dưới dạng mã Mermaid chưa render hoặc câu “chèn hình tại đây”.

Hình phải rõ chữ khi đọc trên trang, nhất quán màu/trục/đơn vị với sách và đúng chân theo nguồn. Đồ thị giả lập ghi rõ “minh họa”, dữ liệu đo thật ghi nguồn. Đánh số hình, có chú thích và giải thích người học cần rút ra điều gì.

**Độ dài theo độ đầy đủ, không theo số trang ép buộc.** Kiến thức nền phải đủ để hiểu lựa chọn thiết kế; nội dung nào không phục vụ hệ thống này thì lược bỏ. Cuối chương có vài câu tự kiểm tra/bài tập cùng đáp án hoặc gợi ý giải.

## 5. Đầu ra và cách làm hiệu quả

Lưu trong `docs/drone_manual/`:

- `AUDIT.md`: khảo sát, chứng cứ và chẩn đoán.
- `DESIGN.md`: thiết kế thống nhất và bàn giao nhóm thiết kế Extra High → nhóm tác giả High.
- `PROGRESS.md`: pha hiện tại, model/agent thực tế, chương xong/chưa xong, vấn đề mở và bước tiếp theo.
- `chapters/`, `figures/`, `examples/`: nguồn sách, hình và ví dụ; mỗi file có một agent phụ trách.
- `DRONE_BUILD_MANUAL.md` và **`DRONE_BUILD_MANUAL.pdf`**: sách hoàn chỉnh, mục lục, hình, chú thích, nguồn tham khảo và phụ lục. Giữ quy trình ghép/xuất để sửa chương rồi tái tạo sách được.

PDF phải render kiểm tra bố cục, công thức và hình. Nếu môi trường thực sự không xuất được PDF, hoàn thành Markdown + bản HTML đọc/in được và ghi đúng giới hạn; không tuyên bố có PDF khi chưa tạo.

Bảo toàn code và thay đổi của người dùng. Không bịa linh kiện/chân/thông số/kết quả. Đánh dấu gọn thông tin **đã xác minh / đề xuất / cần đo**, không rải biểu mẫu quản lý khắp sách. Với thao tác phần cứng, hướng dẫn điều kiện thao tác phù hợp, thử không cánh khi không cần lực đẩy, và cách dừng thử; người dùng trực tiếp thực hiện.

Làm liên tục qua các pha mà công cụ/model cho phép. Checkpoint sau mỗi pha/nhóm chương để tiếp tục khi gián đoạn; không yêu cầu người dùng nhắc “tiếp tục” cho từng chương. Khi quay lại, đọc `PROGRESS.md` và tiếp tục phần chưa xong, không khảo sát lại từ đầu. Chỉ kết thúc khi đã kiểm tra đủ đầu ra hoặc gặp giới hạn môi trường thực sự và lưu được bàn giao cụ thể.

## 6. Prompt khởi động — chọn Sol 6.1 Extra High ở cửa sổ agent

```text
Đọc DRONE_REBUILD_MULTI_AGENT_TASK.md và thực hiện toàn bộ nhiệm vụ.
Dùng Sol 6.1 Extra High cho khảo sát, chẩn đoán, thiết kế và review kỹ thuật; dùng các
sub-agent Sol 6.1 High để viết sách, tạo minh họa và biên tập theo thiết kế đã chốt.
Chọn model gpt-6.1-sol và effort xhigh/high đúng vai trò khi tạo agent;
quản lý phạm vi và bàn giao theo file task.

Mục tiêu là thiết kế lại hệ thống drone của repo và hoàn thành manual tiếng Việt
đầy đủ để tôi học và tự build: kiến thức nền, giải thích thuật toán, hướng dẫn
thực hành, code tham chiếu và hình minh họa chi tiết. Tuning và nghiệm thu thực tế
là việc của tôi; hãy viết hướng dẫn cho tôi, không dừng chờ tôi thử phần cứng.

Làm đến khi hoàn thành sách và review, không chỉ trả dàn ý. Lưu vào
docs/drone_manual/, cập nhật checkpoint để tiếp tục nếu bị gián đoạn.
Nếu không đặt được effort riêng cho sub-agent, cho phép kế thừa Extra High
để tiếp tục; ghi cấu hình thực tế, không giả vờ đã đổi effort.
```

## 7. Prompt tiếp tục khi cần

```text
Tiếp tục theo DRONE_REBUILD_MULTI_AGENT_TASK.md và docs/drone_manual/PROGRESS.md.
Đọc AUDIT.md, DESIGN.md cùng phần bàn giao; làm phần chưa xong theo checkpoint.
Dùng Sol 6.1 Extra High cho khảo sát/thiết kế/review, Sol 6.1 High cho viết sách
và biên tập. Nhóm viết tuân thủ thiết kế đã chốt, chuyển câu hỏi kiến trúc cho
chủ trì kỹ thuật; không khảo sát lại từ đầu. Nếu công cụ không đặt được effort
riêng, cho phép kế thừa Extra High và ghi rõ. Tuning/bay do tôi làm, không phải
điểm chờ. Tiếp tục đến khi hoàn thành đầu ra và kiểm tra theo file task.
```

Tham khảo cơ chế phân công model/sub-agent: [OpenAI — Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents). Khả năng thực thi phụ thuộc công cụ và model có trong phiên; file này không tự thay cấu hình VS Code.
