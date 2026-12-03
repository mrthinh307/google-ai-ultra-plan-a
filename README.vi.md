# Plan A — 30GB + Gmail Add On → AI Ultra

Công cụ chuyên dụng gồm ba giai đoạn dùng Google Play Billing 9.1.0.

1. `initial` — `g1.30gb + g1.workspace_addon`
2. `add-ultra` — Giữ lại 30GB, thay Gmail Add On bằng `g1.ai.pro` (dùng `WITHOUT_PRORATION` ở cấp mục hàng).
3. `strip-base` — Bỏ 30GB, chỉ giữ lại `g1.ai.pro`.

Script mở màn hình thanh toán Play, **bạn tự nhấn đăng ký**. Sau khi kiểm tra và hoàn tất từng giao dịch, nhập `y`. Script chỉ tiếp tục khi xác minh được đơn hàng mới có danh sách sản phẩm khớp hoàn toàn.

## Môi trường

- Python 3.9 trở lên.
- Điện thoại Android đã root hoặc giả lập MuMu đã root, bật gỡ lỗi ADB.
- Thiết bị đã đăng nhập tài khoản Google cần dùng và mở được Cửa hàng Play, Google One.
- Tài khoản đã liên kết phương thức thanh toán. Trước khi bắt đầu `initial`, tài khoản nên chưa có gói Google One.
- Máy tính đã cài adb. Có thể dùng `ADB_PATH` để chỉ định `adb.exe`.

Cài các thư viện Python cần thiết bằng lệnh sau.

```bash
python -m pip install -r requirements.txt
```

Script tự kết nối thiết bị, kiểm tra root, khởi động lại Google One, chạy frida-server cùng phiên bản với máy tính và đẩy `modules/module_910.apk` lên thiết bị. Khi thoát, script dọn các tiến trình Frida. Chỉ chạy một phiên script và tránh mở phiên Frida khác cùng lúc.

Việc xác minh đơn hàng đọc trực tiếp `library.db` của Play, tránh phụ thuộc callback Frida Purchase dễ hết thời gian chờ hoặc xung đột nạp lớp.

## Cách sử dụng

Trên Windows, nhấp đúp vào tệp sau.

```text
PlanA_30GB_Gmail_to_Ultra.bat
```

Bạn cũng có thể chạy trực tiếp từ dòng lệnh.

Tra cứu ưu đãi và gói đăng ký hiện tại ở chế độ chỉ đọc.

```bash
python multiline_ultra.py --stage inspect
```

Chạy đầy đủ ba bước.

```bash
python multiline_ultra.py --stage auto
```

Tiếp tục từ một bước cụ thể.

```bash
python multiline_ultra.py --stage initial
python multiline_ultra.py --stage add-ultra
python multiline_ultra.py --stage strip-base
```

Khôi phục trạng thái bước 1 sau khi giao dịch đã mua nhưng cửa sổ script bị đóng trước khi nhập `y`.

```bash
python multiline_ultra.py --stage recover
```

Khi nhấp đúp tệp bat, bạn sẽ được yêu cầu nhập **bí danh tài khoản hiện tại** bằng chữ cái, chữ số, dấu gạch dưới hoặc gạch ngang, ví dụ `account-1`, `account-2`. Mỗi bí danh tương ứng một tệp trạng thái riêng. Khi đổi tài khoản Google, dùng bí danh khác. Khi chạy tiếp cùng tài khoản, dùng lại bí danh ban đầu.

Dòng lệnh dùng tệp trạng thái mặc định `multiline-ultra-report/plan-a-state.json`. Có thể chỉ định tệp khác bằng lệnh sau.

```bash
python multiline_ultra.py --stage auto --state multiline-ultra-report/account-a.json
```

Nếu trạng thái chưa phù hợp với giai đoạn đích, script dừng trước khi mở màn hình thanh toán. Tránh ghép thủ công token từ tài khoản khác hoặc quy trình khác.

## Kiểm tra từng bước

- Bước 1. Kiểm tra 30GB, Gmail Add On, số tiền thực trả hôm nay, từng ưu đãi và tổng giá các kỳ sau.
- Bước 2. Kiểm tra 30GB được giữ, Gmail được thay thế, thời điểm Ultra có hiệu lực, tổng tiền hôm nay, ngày thu phí gộp lần đầu và tổng giá các kỳ sau.
- Bước 3. Kiểm tra Ultra đang có được giữ lại, 30GB được bỏ, tổng tiền hôm nay, giá các kỳ sau và ngày hiệu lực. Màn hình thanh toán phải nói rõ đang bỏ 30GB.

Sau bước 3, trang đăng ký Play có thể vẫn hiển thị gói kết hợp của chu kỳ hiện tại. Hãy xác nhận **lần thanh toán tiếp theo chỉ bao gồm Ultra**, tức 30GB hết hạn và ngừng gia hạn.

Giá và ngày thanh toán căn cứ vào màn hình thanh toán Play của tài khoản hiện tại. Script không ấn định sẵn số tiền.

## Kiểm tra ngoại tuyến

```bash
python -m unittest discover -s tests -v
python -m py_compile multiline_ultra.py plan_a_device.py
python -m zipfile -t modules/module_910.apk
```
