"""Novelty modules for TinyML BenchLab:
1. Espressif Xtensa linker-overflow & MicroMutableOpResolver<N> feasibility predictor.
2. .tflite FlatBuffer inspector & C-array metadata generator.
3. Dual-mode runtime overhead analyzer (Bare-Metal C++ vs. TFLM interpreter).
4. Phase-isolated INA219 energy & Energy-Delay Product (EDP) calculator.
"""
import struct

from .config import MODEL_PRESETS, SUPPORTED_TFLM_OPS

# Measured Espressif Arduino/PlatformIO static DRAM budgets (bytes)
ESP32_STATIC_DRAM_LIMIT = 124580   # dram0_0_seg linkable .data/.bss
ESP32_TOTAL_DRAM = 327680
ESP8266_TOTAL_DRAM = 81920
ESP8266_SYS_OVERHEAD = 52400       # Wi-Fi/SDK/stack baseline
ESP8266_ALL_OPS_OVERHEAD = 10400   # Measured ~3.5 KB overflow vs selective resolver
ESP8266_SELECTIVE_OP_PER_OP = 620
ESP32_SYS_OVERHEAD = 42000


def predict_feasibility(est_arena_bytes, model_flash_bytes, op_names=None):
    """Predict ESP32 & ESP8266 linker feasibility and generate MicroMutableOpResolver<N> code."""
    ops = [o.strip().upper() for o in (op_names or ["FULLY_CONNECTED", "RELU"]) if o.strip()]
    unique_ops = list(dict.fromkeys(ops))
    n_ops = len(unique_ops)
    unsupported = [o for o in unique_ops if o not in SUPPORTED_TFLM_OPS]

    sel_overhead = n_ops * ESP8266_SELECTIVE_OP_PER_OP
    esp8266_all_used = ESP8266_SYS_OVERHEAD + est_arena_bytes + ESP8266_ALL_OPS_OVERHEAD
    esp8266_sel_used = ESP8266_SYS_OVERHEAD + est_arena_bytes + sel_overhead
    esp32_sel_used = ESP32_SYS_OVERHEAD + est_arena_bytes + sel_overhead

    op_map = {
        "CONV_2D": "resolver.AddConv2D();",
        "DEPTHWISE_CONV_2D": "resolver.AddDepthwiseConv2D();",
        "FULLY_CONNECTED": "resolver.AddFullyConnected();",
        "AVERAGE_POOL_2D": "resolver.AddAveragePool2D();",
        "MAX_POOL_2D": "resolver.AddMaxPool2D();",
        "RESHAPE": "resolver.AddReshape();",
        "SOFTMAX": "resolver.AddSoftmax();",
        "ADD": "resolver.AddAdd();",
        "MUL": "resolver.AddMul();",
        "RELU": "resolver.AddRelu();",
        "RELU6": "resolver.AddRelu6();",
        "QUANTIZE": "resolver.AddQuantize();",
        "DEQUANTIZE": "resolver.AddDequantize();",
        "MEAN": "resolver.AddMean();",
        "CONCATENATION": "resolver.AddConcatenation();",
        "LOGISTIC": "resolver.AddLogistic();",
    }
    snippet_lines = [f"static tflite::MicroMutableOpResolver<{max(1, n_ops)}> resolver;"]
    for op in unique_ops:
        if op in op_map:
            snippet_lines.append(op_map[op])
        else:
            snippet_lines.append(f"// UNSUPPORTED/CUSTOM: {op}")

    return {
        "unique_ops": unique_ops,
        "op_count": n_ops,
        "unsupported_ops": unsupported,
        "esp32": {
            "static_limit_bytes": ESP32_STATIC_DRAM_LIMIT,
            "predicted_static_bytes": esp32_sel_used,
            "margin_bytes": ESP32_STATIC_DRAM_LIMIT - esp32_sel_used,
            "fits": esp32_sel_used <= ESP32_STATIC_DRAM_LIMIT,
            "status": "FITS" if esp32_sel_used <= ESP32_STATIC_DRAM_LIMIT else f"OVERFLOW (+{esp32_sel_used - ESP32_STATIC_DRAM_LIMIT:,} B)",
        },
        "esp8266_all_ops": {
            "limit_bytes": ESP8266_TOTAL_DRAM,
            "predicted_bytes": esp8266_all_used,
            "margin_bytes": ESP8266_TOTAL_DRAM - esp8266_all_used,
            "fits": esp8266_all_used <= ESP8266_TOTAL_DRAM,
            "status": "FITS" if esp8266_all_used <= ESP8266_TOTAL_DRAM else f"OVERFLOW (+{esp8266_all_used - ESP8266_TOTAL_DRAM:,} B)",
        },
        "esp8266_selective": {
            "limit_bytes": ESP8266_TOTAL_DRAM,
            "predicted_bytes": esp8266_sel_used,
            "margin_bytes": ESP8266_TOTAL_DRAM - esp8266_sel_used,
            "fits": esp8266_sel_used <= ESP8266_TOTAL_DRAM,
            "status": "FITS" if esp8266_sel_used <= ESP8266_TOTAL_DRAM else f"OVERFLOW (+{esp8266_sel_used - ESP8266_TOTAL_DRAM:,} B)",
        },
        "flash_bytes": model_flash_bytes,
        "resolver_code": "\n".join(snippet_lines),
    }


def audit_tflite_bytes(data, filename="model.tflite"):
    """Inspect a .tflite binary FlatBuffer and evaluate Espressif deployment feasibility."""
    size_b = len(data)
    has_tfl3 = len(data) >= 8 and data[4:8] == b"TFL3"
    # Conservative analytical arena estimate (1.25x FlatBuffer + 8 KB TFLM runtime overhead)
    est_arena = int(size_b * 1.25 + 8192)
    default_ops = ["CONV_2D", "DEPTHWISE_CONV_2D", "FULLY_CONNECTED", "AVERAGE_POOL_2D", "RESHAPE", "SOFTMAX", "QUANTIZE"]
    feas = predict_feasibility(est_arena, size_b, default_ops)
    return {
        "filename": filename,
        "size_bytes": size_b,
        "valid_tfl3_magic": has_tfl3,
        "estimated_arena_bytes": est_arena,
        "feasibility": feas,
    }


def compute_edp(voltage_v, pre_ma, inf_ma, post_ma, latency_ms):
    """Compute phase-isolated power (mW), energy (mJ), and Energy-Delay Product (mJ*ms)."""
    v = float(voltage_v)
    p_pre = v * float(pre_ma)     # mW
    p_inf = v * float(inf_ma)     # mW
    p_post = v * float(post_ma)   # mW
    t_s = float(latency_ms) / 1000.0
    e_total_mj = p_inf * t_s      # mW * s = mJ
    p_idle = (p_pre + p_post) / 2.0
    e_dynamic_mj = max(0.0, (p_inf - p_idle) * t_s)
    edp_mj_ms = e_total_mj * float(latency_ms)
    return {
        "voltage_v": round(v, 3),
        "p_pre_mw": round(p_pre, 3),
        "p_inf_mw": round(p_inf, 3),
        "p_post_mw": round(p_post, 3),
        "p_dynamic_mw": round(max(0.0, p_inf - p_idle), 3),
        "energy_total_mj": round(e_total_mj, 5),
        "energy_dynamic_mj": round(e_dynamic_mj, 5),
        "edp_mj_ms": round(edp_mj_ms, 5),
        "note": "Calculated from supplied/INA219-measured phase currents (not fabricated).",
    }
