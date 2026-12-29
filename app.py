#!/usr/bin/env python3
"""TinyML BenchLab — Desktop Server & SSE Execution Engine."""
import json
import os
import platform
import shutil
import subprocess
import threading
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from benchlab import db, feasibility, firmware, hardware, reports, stats_engine
from benchlab.config import APP_NAME, KNOWN_ARENA_FINGERPRINTS, MODEL_PRESETS
from benchlab.ui_html import UI_HTML

_cancel_event = threading.Event()


class BenchLabHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, code=200):
        raw = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _file(self, data, ctype, fname):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Disposition", f'attachment; filename="{fname}"')
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _sse(self, obj):
        self.wfile.write(f"data: {json.dumps(obj)}\n\n".encode("utf-8"))
        self.wfile.flush()

    def do_GET(self):
        parsed = urlparse(self.path)
        p = parsed.path
        qs = parse_qs(parsed.query)

        if p == "/":
            raw = UI_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        elif p == "/api/bootstrap":
            self._json({
                "presets": MODEL_PRESETS,
                "datasets": hardware.scan_datasets(),
                "experiments": db.list_experiments(),
                "settings": db.get_settings(),
            })
        elif p == "/api/devices":
            self._json({"devices": hardware.detect_devices()})
        elif p == "/api/probe":
            port = (qs.get("port") or [""])[0]
            self._json(hardware.probe_board(port))
        elif p == "/api/experiments":
            self._json({"experiments": db.list_experiments()})
        elif p == "/api/experiment":
            exp_id = (qs.get("id") or [""])[0]
            exp = db.get_experiment(exp_id)
            self._json(exp or {}, code=200 if exp else 404)
        elif p == "/api/builds":
            self._json({"builds": db.list_builds()})
        elif p == "/api/export/csv":
            self._file(reports.export_csv_bytes(db.list_experiments()), "text/csv", "benchlab_experiments.csv")
        elif p == "/api/export/json":
            data = json.dumps(db.list_experiments(), indent=2).encode("utf-8")
            self._file(data, "application/json", "benchlab_experiments.json")
        elif p == "/api/export/md":
            self._file(reports.export_markdown_bytes(db.list_experiments()), "text/markdown", "benchlab_report.md")
        elif p == "/api/export/xlsx":
            self._file(reports.export_xlsx_bytes(db.list_experiments()), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "benchlab_experiments.xlsx")
        elif p == "/api/export/pdf":
            exp_id = (qs.get("exp_id") or [""])[0]
            single = db.get_experiment(exp_id) if exp_id else None
            exps = db.list_experiments()
            pdf = reports.generate_pdf_bytes(exps, single_exp=single)
            fname = f"{exp_id}.pdf" if single else "benchlab_research_report.pdf"
            self._file(pdf, "application/pdf", fname)
        elif p == "/api/export/bundle":
            bundle = reports.export_reproducibility_bundle_bytes(db.list_experiments())
            self._file(bundle, "application/zip", "TinyML_BenchLab_Reproducibility_Bundle.zip")
        elif p == "/api/flash-stream":
            self._handle_flash_stream(qs)
        elif p == "/api/run-stream":
            self._handle_run_stream(qs)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        parsed = urlparse(self.path)
        p = parsed.path
        qs = parse_qs(parsed.query)
        if p == "/api/cancel":
            _cancel_event.set()
            self._json({"cancelled": True})
        elif p == "/api/experiment/delete":
            exp_id = (qs.get("id") or [""])[0]
            if exp_id:
                db.delete_experiment(exp_id)
            self._json({"ok": True})
        elif p == "/api/settings":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            db.update_settings(body)
            self._json({"ok": True})
        elif p == "/api/backup":
            path = db.backup_db()
            self._json({"path": path})
        elif p == "/api/feasibility":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            res = feasibility.predict_feasibility(
                int(body.get("arena_bytes", 12616)),
                int(body.get("flash_bytes", 15300)),
                body.get("ops") or [],
            )
            self._json(res)
        elif p == "/api/tflite/audit":
            import base64
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            raw = base64.b64decode(body.get("data_b64") or "")
            self._json(feasibility.audit_tflite_bytes(raw, body.get("filename", "model.tflite")))
        elif p == "/api/power/compute":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            self._json(feasibility.compute_edp(
                body.get("voltage_v", 3.3),
                body.get("pre_ma", 20.0),
                body.get("inf_ma", 85.0),
                body.get("post_ma", 20.0),
                body.get("latency_ms", 1.69),
            ))
        else:
            self.send_response(404)
            self.end_headers()

    def _handle_flash_stream(self, qs):
        port = (qs.get("port") or [""])[0]
        board = (qs.get("board") or ["esp32dev"])[0]
        preset = (qs.get("preset") or ["std"])[0]
        action = (qs.get("action") or ["upload"])[0]
        trials = max(1, min(1000000, int((qs.get("trials") or ["30"])[0])))
        cpu = max(80, min(240, int((qs.get("cpu") or ["240"])[0])))

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()

        log_buf = []
        try:
            fw_dir = firmware.prepare_project(board, port, preset, trials, cpu)
            cmd = firmware.pio_command(port, action=action)
            self._sse({"log": f"[gen] Prepared {fw_dir} | cmd: {' '.join(cmd)}"})
            proc = subprocess.Popen(cmd, cwd=fw_dir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in proc.stdout:
                ln = line.strip()
                if ln:
                    log_buf.append(ln)
                    self._sse({"log": ln})
            code = proc.wait()
            status = "SUCCESS" if code == 0 else "FAILED"
            db.log_build(port, board, preset, trials, cpu, status, "\n".join(log_buf))
            self._sse({"log": f"[result] Build/flash {status} (exit {code})", "done": True})
        except Exception as e:
            db.log_build(port, board, preset, trials, cpu, "ERROR", str(e))
            self._sse({"log": f"[error] {e}", "done": True})

    def _handle_run_stream(self, qs):
        _cancel_event.clear()
        port = (qs.get("port") or [""])[0]
        board_name = (qs.get("board_name") or ["USB MCU"])[0]
        mcu = (qs.get("mcu") or ["Unknown"])[0]
        vid_pid = (qs.get("vid_pid") or ["N/A"])[0]
        ds_path = (qs.get("dataset") or [""])[0]
        preset = (qs.get("preset") or ["std"])[0]
        exp_name = (qs.get("exp_name") or ["Benchmark Run"])[0]
        researcher = (qs.get("researcher") or ["Nitesh Kumar"])[0]
        project = (qs.get("project") or [""])[0]
        notes = (qs.get("notes") or [""])[0]
        baud = int((qs.get("baud") or ["115200"])[0])
        timeout_s = max(5, min(120, int((qs.get("timeout") or ["25"])[0])))
        req_trials = max(1, min(1000000, int((qs.get("trials") or ["30"])[0])))
        warmup = int((qs.get("warmup") or ["5"])[0])
        auto_reset = (qs.get("reset") or ["1"])[0] == "1"

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()

        exp_id = db.next_exp_id()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        live_ports = {d["port"] for d in hardware.detect_devices()}
        if not port or port not in live_ports:
            self._sse({"pct": 0, "text": "Device not connected.", "log": "[error] Selected USB board not found.", "done": True})
            return

        ds_name = os.path.basename(ds_path) if ds_path else "N/A"
        ds_size = round(os.path.getsize(ds_path) / (1024 * 1024), 2) if ds_path and os.path.isfile(ds_path) else 0.0
        self._sse({"pct": 12, "text": f"Hashing dataset {ds_name}...", "log": f"[exp] {exp_id} | Dataset: {ds_name}"})
        ds_hash = hardware.sha256_file(ds_path) if ds_path and os.path.isfile(ds_path) else "N/A"
        self._sse({"pct": 22, "text": "Opening serial port...", "log": f"[sha256] {ds_hash[:24]}..."})

        ser = None
        meta, raw_lines, trial_rows, inf_us = {}, [], [], []
        try:
            ser = hardware.open_serial_retry(port, baudrate=baud, timeout=1.5, auto_reset=auto_reset)
            last_data_ts = time.time()
            round_idx = 1
            emit_every = 1 if req_trials <= 500 else max(1, req_trials // 400)
            self._sse({"pct": 5, "text": f"Collecting {req_trials:,} live trials from {port}..."})
            while len(inf_us) < req_trials:
                if _cancel_event.is_set():
                    self._sse({"pct": 0, "text": f"Cancelled at {len(inf_us):,}/{req_trials:,} trials.", "log": "[cancel] Serial port released safely.", "done": True})
                    return
                if (time.time() - last_data_ts) > timeout_s:
                    self._sse({"log": f"[timeout] Idle for {timeout_s}s after {len(inf_us):,} trials."})
                    break
                line = ser.readline().decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                last_data_ts = time.time()
                if len(raw_lines) < 300:
                    raw_lines.append(line)
                if "BENCHMARK COMPLETE" in line:
                    if len(inf_us) < req_trials:
                        round_idx += 1
                        remaining = req_trials - len(inf_us)
                        try:
                            # Single-batch command (benchlab-1.1.0+); older firmware safely ignores args & restarts batch
                            ser.write(f"RUN:{remaining}\n".encode("ascii"))
                            ser.flush()
                        except Exception:
                            break
                        if round_idx <= 5 or round_idx % 10 == 0:
                            self._sse({"log": f"[round {round_idx}] Requesting RUN:{remaining:,} ({len(inf_us):,}/{req_trials:,} done)"})
                        continue
                    self._sse({"log": line})
                    break
                parts = [x.strip() for x in line.split(",")]
                if len(parts) >= 2 and parts[0].isupper() and not parts[0].isdigit():
                    meta[parts[0]] = ",".join(parts[1:])
                    if round_idx == 1:
                        self._sse({"log": line})
                    kpis = {}
                    if parts[0] == "MODEL":
                        kpis["Model"] = meta["MODEL"]
                    if parts[0] == "ARENA_USED_BYTES" and parts[1].isdigit():
                        ab = int(parts[1])
                        kpis["Arena"] = f"{ab:,} B"
                        if "MODEL" not in meta:
                            kpis["Model"] = KNOWN_ARENA_FINGERPRINTS.get(ab, "Custom Firmware")
                    if parts[0] == "FREE_HEAP_AFTER_BYTES" and parts[1].isdigit():
                        kpis["Heap"] = f"{int(parts[1]):,} B"
                    if kpis:
                        self._sse({"kpis": kpis})
                elif len(parts) >= 3 and parts[0].isdigit() and parts[2].isdigit():
                    if len(inf_us) >= req_trials:
                        continue
                    tnum = len(inf_us) + 1
                    acq = int(parts[1]) if parts[1].isdigit() else None
                    ius = int(parts[2])
                    ims = ius / 1000.0
                    pred = int(parts[3]) if len(parts) > 3 and parts[3].lstrip("-").isdigit() else None
                    inf_us.append(ius)
                    trial_rows.append({
                        "trial_num": tnum, "acq_us": acq, "inf_us": ius, "inf_ms": round(ims, 4),
                        "pred_class": pred, "recorded_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    })
                    if tnum == 1 or tnum == req_trials or tnum % emit_every == 0:
                        pct = min(98, int((tnum / req_trials) * 98))
                        self._sse({
                            "pct": pct,
                            "text": f"Trial {tnum:,}/{req_trials:,} — {ims:.3f} ms",
                            "trial_ms": round(ims, 4),
                            "log": f"[trial {tnum:04d}] {ims:.3f} ms (pred={pred})",
                        })
                else:
                    if round_idx == 1:
                        self._sse({"log": line})
                    if len(line) > 4:
                        meta.setdefault("_NON_TINYML", line)
        except Exception as e:
            msg = str(e)
            if "Invalid argument" in msg or "22" in msg:
                msg = f"CH340 USB driver locked on {port}. Unplug and replug USB, wait 2 s, then refresh devices."
            self._sse({"pct": 0, "text": f"Serial error: {msg}", "log": f"[error] {msg}", "done": True})
            return
        finally:
            if ser is not None:
                try:
                    ser.close()
                except Exception:
                    pass

        if not inf_us:
            sample = meta.get("_NON_TINYML", "")
            status = "WRONG_FIRMWARE" if sample else "NO_TRIALS"
            msg = f"Non-benchmark firmware detected: {sample[:80]}" if sample else "No benchmark trials received from board."
            self._sse({"pct": 0, "text": msg, "log": f"[{status}] {msg}", "done": True})
            return

        summary, outlier_flags = stats_engine.compute_trial_stats(inf_us)
        for row, is_out in zip(trial_rows, outlier_flags):
            row["is_outlier"] = is_out

        arena = int(meta["ARENA_USED_BYTES"]) if meta.get("ARENA_USED_BYTES", "").isdigit() else None
        fw_model = meta.get("MODEL") or KNOWN_ARENA_FINGERPRINTS.get(arena, "Custom Firmware")

        exp_record = {
            "exp_id": exp_id, "exp_name": exp_name, "researcher": researcher, "project": project,
            "description": "", "notes": notes, "created_at": now_str,
            "device_port": port, "board_name": board_name, "mcu": mcu, "usb_vid_pid": vid_pid,
            "cpu_mhz": int(meta["CPU_MHZ"]) if meta.get("CPU_MHZ", "").isdigit() else None,
            "firmware_model": fw_model, "firmware_version": meta.get("FW_VERSION", "unknown"),
            "model_preset": preset, "dataset_name": ds_name, "dataset_size_mb": ds_size, "dataset_sha256": ds_hash,
            "baud_rate": baud, "warmup_runs": warmup, "requested_trials": req_trials,
            "completed_trials": summary["completed_trials"],
            "mean_latency_ms": summary["mean_latency_ms"],
            "median_latency_ms": summary["median_latency_ms"],
            "min_latency_ms": summary["min_latency_ms"],
            "max_latency_ms": summary["max_latency_ms"],
            "std_latency_ms": summary["std_latency_ms"],
            "p95_latency_ms": summary["p95_latency_ms"],
            "p99_latency_ms": summary["p99_latency_ms"],
            "ci95_low_ms": summary["ci95_low_ms"],
            "ci95_high_ms": summary["ci95_high_ms"],
            "outlier_count": summary["outlier_count"],
            "throughput_ips": summary["throughput_ips"],
            "arena_used_bytes": arena,
            "free_heap_before": int(meta["FREE_HEAP_BEFORE_BYTES"]) if meta.get("FREE_HEAP_BEFORE_BYTES", "").isdigit() else None,
            "free_heap_after": int(meta["FREE_HEAP_AFTER_BYTES"]) if meta.get("FREE_HEAP_AFTER_BYTES", "").isdigit() else None,
            "max_free_block": int(meta["MAX_FREE_BLOCK_BYTES"]) if meta.get("MAX_FREE_BLOCK_BYTES", "").isdigit() else None,
            "model_flash_bytes": int(meta["MODEL_FLASH_BYTES"]) if meta.get("MODEL_FLASH_BYTES", "").isdigit() else None,
            "ina219_connected": 0, "avg_power_mw": None, "energy_per_inf_mj": None,
            "status": "LIVE_HW_OK", "error_message": None, "archived": 0,
            "raw_logs": "\n".join(raw_lines[-200:]),
        }
        db.save_experiment(exp_record, trial_rows)
        self._sse({
            "pct": 100,
            "text": f"Saved {exp_id}: {fw_model} — {summary['mean_latency_ms']:.3f} ms ({summary['throughput_ips']:.2f} IPS)",
            "kpis": {
                "Model": fw_model,
                "Lat": f"{summary['mean_latency_ms']:.3f} ms",
                "Ips": f"{summary['throughput_ips']:.2f} IPS",
                "Arena": f"{arena:,} B" if arena else "--",
                "Heap": f"{exp_record['free_heap_after']:,} B" if exp_record['free_heap_after'] else "--",
            },
            "log": f"[saved] {exp_id} stored in SQLite (n={summary['completed_trials']}, outliers={summary['outlier_count']})",
            "experiments": db.list_experiments(),
            "done": True,
        })


if __name__ == "__main__":
    port = 8765
    url = f"http://127.0.0.1:{port}"
    server = ThreadingHTTPServer(("127.0.0.1", port), BenchLabHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"{APP_NAME} running at {url}")
    launched = False
    if platform.system() == "Darwin":
        chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if os.path.exists(chrome):
            subprocess.Popen([chrome, f"--app={url}", "--window-size=1280,860"])
            launched = True
    elif platform.system() == "Windows":
        for exe in ("msedge", "chrome"):
            if shutil.which(exe):
                subprocess.Popen([exe, f"--app={url}", "--window-size=1280,860"])
                launched = True
                break
    if not launched:
        webbrowser.open(url)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        server.shutdown()
