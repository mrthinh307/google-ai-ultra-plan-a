"""Menu tiếng Việt cho nhiều tài khoản Plan A, được gọi từ trình khởi chạy batch ASCII."""

import os
import re
import subprocess
import sys
from pathlib import Path

from multiline_ultra import configure_console

STAGES = {
    "1": "inspect",
    "2": "auto",
    "3": "initial",
    "4": "add-ultra",
    "5": "strip-base",
    "6": "recover",
}


def main():
    configure_console()
    if os.name == "nt":
        os.system("title Plan A - Nhieu tai khoan")
    base = Path(__file__).resolve().parent
    print("=" * 60)
    print("  30GB + Gmail → 30GB + AI Ultra → AI Ultra")
    print("  Bạn tự xác nhận giao dịch, script không tự nhấn đăng ký")
    print("=" * 60)
    print("\n  1. Xem ưu đãi và gói đăng ký hiện tại (chỉ đọc)")
    print("  2. Chạy toàn bộ ba giai đoạn")
    print("  3. Tiếp tục từ bước 1")
    print("  4. Tiếp tục từ bước 2")
    print("  5. Tiếp tục từ bước 3")
    print("  6. Khôi phục bước 1 từ giao dịch đã có")
    print("  0. Thoát\n")
    try:
        alias = input("Nhập bí danh tài khoản hiện tại (chữ cái/số/_/-) > ").strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]+", alias):
            print("Bí danh phải có chữ cái, số, dấu gạch dưới hoặc gạch ngang và phải có ít nhất một ký tự.")
            return 1
        choice = input("Chọn [0-6] > ").strip()
        if choice == "0":
            print("Đã hủy.")
            return 0
        if choice not in STAGES:
            print("Lựa chọn không hợp lệ. Hãy nhập từ 0 đến 6.")
            return 1
        state = Path("multiline-ultra-report") / (alias + ".json")
        print("Tệp trạng thái %s" % state)
        command = [
            sys.executable,
            str(base / "multiline_ultra.py"),
            "--stage", STAGES[choice],
            "--state", str(state),
        ]
        return subprocess.call(command, cwd=str(base))
    except (EOFError, KeyboardInterrupt):
        print("\nĐã hủy.")
        return 130
    finally:
        if sys.stdin.isatty():
            try:
                input("\nNhấn Enter để thoát…")
            except (EOFError, KeyboardInterrupt):
                pass


if __name__ == "__main__":
    sys.exit(main())
