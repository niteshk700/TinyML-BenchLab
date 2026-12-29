"""USB microcontroller detection, handshake validation, reset, and serial reading."""
import glob
import hashlib
import os
import time
from datetime import datetime

from .config import DATASETS_DIR, IGNORE_PORT_KEYWORDS, KNOWN_ARENA_FINGERPRINTS, MCU_VID_PIDS

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()

def scan_datasets():
    found = []
    if os.path.isdir(DATASETS_DIR):
        for name in sorted(os.listdir(DATASETS_DIR)):
            if name.startswith("."):
                continue
            full = os.path.join(DATASETS_DIR, name)
            if os.path.isfile(full):
                found.append({
                    "name": name,
                    "path": full,
                    "size_mb": round(os.path.getsize(full) / (1024 * 1024), 2),
                })
            elif os.path.isdir(full):
                found.append({"name": name + "/", "path": full, "size_mb": 0.0})
    return found

def detect_devices():
    """Return ONLY real USB-connected microcontrollers (strictly filters Bluetooth/audio)."""
    devices = []
    seen = set()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        from serial.tools import list_ports
        for p in list_ports.comports():
            port_l = (p.device or "").lower()
            desc_l = f"{p.description or ''} {p.manufacturer or ''} {p.hwid or ''}".lower()
            if any(k in port_l or k in desc_l for k in IGNORE_PORT_KEYWORDS):
                continue
            vid = p.vid
            info = MCU_VID_PIDS.get(vid)
            if info:
                board_name, mcu, usb_if = info
            elif any(k in port_l or k in desc_l for k in ("usbserial", "slab_usbtouart", "wchusbserial", "ttyusb", "ttyacm", "cp210", "ch340", "ch341", "espressif", "esp32", "esp8266", "arduino", "stm32", "pico")):
                board_name, mcu, usb_if = (p.description or "USB Serial MCU", "Unverified MCU", "USB-UART")
            else:
                continue
            if p.device not in seen:
                seen.add(p.device)
                devices.append({
                    "port": p.device,
                    "board_name": board_name,
                    "mcu": mcu,
                    "usb_interface": usb_if,
                    "vid": f"{p.vid:04X}" if p.vid else "N/A",
                    "pid": f"{p.pid:04X}" if p.pid else "N/A",
                    "vid_pid": f"{p.vid:04X}:{p.pid:04X}" if p.vid and p.pid else "N/A",
                    "connection_status": "Connected (USB)",
                    "firmware_status": "Unverified",
                    "last_detected": now_str,
                })
    except ImportError:
        for pat in ("/dev/cu.usbserial*", "/dev/cu.SLAB_USBtoUART*", "/dev/cu.wchusbserial*", "/dev/ttyUSB*", "/dev/ttyACM*"):
            for path in sorted(glob.glob(pat)):
                if path not in seen:
                    seen.add(path)
                    devices.append({
                        "port": path,
                        "board_name": "USB Serial MCU",
                        "mcu": "Unverified MCU",
                        "usb_interface": "USB-UART",
                        "vid": "N/A", "pid": "N/A", "vid_pid": "N/A",
                        "connection_status": "Connected (USB)",
                        "firmware_status": "Unverified",
                        "last_detected": now_str,
                    })
    return devices

def open_serial_retry(port, baudrate=115200, timeout=1.5, auto_reset=True, retries=3):
    import serial
    last_err = None
    for _ in range(retries):
        try:
            s = serial.Serial()
            s.port = port
            s.baudrate = int(baudrate)
            s.timeout = float(timeout)
            s.xonxoff = False
            s.rtscts = False
            s.dsrdtr = False
            s.open()
            if auto_reset:
                try:
                    s.reset_input_buffer()
                    s.dtr = False
                    s.rts = True
                    time.sleep(0.15)
                    s.rts = False
                    s.dtr = False
                except Exception:
                    pass
            return s
        except Exception as e:
            last_err = e
            time.sleep(0.4)
    raise last_err

def _infer_mcu_from_lines(raw_lines, meta):
    joined = " ".join(raw_lines).upper()
    if "ESP32-S3" in joined:
        return "ESP32-S3", "ESP32-S3 DevKit", "esp32-s3-devkitc-1", 240
    if "ESP32-C3" in joined:
        return "ESP32-C3", "ESP32-C3 DevKit", "esp32-c3-devkitm-1", 160
    if "ESP32" in joined or "RST:0X" in joined or "ETS JUL 29 2019" in joined or "CONFIGSIP:" in joined:
        return "ESP32", "ESP32 DevKit", "esp32dev", 240
    if "ESP8266" in joined or meta.get("CPU_MHZ") in ("80", "160"):
        mhz = int(meta["CPU_MHZ"]) if meta.get("CPU_MHZ", "").isdigit() else 160
        return "ESP8266", "NodeMCU ESP8266", "nodemcuv2", mhz
    return None, None, None, None


def probe_board(port, baudrate=115200):
    """Test communication, auto-identify ESP32 vs ESP8266, and read firmware metadata."""
    ser = None
    try:
        ser = open_serial_retry(port, baudrate=baudrate, timeout=1.5, auto_reset=True)
        meta = {}
        raw_lines = []
        t0 = time.time()
        while time.time() - t0 < 4.5:
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            if not line:
                if meta and (time.time() - t0) > 1.6:
                    break
                continue
            raw_lines.append(line)
            parts = [x.strip() for x in line.split(",")]
            if len(parts) >= 2 and parts[0].isupper() and not parts[0].isdigit():
                meta[parts[0]] = ",".join(parts[1:])
            if "TRIAL," in line or "BENCHMARK COMPLETE" in line:
                break

        mcu, board_name, pio_board, default_cpu = _infer_mcu_from_lines(raw_lines, meta)
        cpu_mhz = int(meta["CPU_MHZ"]) if meta.get("CPU_MHZ", "").isdigit() else default_cpu
        arena = int(meta["ARENA_USED_BYTES"]) if meta.get("ARENA_USED_BYTES", "").isdigit() else None
        fw_model = meta.get("MODEL") or (KNOWN_ARENA_FINGERPRINTS.get(arena) if arena else None)
        is_benchlab = "STATUS" in meta or "ARENA_USED_BYTES" in meta
        return {
            "ok": True,
            "port": port,
            "mcu": mcu,
            "board_name": board_name,
            "pio_board": pio_board,
            "cpu_mhz": cpu_mhz,
            "firmware_verified": is_benchlab,
            "firmware_status": "Verified (TinyML)" if is_benchlab else ("Non-Benchmark Firmware" if raw_lines else "No Serial Output"),
            "model": fw_model,
            "arena_bytes": arena,
            "free_heap_bytes": meta.get("FREE_HEAP_AFTER_BYTES") or meta.get("FREE_HEAP_BEFORE_BYTES"),
            "model_flash_bytes": meta.get("MODEL_FLASH_BYTES"),
            "raw_preview": raw_lines[:10],
        }
    except Exception as e:
        msg = str(e)
        if "Invalid argument" in msg or "22" in msg:
            msg = f"CH340 USB driver locked on {port}. Unplug and replug the USB cable, wait 2 s, and retry."
        return {"ok": False, "port": port, "error": msg}
    finally:
        if ser is not None:
            try:
                ser.close()
            except Exception:
                pass
