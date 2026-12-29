"""SQLite persistent database for TinyML BenchLab."""
import json
import os
import shutil
import sqlite3
import threading
from datetime import datetime

from .config import BACKUP_DIR, DB_PATH

_lock = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS experiments (
    exp_id TEXT PRIMARY KEY,
    exp_name TEXT,
    researcher TEXT,
    project TEXT,
    description TEXT,
    notes TEXT,
    created_at TEXT NOT NULL,
    device_port TEXT,
    board_name TEXT,
    mcu TEXT,
    usb_vid_pid TEXT,
    cpu_mhz INTEGER,
    firmware_model TEXT,
    firmware_version TEXT,
    model_preset TEXT,
    dataset_name TEXT,
    dataset_size_mb REAL,
    dataset_sha256 TEXT,
    baud_rate INTEGER,
    warmup_runs INTEGER,
    requested_trials INTEGER,
    completed_trials INTEGER,
    mean_latency_ms REAL,
    median_latency_ms REAL,
    min_latency_ms REAL,
    max_latency_ms REAL,
    std_latency_ms REAL,
    p95_latency_ms REAL,
    p99_latency_ms REAL,
    ci95_low_ms REAL,
    ci95_high_ms REAL,
    outlier_count INTEGER,
    throughput_ips REAL,
    arena_used_bytes INTEGER,
    free_heap_before INTEGER,
    free_heap_after INTEGER,
    max_free_block INTEGER,
    model_flash_bytes INTEGER,
    ina219_connected INTEGER DEFAULT 0,
    avg_power_mw REAL,
    energy_per_inf_mj REAL,
    status TEXT NOT NULL,
    error_message TEXT,
    archived INTEGER DEFAULT 0,
    raw_logs TEXT
);

CREATE TABLE IF NOT EXISTS raw_trials (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exp_id TEXT NOT NULL,
    trial_num INTEGER NOT NULL,
    acq_us INTEGER,
    inf_us INTEGER NOT NULL,
    inf_ms REAL NOT NULL,
    pred_class INTEGER,
    is_outlier INTEGER DEFAULT 0,
    recorded_at TEXT,
    FOREIGN KEY (exp_id) REFERENCES experiments(exp_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS build_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    port TEXT,
    board TEXT,
    preset TEXT,
    trials INTEGER,
    cpu_mhz INTEGER,
    status TEXT,
    log_excerpt TEXT
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);
"""

def _conn():
    c = sqlite3.connect(DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON;")
    return c

def init_db():
    with _lock:
        c = _conn()
        try:
            c.executescript(SCHEMA)
            defaults = {
                "researcher": "Nitesh Kumar",
                "project": "M.Tech Dissertation — TinyML Benchmarking",
                "default_baud": "115200",
                "default_timeout": "25",
                "default_trials": "30",
                "default_warmup": "5",
                "auto_reset": "1",
                "ina219_enabled": "0",
            }
            for k, v in defaults.items():
                c.execute("INSERT OR IGNORE INTO settings(key, value) VALUES(?, ?)", (k, v))
            c.commit()
        finally:
            c.close()

def next_exp_id():
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"EXP-{stamp}"

def save_experiment(exp, trials):
    with _lock:
        c = _conn()
        try:
            cols = list(exp.keys())
            placeholders = ",".join(["?"] * len(cols))
            c.execute(f"INSERT INTO experiments({','.join(cols)}) VALUES({placeholders})", [exp[k] for k in cols])
            for t in trials:
                c.execute(
                    "INSERT INTO raw_trials(exp_id, trial_num, acq_us, inf_us, inf_ms, pred_class, is_outlier, recorded_at) VALUES(?,?,?,?,?,?,?,?)",
                    (exp["exp_id"], t["trial_num"], t.get("acq_us"), t["inf_us"], t["inf_ms"], t.get("pred_class"), int(t.get("is_outlier", 0)), t.get("recorded_at")),
                )
            c.commit()
        finally:
            c.close()

def list_experiments(include_archived=False):
    with _lock:
        c = _conn()
        try:
            q = "SELECT * FROM experiments" + ("" if include_archived else " WHERE archived=0") + " ORDER BY created_at DESC"
            return [dict(r) for r in c.execute(q).fetchall()]
        finally:
            c.close()

def get_experiment(exp_id):
    with _lock:
        c = _conn()
        try:
            row = c.execute("SELECT * FROM experiments WHERE exp_id=?", (exp_id,)).fetchone()
            if not row:
                return None
            exp = dict(row)
            exp["trials"] = [dict(t) for t in c.execute(
                "SELECT * FROM raw_trials WHERE exp_id=? ORDER BY trial_num ASC", (exp_id,)
            ).fetchall()]
            return exp
        finally:
            c.close()

def delete_experiment(exp_id):
    with _lock:
        c = _conn()
        try:
            c.execute("DELETE FROM experiments WHERE exp_id=?", (exp_id,))
            c.commit()
        finally:
            c.close()

def archive_experiment(exp_id, archived=1):
    with _lock:
        c = _conn()
        try:
            c.execute("UPDATE experiments SET archived=? WHERE exp_id=?", (int(archived), exp_id))
            c.commit()
        finally:
            c.close()

def log_build(port, board, preset, trials, cpu_mhz, status, log_excerpt):
    with _lock:
        c = _conn()
        try:
            c.execute(
                "INSERT INTO build_history(created_at, port, board, preset, trials, cpu_mhz, status, log_excerpt) VALUES(?,?,?,?,?,?,?,?)",
                (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), port, board, preset, trials, cpu_mhz, status, log_excerpt[-2000:]),
            )
            c.commit()
        finally:
            c.close()

def list_builds():
    with _lock:
        c = _conn()
        try:
            return [dict(r) for r in c.execute("SELECT * FROM build_history ORDER BY id DESC LIMIT 50").fetchall()]
        finally:
            c.close()

def get_settings():
    with _lock:
        c = _conn()
        try:
            return {r["key"]: r["value"] for r in c.execute("SELECT key, value FROM settings").fetchall()}
        finally:
            c.close()

def update_settings(updates):
    with _lock:
        c = _conn()
        try:
            for k, v in updates.items():
                c.execute("INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (str(k), str(v)))
            c.commit()
        finally:
            c.close()

def backup_db():
    if not os.path.exists(DB_PATH):
        return None
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dst = os.path.join(BACKUP_DIR, f"benchlab_backup_{stamp}.db")
    shutil.copy2(DB_PATH, dst)
    return dst

init_db()
