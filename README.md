# TinyML BenchLab

**An open-source, reproducible desktop benchmarking platform for quantized TinyML models on Espressif ESP32 and ESP8266 microcontrollers.**

Built for M.Tech / academic research, hardware performance evaluation, and reproducible benchmarking — with strict USB device verification, zero simulated results, SQLite raw trial storage, and one-click academic PDF/Excel/Reproducibility Bundle exports.

---

## Features

- **Automatic ESP32 & ESP8266 Identification** — Distinguishes ESP32 (`esp32dev`, `240 MHz`) from ESP8266 (`nodemcuv2`, `160 MHz`) over CH340/CP210x USB-serial via live firmware/ROM handshake (filters out Bluetooth audio & debug ports).
- **Real-Time Live Hardware Benchmarking** — Full-viewport responsive UI with SSE-streamed per-trial latency charts, serial terminal console, KPI readouts, and safe cancellation.
- **Built-In PlatformIO Firmware Flasher** — Generates, compiles, and flashes `Small` / `Standard` / `Wide` INT8 MLP benchmark firmware directly from the UI with build history.
- **Linker-Overflow & `MicroMutableOpResolver<N>` Predictor** — Predicts Espressif `dram0_0_seg` / `80 KB` DRAM fit and auto-generates minimal C++ operator-resolver code.
- **`.tflite` FlatBuffer Auditor** — Validates `TFL3` headers, estimates arena/Flash footprints, and feeds into the feasibility predictor.
- **Dual-Mode Overhead & Phase-Isolated EDP Calculators** — Compare Bare-Metal C++ vs. TFLM interpreter overhead and compute INA219-ready power (`mW`), energy (`mJ`), and Energy-Delay Product (`mJ·ms`).
- **Statistical Analysis & SQLite Provenance** — Stores every raw trial in SQLite with dataset SHA-256, mean, median, SD, P95, P99, **95% t-confidence intervals**, and non-destructive **Tukey IQR outlier flags**.
- **One-Click Exports & Reproducibility Bundle (`.zip`)** — Export **PDF**, **Excel (`.xlsx`)**, **CSV**, **JSON**, **Markdown**, or a complete SHA-256-manifested reproducibility `.zip` bundle.

## Screenshots

| Live Run Console | Results & Comparison | Experiment Records |
| :---: | :---: | :---: |
| ![Run Console](docs/screenshots/run.png) | ![Results Dashboard](docs/screenshots/results.png) | ![Experiment Records](docs/screenshots/records.png) |

## Quick Start

```bash
pip install -r requirements.txt
python3 app.py
```

### Build Standalone Desktop Executables
- **macOS (`.app`):** `bash build_mac_app.sh` → `dist/TinyML_BenchLab.app`
- **Windows (`.exe`):** double-click `build_exe.bat` → `dist\TinyML_BenchLab.exe`

## Project Structure

```text
benchlab/
├── config.py        # Paths, board VID/PID registry, model presets
├── db.py            # SQLite store (experiments, raw_trials, build_history, settings)
├── hardware.py      # Strict USB MCU detection, ESP32/8266 auto-ID, CH340 retry
├── firmware.py      # PlatformIO firmware generator & upload helpers
├── feasibility.py   # Linker overflow predictor, .tflite auditor, EDP calculator
├── stats_engine.py  # NumPy/SciPy summary stats, 95% CI, IQR outlier flagging
├── reports.py       # PDF, XLSX, CSV, JSON, MD & Reproducibility Bundle (.zip)
└── ui_html.py       # Responsive Linear/Vercel-style desktop interface
```

## License
MIT License — see [LICENSE](LICENSE).
