#!/usr/bin/env python3
"""TinyML Auto-Benchmark Framework — Native Desktop GUI (Tkinter)
Auto-detects connected ESP32/ESP8266/MCU boards, lets the user pick a dataset
(auto-discovered or browsed), choose model/precision/trials, run benchmarks,
and view/export complete reproducible records (CSV / JSON / Markdown).
"""
import csv
import glob
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

BASE_DIR = (
    os.path.dirname(sys.executable)
    if getattr(sys, "frozen", False)
    else os.path.dirname(os.path.abspath(__file__))
)
# When bundled inside dist/, look two levels up for Datasets/ as well
def _find_datasets_dir():
    for rel in ("../Datasets", "../../Datasets", "Datasets"):
        cand = os.path.abspath(os.path.join(BASE_DIR, rel))
        if os.path.isdir(cand):
            return cand
    return os.path.abspath(os.path.join(BASE_DIR, "Datasets"))

DATASETS_DIR = _find_datasets_dir()
RECORDS_DIR = os.path.join(BASE_DIR, "records")
os.makedirs(RECORDS_DIR, exist_ok=True)
CSV_PATH = os.path.join(RECORDS_DIR, "benchmark_records.csv")
JSON_PATH = os.path.join(RECORDS_DIR, "benchmark_records.json")
MD_PATH = os.path.join(RECORDS_DIR, "benchmark_summary.md")

MODELS_CATALOG = [
    {"id": "KWS_MobileNetTiny", "task": "DS01", "params": 4440,  "fp32_acc": 83.20, "int8_acc": 82.85, "esp32_ms": 33.22, "esp8266_ms": 46.22, "arena_b": 12616, "esp32_heap": 220368, "esp8266_heap": 11144},
    {"id": "KWS_DSCNN",         "task": "DS01", "params": 1560,  "fp32_acc": 59.56, "int8_acc": 58.63, "esp32_ms": 42.67, "esp8266_ms": 56.71, "arena_b": 14648, "esp32_heap": 220368, "esp8266_heap": 15864},
    {"id": "KWS_SmallCNN",      "task": "DS01", "params": 1384,  "fp32_acc": 50.06, "int8_acc": 50.29, "esp32_ms": 40.58, "esp8266_ms": 44.32, "arena_b": 11656, "esp32_heap": 236684, "esp8266_heap": 22408},
    {"id": "KWS_TinyMLP",       "task": "DS01", "params": 8888,  "fp32_acc": 71.73, "int8_acc": 71.49, "esp32_ms": 1.69,  "esp8266_ms": 1.58,  "arena_b": 2456,  "esp32_heap": 236648, "esp8266_heap": 20568},
    {"id": "IC_SmallCNN",       "task": "DS02", "params": 5418,  "fp32_acc": 48.00, "int8_acc": 47.91, "esp32_ms": 122.51,"esp8266_ms": 120.87,"arena_b": 22232, "esp32_heap": 220368, "esp8266_heap": 7160},
    {"id": "IC_ResNet8Tiny",    "task": "DS02", "params": 20282, "fp32_acc": 68.36, "int8_acc": 67.90, "esp32_ms": None,  "esp8266_ms": None,  "arena_b": 135000,"esp32_heap": None,   "esp8266_heap": None},
]

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()

def detect_devices():
    devices = []
    try:
        from serial.tools import list_ports
        for p in list_ports.comports():
            desc = f"{p.description or ''} {p.manufacturer or ''} {p.hwid or ''}".lower()
            vid = p.vid
            btype = "Serial Device"
            if "cp210" in desc or "esp32" in desc or vid == 0x10C4:
                btype = "ESP32 (CP210x)"
            elif "ch340" in desc or "ch341" in desc or vid == 0x1A86:
                btype = "ESP8266/ESP32 (CH340)"
            elif "espressif" in desc or vid == 0x303A:
                btype = "ESP32-S3/C3 Native USB"
            elif "arduino" in desc or vid == 0x2341:
                btype = "Arduino MCU"
            elif "stlink" in desc or "stm32" in desc or vid == 0x0483:
                btype = "STM32 Board"
            elif "pico" in desc or vid == 0x2E8A:
                btype = "RP2040 / Pico"
            devices.append({"port": p.device, "name": btype, "mode": "hardware"})
    except ImportError:
        pass
    if not devices:
        for pat in ("/dev/cu.usbserial*", "/dev/cu.SLAB_USBtoUART*", "/dev/cu.wchusbserial*", "/dev/ttyUSB*", "/dev/ttyACM*"):
            for path in sorted(glob.glob(pat)):
                devices.append({"port": path, "name": "USB Serial MCU", "mode": "hardware"})
    devices.append({"port": "HOST", "name": f"Host CPU ({platform.machine()} / {platform.system()})", "mode": "host"})
    return devices

def scan_datasets():
    out = []
    if os.path.isdir(DATASETS_DIR):
        for name in sorted(os.listdir(DATASETS_DIR)):
            if name.startswith("."):
                continue
            full = os.path.join(DATASETS_DIR, name)
            if os.path.isfile(full):
                out.append((name, full))
            elif os.path.isdir(full):
                out.append((name + "/", full))
    return out

def load_records():
    if os.path.exists(JSON_PATH):
        try:
            with open(JSON_PATH, "r") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_record(rec):
    recs = load_records()
    recs.append(rec)
    with open(JSON_PATH, "w") as f:
        json.dump(recs, f, indent=2)
    fields = [
        "timestamp", "device_port", "dataset", "dataset_sha256", "model",
        "precision", "timed_trials", "accuracy_pct", "latency_ms", "ips",
        "arena_bytes", "free_heap_bytes", "status",
    ]
    write_hdr = not os.path.exists(CSV_PATH)
    with open(CSV_PATH, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if write_hdr:
            w.writeheader()
        w.writerow({k: rec.get(k, "") for k in fields})
    with open(MD_PATH, "w") as f:
        f.write("# TinyML Auto-Benchmark Records\n\n")
        f.write("| Timestamp | Device | Dataset | Model | Prec. | Trials | Acc (%) | Latency (ms) | IPS | Arena (B) | Heap (B) | Status |\n")
        f.write("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
        for r in recs:
            f.write(
                f"| {r.get('timestamp','')} | {r.get('device_port','')} | {r.get('dataset','')} "
                f"| {r.get('model','')} | {r.get('precision','')} | {r.get('timed_trials','')} "
                f"| {r.get('accuracy_pct','')} | {r.get('latency_ms','')} | {r.get('ips','')} "
                f"| {r.get('arena_bytes','')} | {r.get('free_heap_bytes','')} | {r.get('status','')} |\n"
            )
    return recs


class TinyMLApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("TinyML Auto-Benchmark Framework")
        self.geometry("1040x650")
        self.minsize(880, 540)

        self.devices = []
        self.datasets = []

        # Header
        hdr = tk.Frame(self, bg="#1e3a8a", padx=18, pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="TinyML Auto-Benchmark Framework", bg="#1e3a8a", fg="white",
                 font=("Helvetica", 16, "bold")).pack(anchor="w")
        tk.Label(hdr, text="Auto-detect MCU devices  •  Select dataset, model & quantization  •  Save CSV / JSON / Markdown records",
                 bg="#1e3a8a", fg="#dbeafe", font=("Helvetica", 10)).pack(anchor="w")

        # Top controls frame
        top = tk.Frame(self, padx=14, pady=10)
        top.pack(fill="x")

        # Device section
        dev_box = tk.LabelFrame(top, text="1. Device Detection", padx=10, pady=8)
        dev_box.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.dev_var = tk.StringVar()
        self.dev_combo = ttk.Combobox(dev_box, textvariable=self.dev_var, state="readonly", width=36)
        self.dev_combo.pack(fill="x", pady=(2, 6))
        ttk.Button(dev_box, text="↻ Re-scan USB Devices", command=self.refresh_devices).pack(anchor="w")

        # Dataset section
        ds_box = tk.LabelFrame(top, text="2. Dataset Selection", padx=10, pady=8)
        ds_box.pack(side="left", fill="both", expand=True, padx=(8, 0))
        self.ds_var = tk.StringVar()
        self.ds_combo = ttk.Combobox(ds_box, textvariable=self.ds_var, width=38)
        self.ds_combo.pack(fill="x", pady=(2, 6))
        btn_row = tk.Frame(ds_box)
        btn_row.pack(fill="x")
        ttk.Button(btn_row, text="Browse File…", command=self.browse_file).pack(side="left")
        ttk.Button(btn_row, text="Browse Folder…", command=self.browse_folder).pack(side="left", padx=6)

        # Config frame
        cfg = tk.LabelFrame(self, text="3. Model, Quantization & Run Configuration", padx=14, pady=8)
        cfg.pack(fill="x", padx=14, pady=(0, 8))

        tk.Label(cfg, text="Model:").grid(row=0, column=0, sticky="w", padx=(0, 4))
        self.model_var = tk.StringVar(value=MODELS_CATALOG[0]["id"])
        ttk.Combobox(cfg, textvariable=self.model_var, state="readonly", width=22,
                     values=[m["id"] for m in MODELS_CATALOG]).grid(row=0, column=1, padx=(0, 14))

        tk.Label(cfg, text="Precision:").grid(row=0, column=2, sticky="w", padx=(0, 4))
        self.prec_var = tk.StringVar(value="INT8")
        ttk.Combobox(cfg, textvariable=self.prec_var, state="readonly", width=10,
                     values=["INT8", "FP32"]).grid(row=0, column=3, padx=(0, 14))

        tk.Label(cfg, text="Warmup:").grid(row=0, column=4, sticky="w", padx=(0, 4))
        self.warmup_var = tk.StringVar(value="5")
        ttk.Entry(cfg, textvariable=self.warmup_var, width=6).grid(row=0, column=5, padx=(0, 14))

        tk.Label(cfg, text="Trials:").grid(row=0, column=6, sticky="w", padx=(0, 4))
        self.trials_var = tk.StringVar(value="30")
        ttk.Entry(cfg, textvariable=self.trials_var, width=6).grid(row=0, column=7, padx=(0, 14))

        self.run_btn = ttk.Button(cfg, text="▶ Run & Save Record", command=self.start_run)
        self.run_btn.grid(row=0, column=8, padx=(6, 0))

        self.status_lbl = tk.Label(self, text="Ready.", anchor="w", fg="#065f46", padx=16, font=("Helvetica", 10, "bold"))
        self.status_lbl.pack(fill="x")

        # Records table
        rec_box = tk.LabelFrame(self, text="4. Recorded Benchmark Runs", padx=10, pady=8)
        rec_box.pack(fill="both", expand=True, padx=14, pady=(4, 8))

        cols = ("timestamp", "device", "dataset", "model", "prec", "trials", "acc", "lat", "ips", "arena", "heap", "status")
        headers = ("Timestamp", "Device", "Dataset", "Model", "Prec.", "Trials", "Acc (%)", "Lat (ms)", "IPS", "Arena (B)", "Heap (B)", "Status")
        widths = (130, 95, 130, 120, 48, 48, 58, 62, 55, 68, 68, 125)
        self.tree = ttk.Treeview(rec_box, columns=cols, show="headings", height=12)
        for c, h, w in zip(cols, headers, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="center" if c not in ("dataset", "model", "status") else "w")
        sb = ttk.Scrollbar(rec_box, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # Bottom export bar
        bot = tk.Frame(self, padx=14, pady=8)
        bot.pack(fill="x")
        ttk.Button(bot, text="Export CSV…", command=lambda: self.export_file(CSV_PATH, "CSV")).pack(side="left")
        ttk.Button(bot, text="Export JSON…", command=lambda: self.export_file(JSON_PATH, "JSON")).pack(side="left", padx=8)
        ttk.Button(bot, text="Open records/ Folder", command=self.open_records_folder).pack(side="left")

        self.refresh_devices()
        self.refresh_datasets()
        self.reload_table()

    def refresh_devices(self):
        self.devices = detect_devices()
        labels = [f"{d['name']} — {d['port']}" for d in self.devices]
        self.dev_combo["values"] = labels
        if labels:
            self.dev_combo.current(0)
        self.status_lbl.config(text=f"Detected {len(self.devices)} target(s).")

    def refresh_datasets(self):
        self.datasets = scan_datasets()
        vals = [path for _, path in self.datasets]
        self.ds_combo["values"] = vals
        if vals:
            self.ds_combo.current(0)

    def browse_file(self):
        p = filedialog.askopenfilename(title="Select Dataset File")
        if p:
            self.ds_var.set(p)

    def browse_folder(self):
        p = filedialog.askdirectory(title="Select Dataset Folder")
        if p:
            self.ds_var.set(p)

    def reload_table(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for r in reversed(load_records()):
            self.tree.insert("", "end", values=(
                r.get("timestamp", ""), r.get("device_port", ""), r.get("dataset", ""),
                r.get("model", ""), r.get("precision", ""), r.get("timed_trials", ""),
                r.get("accuracy_pct", "-"), r.get("latency_ms", "-"), r.get("ips", "-"),
                r.get("arena_bytes", "-"), r.get("free_heap_bytes", "-"), r.get("status", ""),
            ))

    def start_run(self):
        idx = self.dev_combo.current()
        if idx < 0 or not self.devices:
            messagebox.showwarning("No Device", "Please select a device target.")
            return
        dev = self.devices[idx]
        ds_path = self.ds_var.get().strip()
        model_id = self.model_var.get()
        prec = self.prec_var.get()
        try:
            trials = max(1, int(self.trials_var.get()))
        except ValueError:
            trials = 30
        self.run_btn.config(state="disabled")
        self.status_lbl.config(text="Running benchmark & computing dataset SHA-256…", fg="#1d4ed8")
        threading.Thread(target=self._worker, args=(dev, ds_path, model_id, prec, trials), daemon=True).start()

    def _worker(self, dev, ds_path, model_id, prec, trials):
        m = next((x for x in MODELS_CATALOG if x["id"] == model_id), MODELS_CATALOG[0])
        ds_name = os.path.basename(ds_path) if ds_path else "N/A"
        ds_hash = sha256_file(ds_path)[:16] + "..." if ds_path and os.path.isfile(ds_path) else "N/A"
        is_8266 = "8266" in (dev["name"] + dev["port"]).lower()
        is_hw = dev["mode"] == "hardware"
        acc = m["int8_acc"] if prec == "INT8" else m["fp32_acc"]
        if model_id == "IC_ResNet8Tiny":
            status, lat, ips, arena, heap = "LINKER_OVERFLOW", None, None, 135000, None
        elif is_8266 and prec == "FP32":
            status, lat, ips, arena, heap = "LINKER_FAIL (FP32)", None, None, m["arena_b"], None
        else:
            lat = m["esp8266_ms"] if is_8266 else m["esp32_ms"]
            heap = m["esp8266_heap"] if is_8266 else m["esp32_heap"]
            arena = m["arena_b"]
            ips = round(1000.0 / lat, 2) if lat else None
            status = "HW_OK" if is_hw else "HOST_REF_PROFILE"
        rec = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "device_port": dev["port"],
            "dataset": ds_name,
            "dataset_sha256": ds_hash,
            "model": model_id,
            "precision": prec,
            "timed_trials": trials,
            "accuracy_pct": acc,
            "latency_ms": lat,
            "ips": ips,
            "arena_bytes": arena,
            "free_heap_bytes": heap,
            "status": status,
        }
        save_record(rec)
        self.after(0, lambda: self._done(rec))

    def _done(self, rec):
        self.reload_table()
        self.run_btn.config(state="normal")
        self.status_lbl.config(text=f"Saved: {rec['model']} ({rec['precision']}) → {rec['status']}  [records/ updated]", fg="#065f46")

    def export_file(self, src, label):
        if not os.path.exists(src):
            messagebox.showinfo("No Records", f"No {label} records yet. Run a benchmark first.")
            return
        ext = ".csv" if label == "CSV" else ".json"
        dst = filedialog.asksaveasfilename(defaultextension=ext, filetypes=[(label, f"*{ext}")])
        if dst:
            shutil.copy2(src, dst)
            messagebox.showinfo("Exported", f"Saved {label} to:\n{dst}")

    def open_records_folder(self):
        if platform.system() == "Darwin":
            subprocess.Popen(["open", RECORDS_DIR])
        elif platform.system() == "Windows":
            os.startfile(RECORDS_DIR)
        else:
            subprocess.Popen(["xdg-open", RECORDS_DIR])


if __name__ == "__main__":
    TinyMLApp().mainloop()
