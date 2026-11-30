#!/usr/bin/env python3
"""Ghi Serial của sender hoặc drone ra file, đồng thời cho gõ lệnh như Serial Monitor.

Cách dùng:
    python tools/serial_log.py                 # liệt kê cổng COM
    python tools/serial_log.py COM5            # ghi log sender
    python tools/serial_log.py COM7 --name drone --reset

Mỗi lần chạy tạo một file trong drone_alt_hold_1m/logs/, ví dụ
20261129_153012_sender.txt. Mỗi dòng có giờ máy tính ở đầu. Dòng bắt đầu bằng
">>" là lệnh bạn đã gõ. File được ghi xuống đĩa sau từng dòng, nên rút cáp hay
tắt cửa sổ giữa chừng vẫn giữ được phần đã nhận.

Phải đóng Serial Monitor của Arduino IDE trước, vì hai chương trình không mở
chung một cổng COM được.

Cần pyserial: python -m pip install pyserial
"""

import argparse
import datetime as dt
import pathlib
import sys
import threading
import time

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    sys.exit("Thieu pyserial. Chay: python -m pip install pyserial")

LOG_DIR = pathlib.Path(__file__).resolve().parent.parent / "logs"


def stamp() -> str:
    return dt.datetime.now().strftime("%H:%M:%S.%f")[:-3]


class Logger:
    def __init__(self, path: pathlib.Path):
        self.path = path
        self.lock = threading.Lock()
        self.file = open(path, "a", encoding="utf-8", newline="\n")
        # paused chỉ dừng in ra màn hình. File vẫn được ghi đầy đủ.
        self.paused = False

    def write(self, text: str, echo: bool = True) -> None:
        line = f"{stamp()} {text}"
        with self.lock:
            self.file.write(line + "\n")
            self.file.flush()
        if echo and (not self.paused or text.startswith("[LOGGER]")):
            print(text, flush=True)

    def close(self) -> None:
        with self.lock:
            self.file.close()


def open_port(port: str, baud: int, reset: bool) -> serial.Serial:
    ser = serial.Serial()
    ser.port = port
    ser.baudrate = baud
    ser.timeout = 0.2
    # Giữ DTR/RTS thả để mở cổng không làm ESP32 khởi động lại.
    ser.dtr = False
    ser.rts = False
    ser.open()
    if reset:
        # RTS kéo EN xuống: khởi động lại ESP32 để ghi được cả dòng [BUILD].
        ser.rts = True
        time.sleep(0.1)
        ser.rts = False
    return ser


def reader(state: dict, log: Logger, args) -> None:
    buf = bytearray()
    while not state["stop"]:
        ser = state.get("ser")
        if ser is None:
            try:
                ser = open_port(args.port, args.baud, reset=False)
                state["ser"] = ser
                log.write(f"[LOGGER] Da mo lai {args.port}")
            except serial.SerialException:
                time.sleep(1.0)
                continue
        try:
            chunk = ser.read(ser.in_waiting or 1)
        except serial.SerialException:
            log.write(f"[LOGGER] Mat ket noi {args.port}, dang thu mo lai...")
            try:
                ser.close()
            except Exception:
                pass
            state["ser"] = None
            continue
        if not chunk:
            continue
        buf.extend(chunk)
        while b"\n" in buf:
            raw, _, rest = buf.partition(b"\n")
            buf = bytearray(rest)
            log.write(raw.rstrip(b"\r").decode("utf-8", errors="replace"))


def main() -> None:
    ap = argparse.ArgumentParser(description="Ghi Serial ra file trong logs/")
    ap.add_argument("port", nargs="?", help="Cong COM, vi du COM5")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--name", default="sender",
                    help="Ten dat vao file log: sender hoac drone")
    ap.add_argument("--reset", action="store_true",
                    help="Khoi dong lai ESP32 khi mo cong de ghi tu dong [BUILD]")
    args = ap.parse_args()

    if not args.port:
        ports = list(list_ports.comports())
        if not ports:
            print("Khong thay cong COM nao.")
        for p in ports:
            print(f"{p.device:8} {p.description}")
        print("\nChay lai: python tools/serial_log.py COMx [--name drone]")
        return

    LOG_DIR.mkdir(exist_ok=True)
    name = dt.datetime.now().strftime("%Y%m%d_%H%M%S") + f"_{args.name}.txt"
    log = Logger(LOG_DIR / name)

    try:
        ser = open_port(args.port, args.baud, args.reset)
    except serial.SerialException as e:
        log.close()
        (LOG_DIR / name).unlink(missing_ok=True)
        sys.exit(f"Khong mo duoc {args.port}: {e}\n"
                 "Kiem tra Serial Monitor cua Arduino IDE da dong chua.")

    log.write(f"[LOGGER] {dt.datetime.now().isoformat(timespec='seconds')} "
              f"port={args.port} baud={args.baud} name={args.name}")
    print(f"Dang ghi vao {log.path}")
    print("Go lenh roi Enter de gui (vi du 0, 1, 2, 3, 9). Ctrl+C de thoat.")
    print("Enter khi chua go gi: tam dung man hinh de go lenh cho de. "
          "Log van ghi vao file. Gui lenh xong man hinh tu chay lai.\n")

    state = {"ser": ser, "stop": False}
    t = threading.Thread(target=reader, args=(state, log, args), daemon=True)
    t.start()

    try:
        while True:
            text = input().strip()
            if not text:
                log.paused = not log.paused
                if log.paused:
                    print("---- MAN HINH TAM DUNG (log van ghi). Go lenh roi Enter. "
                          "Enter trong de chay lai ----", flush=True)
                else:
                    print("---- MAN HINH CHAY LAI ----", flush=True)
                continue
            log.paused = False
            ser = state.get("ser")
            if ser is None:
                print("[LOGGER] Cong dang mat, lenh chua duoc gui.")
                continue
            log.write(f">> {text}", echo=False)
            ser.write((text + "\n").encode("utf-8"))
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        state["stop"] = True
        t.join(timeout=1.0)
        if state.get("ser"):
            state["ser"].close()
        log.write("[LOGGER] Ket thuc", echo=False)
        log.close()
        print(f"\nDa luu: {log.path}")


if __name__ == "__main__":
    main()
