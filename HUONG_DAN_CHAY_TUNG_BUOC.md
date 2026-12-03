# Hướng dẫn chạy Plan A từng bước

Tài liệu này dùng cho repo `Google_AI_Ultra`. Quy trình gồm ba giai đoạn.

```text
30GB + Gmail Add On
        ↓
30GB + Google AI Ultra
        ↓
Chỉ Google AI Ultra
```

Script chỉ mở màn hình thanh toán Google Play. Bạn tự kiểm tra giá, ngày hiệu lực và nhấn `Subscribe`. Sau khi giao dịch hoàn tất, quay lại cửa sổ Terminal và nhập `y` để script đọc lại đơn hàng.

## 1. Chuẩn bị

Mở MuMu, đăng nhập đúng tài khoản Google và bật ROOT cùng ADB debugging. Từ PowerShell, chuyển tới thư mục repo.

```powershell
# Thay <repo-folder> bằng thư mục đã giải nén repo trên máy khách.
Set-Location -LiteralPath 'C:\path\to\Google_AI_Ultra'
```

Kiểm tra Python và thiết bị.

```powershell
python --version
adb devices
```

Danh sách thiết bị phải có trạng thái `device`. Nếu không có, mở lại MuMu, bật ADB và chạy:

```bat
01_环境自检与修复.bat
```

Cài thư viện Python nếu đây là lần đầu chạy.

```powershell
python -m pip install -r requirements.txt
```

Chạy tự kiểm tra ngoại tuyến.

```powershell
python plan_a_launcher.py --stage selftest
```

Kết quả cần có kiểm thử đơn vị đạt, năm tệp Python biên dịch thành công và APK Billing nguyên vẹn.

## 2. Kiểm tra ở chế độ chỉ đọc

Lệnh này không mở thanh toán và không thay đổi gói.

```powershell
python multiline_ultra.py --stage inspect --state multiline-ultra-report\plan-a-state.json
```

Kiểm tra phần `Offers` và `Purchases`. Các mã sản phẩm chính là:

| Mã | Ý nghĩa |
| --- | --- |
| `g1.30gb` | Gói dung lượng 30 GB |
| `g1.workspace_addon` | Gmail Professional Add On |
| `g1.ai.pro` | Google AI Ultra |

## 3. Bước 1 — Đăng ký 30GB + Gmail

Chỉ dùng bước này cho tài khoản chưa có gói Google One.

```powershell
python multiline_ultra.py --stage initial --state multiline-ultra-report\plan-a-state.json
```

Màn hình thanh toán phải có `30 GB` và `Gmail Professional Add On`. Kiểm tra số tiền hôm nay, ưu đãi, giá gia hạn và phương thức thanh toán.

Sau khi tự nhấn `Subscribe` và Google Play báo thành công, quay lại Terminal nhập:

```text
y
```

Chờ thông báo script đã xác minh và lưu giai đoạn. Nếu giao dịch đã mua nhưng cửa sổ bị đóng trước khi nhập `y`, dùng bước phục hồi ở mục 6.

## 4. Bước 2 — Thay Gmail bằng Ultra

```powershell
python multiline_ultra.py --stage add-ultra --state multiline-ultra-report\plan-a-state.json
```

Màn hình thanh toán phải thể hiện việc giữ 30 GB và thay Gmail Add On bằng Google AI Ultra. Kiểm tra giá hôm nay, ngày Ultra có hiệu lực và giá gia hạn.

Hoàn tất giao dịch thủ công, nhập `y`, rồi chờ script xác minh đơn hàng mới có:

```text
g1.30gb + g1.ai.pro
```

Sau bước này, Google Play có thể hiển thị gói kết hợp nhưng Google One chưa chắc đã hiển thị quyền Ultra. Quy trình còn bước 3.

## 5. Bước 3 — Giữ Ultra, bỏ 30GB

Repo hiện dùng cấu trúc `keep-ultra` bên trong lệnh `strip-base`. Ultra được giữ lại trong gói hiện tại, còn 30 GB được loại bỏ.

```powershell
python multiline_ultra.py --stage strip-base --state multiline-ultra-report\plan-a-state.json
```

Trước khi nhấn `Subscribe`, màn hình thanh toán phải có các dấu hiệu sau.

- Chỉ còn Google AI Ultra trong gói mới.
- Có nội dung nói rõ 30 GB sẽ được bỏ khỏi gói đăng ký.
- Giá và ngày thanh toán tiếp theo đúng với tài khoản.
- Phương thức thanh toán đúng.

Nếu màn hình không nói rõ đang bỏ 30 GB hoặc hiển thị khoản thu bất thường, quay lại và dừng quy trình.

Sau khi mua xong, nhập `y` và chờ trạng thái được lưu.

## 6. Khôi phục sau khi đã mua nhưng chưa nhập `y`

Stage `recover` chỉ đọc đơn hàng `30GB + Gmail` hiện có rồi ghi lại trạng thái bước 1. Stage này không mở màn hình thanh toán.

```powershell
python multiline_ultra.py --stage recover --state multiline-ultra-report\plan-a-state.json
```

Sau khi phục hồi thành công, tiếp tục bằng `add-ultra`.

Nếu tệp trạng thái đã có `last_stage`, stage `recover` sẽ không ghi đè lên tệp đó.

## 7. Kiểm tra hoàn tất

Kiểm tra Google Play bằng đúng tài khoản đã mua.

- Gói đăng ký đang hoạt động.
- Lần thanh toán tiếp theo chỉ còn Ultra.
- 30 GB không còn được gia hạn.

Kiểm tra Google One hoặc `one.google.com`.

- Gói hiện tại hiển thị Google AI Ultra.
- Dung lượng hiển thị theo gói Ultra, thường là 30 TB trong offer này.

Nếu Play hiển thị `30 GB + Ultra` nhưng Google One vẫn hiện Lite, xem lại bước 3. Repo đã dùng cấu trúc `keep-ultra` cho bước này. Xóa bộ nhớ đệm Google One và kiểm tra cùng tài khoản trên web trước khi thử lại.

## 8. Dùng menu thay cho dòng lệnh

Bạn có thể nhấp đúp:

```text
00_主菜单_多账号.bat
```

Bạn có thể nhấp đúp `08_RECOVER.bat` để khôi phục trạng thái. File chỉ hỏi bí danh và không mở thanh toán.

Nhập cùng một bí danh cho mọi bước, ví dụ `acc1`.

| Lựa chọn | Chức năng |
| --- | --- |
| `1` | Xem Offer và gói hiện tại |
| `2` | Chạy cả ba bước |
| `3` | Chạy bước 1 |
| `4` | Chạy bước 2 |
| `5` | Chạy bước 3 |
| `6` | Khôi phục bước 1 |
| `0` | Thoát |

Menu lưu trạng thái theo dạng `multiline-ultra-report\<bí-danh>.json`. Dòng lệnh trong các mục trên dùng `plan-a-state.json`, vì vậy hãy tiếp tục bằng cùng một cách chạy để tránh đọc nhầm tệp trạng thái.

## 9. Lỗi thường gặp

### `Trạng thái không khớp với add-ultra`

Bạn đang chạy bước 2 nhưng tệp trạng thái chưa có `last_stage: initial`, hoặc đã ở sau bước 2. Kiểm tra nhanh:

```powershell
python -c "import json; s=json.load(open('multiline-ultra-report/plan-a-state.json', encoding='utf-8')); print(s.get('last_stage')); print(s.get('products'))"
```

Nếu kết quả là `add-ultra` cùng `g1.30gb, g1.ai.pro`, chạy bước 3.

### Script chờ lâu sau khi nhập `y`

Script sẽ in các dòng `[verify]` trong lúc đọc `library.db` của Play và thử lại đơn hàng. Nếu quá lâu không có dòng mới, nhấn `Ctrl+C`, kiểm tra giao dịch trong Play rồi chạy `inspect`. Không mua lại giao dịch chỉ vì Terminal chưa xác minh xong.

### `adb devices` hiển thị `offline`

Khởi động lại MuMu, kiểm tra ADB debugging và chạy lại `01_环境自检与修复.bat`.

### Google One vẫn hiển thị Lite

Kiểm tra tài khoản, mạng của giả lập và trang Google One trên web. Sau khi bước 2 tạo gói kết hợp, bước 3 cần hoàn tất việc giữ Ultra và bỏ 30 GB.

## 10. Checklist

- [ ] MuMu đã bật ROOT và ADB.
- [ ] Đã kiểm tra thiết bị ở trạng thái `device`.
- [ ] `selftest` đạt.
- [ ] `inspect` đọc được Offer và gói hiện tại.
- [ ] Bước 1 đã được mua và xác minh bằng `y`.
- [ ] Bước 2 đã được mua và xác minh bằng `y`.
- [ ] Bước 3 hiển thị rõ việc bỏ 30 GB.
- [ ] Google Play chỉ còn Ultra ở lần thanh toán tiếp theo.
- [ ] Google One hiển thị quyền Ultra và dung lượng tương ứng.
