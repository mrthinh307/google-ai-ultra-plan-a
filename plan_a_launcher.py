#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Giao diện tiếng Việt cho Plan A.

Các lời nhắc, câu hỏi bí danh và kết quả được xuất tại đây. Tệp .bat thực hiện ba việc
yêu cầu quyền quản trị, gọi tệp này và chờ phím. Tệp .bat dùng ASCII để tránh
lỗi cmd giải mã từng khối UTF-8 rồi hiểu nhầm một phần văn bản thành lệnh.

Cách dùng
  python plan_a_launcher.py --stage menu
  python plan_a_launcher.py --stage envcheck
  python plan_a_launcher.py --stage inspect | auto | initial | add-ultra | strip-base
  python plan_a_launcher.py --stage selftest
  python plan_a_launcher.py --stage cleanup
  python plan_a_launcher.py --stage docs
"""

import argparse
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
REPORT = BASE / "multiline-ultra-report"
MAIN = BASE / "multiline_ultra.py"
MENU = BASE / "plan_a_menu.py"
ENVCHECK = BASE / "plan_a_envcheck.py"
MODULE_APK = BASE / "modules" / "module_910.apk"
if not MODULE_APK.is_file():
    MODULE_APK = BASE / "modules" / "mo_dun_billing_910.apk"
GUIDE = BASE / "使用说明.md"

ALIAS_RULE = r"[A-Za-z0-9_-]+"
DEFAULT_ALIAS = "acc1"


def console():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def rule(char="=", width=64):
    print(char * width)


def banner(title, lines=()):
    rule()
    print("  " + title)
    if lines:
        rule("-", 64)
        for line in lines:
            print("  " + line)
    rule()


def existing_states():
    if not REPORT.is_dir():
        return []
    return sorted(path.name for path in REPORT.glob("*.json"))


def run_py(args):
    # Tiến trình con ghi trực tiếp stdout, xả bộ đệm trước để giữ đúng thứ tự hiển thị
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    except (AttributeError, ValueError):
        pass
    rc = subprocess.call([sys.executable] + [str(item) for item in args], cwd=str(BASE))
    try:
        sys.stdout.flush()
    except (AttributeError, ValueError):
        pass
    return rc


def ask_alias(require_existing=False):
    """Bí danh là tên ngắn cho tài khoản, dùng để phân biệt tệp trạng thái."""
    print("  Bí danh là tên ngắn bạn đặt cho tài khoản Google để phân biệt tệp trạng thái.")
    print("    Ví dụ acc1, acc2, work-01. Dùng chữ cái, số, dấu gạch dưới hoặc gạch ngang.")
    print("    Dùng lại cùng bí danh khi tiếp tục tài khoản đó. Đổi bí danh khi đổi tài khoản.")
    print("    Nhấn Enter để dùng bí danh mặc định %s." % DEFAULT_ALIAS)
    names = existing_states()
    if names:
        print("  Các tệp trạng thái hiện có %s" % "、".join(names))
    else:
        print("  Chưa có tệp trạng thái trong thư mục này.")
    print()

    for _ in range(3):
        try:
            answer = input("Nhập bí danh > ").strip()
        except EOFError:
            answer = ""
        if not answer:
            answer = DEFAULT_ALIAS
            print("  (Enter -> dùng bí danh mặc định %s)" % answer)
        if re.fullmatch(ALIAS_RULE, answer):
            state = REPORT / (answer + ".json")
            if require_existing and not state.is_file():
                print("  [X] Không tìm thấy %s. Bí danh này chưa hoàn thành bước trước hoặc bị nhập sai." % state.name)
                print("      Hãy hoàn thành bước trước hoặc dùng lại bí danh của bước trước.")
                return ""
            return answer
        print("  [!] Hãy nhập bí danh có chữ cái, số, dấu gạch dưới hoặc gạch ngang và ít nhất một ký tự.")
    print("  [X] Nhập sai nhiều lần, đã thoát.")
    return ""


# --------------------------------------------------------------------------- Các giai đoạn

def stage_envcheck():
    banner("01 Kiểm tra và sửa môi trường", [
        "Kiểm tra Python / frida / adb / thiết bị / ROOT / Cửa hàng Play / Google One / mô-đun Billing",
        "Tự sửa phiên bản frida, ADB_PATH, tải trước frida-server và thư mục trạng thái khi có thể",
    ])
    rc = run_py([ENVCHECK, "--fix", "--prefetch-frida-server"])
    print()
    if rc == 0:
        print("  [OK] Môi trường sẵn sàng. Chạy mục 02 chỉ đọc để xác nhận có thể đọc ưu đãi và gói đăng ký.")
    else:
        print("  [!] Còn mục chưa đạt. Xử lý từng mục [X] ở trên rồi chạy lại tệp này.")
    return rc


def stage_selftest():
    banner("07 Kiểm tra ngoại tuyến (chạy trên máy tính)", [
        "Kiểm thử đơn vị + biên dịch cú pháp + tính toàn vẹn APK mô-đun Billing",
        "Chạy mục này khi đổi máy tính, sửa tệp py hoặc nghi tệp tải xuống bị thiếu",
    ])
    print("[1/3] Kiểm thử đơn vị")
    rc = run_py(["-m", "unittest", "discover", "-s", "tests", "-v"])
    if rc != 0:
        print("\n  [X] Kiểm thử đơn vị thất bại, có thể mã nguồn đã bị sửa hoặc hỏng.")
        return rc

    print("\n[2/3] Biên dịch cú pháp")
    rc = run_py(["-m", "py_compile", "multiline_ultra.py", "plan_a_device.py",
                 "plan_a_menu.py", "plan_a_envcheck.py", "plan_a_launcher.py"])
    if rc != 0:
        print("\n  [X] Biên dịch cú pháp thất bại. Xem tên tệp và số dòng ở trên.")
        return rc
    print("      [OK] Cả năm tệp py đều biên dịch thành công")

    print("\n[3/3] Tính toàn vẹn APK mô-đun Billing")
    if not MODULE_APK.is_file():
        print("  [X] Thiếu %s" % MODULE_APK)
        return 1
    try:
        with zipfile.ZipFile(MODULE_APK) as archive:
            broken = archive.testzip()
    except Exception as exc:  # noqa: BLE001
        print("  [X] Không đọc được APK %s" % exc)
        return 1
    if broken:
        print("  [X] Mục bên trong APK bị hỏng %s" % broken)
        return 1
    print("      [OK] modules/module_910.apk nguyên vẹn (%d byte)" % MODULE_APK.stat().st_size)

    print()
    print("  [OK] Kiểm tra ngoại tuyến đều đạt. Với lỗi thiết bị, chạy 01_环境自检与修复.bat.")
    return 0


def stage_cleanup():
    banner("99 Dọn dẹp và kết thúc", [
        "Dừng frida trên thiết bị, xóa library.db tạm trong /data/local/tmp và dọn bộ đệm máy tính",
        "Giữ lại các tệp trạng thái multiline-ultra-report\\*.json",
        "Dùng khi script bị buộc dừng, frida-server khởi động lỗi hoặc cần chạy lại từ môi trường sạch",
    ])
    import plan_a_envcheck as env

    adb = env.find_adb()
    if adb:
        env.ADB = adb
        env.SERIAL = None
        code, out, _err = env.run([adb, "devices"], timeout=30)
        serials = []
        if code == 0:
            for line in out.splitlines()[1:]:
                parts = line.split()
                if len(parts) >= 2 and parts[1] == "device":
                    serials.append(parts[0])
        if not serials:
            print("  [!] Không tìm thấy thiết bị trực tuyến, bỏ qua dọn dẹp thiết bị.")
        for serial in serials:
            print("  Thiết bị %s" % serial)
            env.run([adb, "-s", serial, "shell",
                     "ps -A | grep frida | awk '{print $2}' | xargs -r kill -9"], timeout=30)
            env.run([adb, "-s", serial, "shell",
                     "rm -f /data/local/tmp/plan_a_library_live.db"], timeout=30)
            print("      [OK] Đã dừng frida và xóa library.db tạm")
    else:
        print("  [!] Không tìm thấy adb, chỉ dọn bộ đệm máy tính.")

    print()
    print("  Dọn bộ đệm máy tính")
    import shutil as _shutil
    for path in (BASE / "__pycache__", BASE / "tests" / "__pycache__"):
        _shutil.rmtree(path, ignore_errors=True)
    for name in ("library-live.db",):
        target = REPORT / name
        if target.exists():
            target.unlink()
    print("      [OK] Đã dọn __pycache__ và library-live.db cục bộ (giữ bộ đệm .runtime)")
    print()
    names = existing_states()
    print("  Các tệp trạng thái được giữ lại %s" % ("、".join(names) if names else "(không có)"))
    print()
    print("  [OK] Đã dọn dẹp xong.")
    return 0


def stage_docs():
    if not GUIDE.is_file():
        print("  [X] Không tìm thấy 使用说明.md. Hãy kiểm tra đã giải nén đầy đủ thư mục.")
        return 1
    try:
        os.startfile(str(GUIDE))  # type: ignore[attr-defined]
    except Exception as exc:  # noqa: BLE001
        print("  [!] Tự mở thất bại (%s). Hãy mở thủ công tệp %s" % (exc, GUIDE))
        return 1
    print("  Đã mở 使用说明.md bằng ứng dụng mặc định")
    return 0


def stage_menu():
    banner("Plan A - Menu chính", [
        "30GB + Gmail → 30GB + AI Ultra → AI Ultra",
        "Script mở màn hình thanh toán Play để bạn tự xác nhận đăng ký",
    ])
    return run_py([MENU])


def stage_inspect():
    banner("02 Tra cứu chỉ đọc - Danh sách ưu đãi và gói đăng ký hiện tại", [
        "Chỉ xem thông tin ưu đãi và gói đăng ký",
        "Liệt kê được ưu đãi nghĩa là thiết bị, ROOT, frida và mô-đun Billing đã kết nối được",
    ])
    rc = run_py([MAIN, "--stage", "inspect", "--state", REPORT / "_inspect.json"])
    print()
    if rc == 0:
        print("  [OK] Tra cứu hoàn tất. Với tài khoản mới, chạy 04 → 05 → 06 hoặc dùng 03 để bắt đầu.")
    else:
        print("  [!] Tra cứu thất bại. Các nguyên nhân thường gặp")
        print("      - Giả lập chưa cài Google One hoặc chưa đăng nhập tài khoản cần dùng")
        print("      - MuMu chưa bật ROOT hoặc phần mềm chống virus chặn frida-server")
        print("      - Cửa hàng Play quá cũ, không lấy được ưu đãi Billing 9.1.0")
        print("      Chạy 01_环境自检与修复.bat để xem mục nào chưa đạt.")
    return rc


STAGE_TEXT = {
    "initial": {
        "title": "04 Bước 1 - Đăng ký 30GB + Gmail Add On",
        "lines": [
            "Màn hình thanh toán gồm g1.30gb + g1.workspace_addon",
            "Kiểm tra số tiền hôm nay, ưu đãi và tổng giá các kỳ sau của từng mục 30GB và Gmail Add On",
            "Sau khi xác nhận mua, quay lại nhập y để script xác minh đơn hàng và lưu trạng thái",
            "Dùng bước này cho tài khoản mới chưa có gói đăng ký Google One",
        ],
        "prompt": "Nhập bí danh cho tài khoản này (lần đầu đặt tên, ví dụ acc1) > ",
    },
    "add-ultra": {
        "title": "05 Bước 2 - Giữ 30GB, thay Gmail bằng AI Ultra",
        "lines": [
            "Màn hình thanh toán giữ g1.30gb và dùng g1.ai.pro thay g1.workspace_addon",
            "Chế độ thay thế WITHOUT_PRORATION (thay từng mục, không tính phí theo tỷ lệ)",
            "Kiểm tra 30GB còn lại, Gmail được thay thế, ngày Ultra có hiệu lực, tổng tiền hôm nay và giá các kỳ sau",
            "Điều kiện là cùng bí danh đã hoàn thành 04, trạng thái có purchaseToken của 30GB+Gmail",
        ],
        "prompt": "Nhập đúng bí danh đã dùng ở 04 > ",
    },
    "strip-base": {
        "title": "06 Bước 3 - Bỏ 30GB, cuối cùng chỉ giữ AI Ultra",
        "lines": [
            "Màn hình thanh toán chỉ có g1.ai.pro (bỏ 30GB theo WITHOUT_PRORATION)",
            "Kiểm tra 30GB được bỏ, tổng tiền hôm nay, giá các kỳ sau và ngày hiệu lực",
            "Sau khi hoàn tất, kiểm tra trang đăng ký Play để xác nhận lần thanh toán tiếp theo chỉ gồm Ultra",
            "Điều kiện là cùng bí danh đã hoàn thành 05, trạng thái có 30GB+Ultra",
        ],
        "prompt": "Nhập đúng bí danh đã dùng ở 05 > ",
    },
    "recover": {
        "title": "Khôi phục trạng thái từ giao dịch hiện có",
        "lines": [
            "Chỉ đọc giao dịch Google One từ Play và tự nhận diện bước cao nhất đã hoàn tất",
            "Không mở màn hình thanh toán và không tạo giao dịch mới",
            "Dùng khi đã mua một bước nhưng cửa sổ script bị đóng trước khi nhập y",
        ],
        "prompt": "Nhập bí danh của tài khoản cần khôi phục > ",
    },
    "auto": {
        "title": "03 Toàn bộ ba giai đoạn - 30GB+Gmail → 30GB+Ultra → chỉ Ultra",
        "lines": [
            "Chạy liên tiếp initial → add-ultra → strip-base",
            "Mỗi bước mở màn hình thanh toán, chờ bạn kiểm tra và mua rồi nhập y để xác minh. Quy trình dừng hai lần giữa ba bước",
            "Bạn tự nhấn đăng ký. Tài khoản phải chưa có gói Google One khi bắt đầu",
        ],
        "prompt": "Nhập bí danh tài khoản khi bắt đầu, ví dụ acc1 > ",
    },
}


def run_stage(stage):
    text = STAGE_TEXT[stage]
    banner(text["title"], text["lines"])
    print()
    print(text["prompt"])

    need_exist = stage in ("add-ultra", "strip-base")
    alias = ask_alias(require_existing=need_exist)
    if not alias:
        return 1
    state = REPORT / (alias + ".json")
    if stage == "initial" and state.is_file():
        print("  [!] Bí danh đã có trạng thái. Chạy lại initial sẽ ghi đè token mới nhất trong %s" % state.name)
    print("  Tệp trạng thái multiline-ultra-report\\%s.json" % alias)
    print()

    rc = run_py([MAIN, "--stage", stage, "--state", state])
    print()
    if rc == 0:
        if stage == "auto":
            print("  [OK] Đã xác minh và lưu cả ba giai đoạn.")
            print("       Cuối cùng kiểm tra trang đăng ký Play để xác nhận lần thanh toán tiếp theo chỉ gồm Ultra.")
        elif stage == "initial":
            print("  [OK] Bước 1 hoàn tất. Chạy 05_第二步_换成Ultra.bat với cùng bí danh %s." % alias)
        elif stage == "add-ultra":
            print("  [OK] Bước 2 hoàn tất. Chạy 06_第三步_去掉30GB只留Ultra.bat với cùng bí danh %s." % alias)
        elif stage == "strip-base":
            print("  [OK] Bước 3 hoàn tất, quy trình Plan A của tài khoản này đã kết thúc.")
        elif stage == "recover":
            print("  [OK] Đã khôi phục trạng thái. Có thể tiếp tục bước kế tiếp với cùng bí danh %s." % alias)
    elif rc == 2:
        print("  [!] Bạn đã dừng trước khi xác nhận kiểm tra giao dịch bằng y.")
        print("      Các bước đã xác minh và lưu có thể tiếp tục qua 05 / 06 với bí danh %s." % alias)
    else:
        print("  [!] Mã thoát %d. Chưa xác minh được đơn hàng mới phù hợp giai đoạn này, quy trình dừng." % rc)
        if stage == "strip-base":
            print("      Việc bỏ 30GB có thể chỉ hiệu lực khi hết hạn. Lưu ảnh trang đăng ký Play, sau khi hiệu lực hãy chạy lại tệp này.")
        else:
            print("      Trạng thái lệch giai đoạn có thể do bước trước chưa hoàn tất hoặc đã đổi bí danh. Dùng cùng bí danh để tiếp tục.")
    return rc


STAGES = {
    "menu": stage_menu,
    "envcheck": stage_envcheck,
    "inspect": stage_inspect,
    "auto": lambda: run_stage("auto"),
    "initial": lambda: run_stage("initial"),
    "add-ultra": lambda: run_stage("add-ultra"),
    "strip-base": lambda: run_stage("strip-base"),
    "recover": lambda: run_stage("recover"),
    "selftest": stage_selftest,
    "cleanup": stage_cleanup,
    "docs": stage_docs,
}


def main(argv=None):
    console()
    parser = argparse.ArgumentParser(description="Giao diện tiếng Việt Plan A")
    parser.add_argument("--stage", required=True, choices=sorted(STAGES))
    args = parser.parse_args(argv)
    try:
        return STAGES[args.stage]()
    except KeyboardInterrupt:
        print("\n  Đã ngắt.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
