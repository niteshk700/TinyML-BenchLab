"""Statistical analysis engine using NumPy and SciPy (raw observations preserved)."""
import numpy as np
from scipy import stats as sp_stats


def compute_trial_stats(inf_us_list):
    """Compute rigorous latency/throughput stats and IQR outlier flags without dropping data."""
    if not inf_us_list:
        return {}, []

    arr = np.array(inf_us_list, dtype=np.float64) / 1000.0  # convert microseconds -> milliseconds
    n = len(arr)
    mean = float(np.mean(arr))
    median = float(np.median(arr))
    mn = float(np.min(arr))
    mx = float(np.max(arr))
    std = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    var = float(np.var(arr, ddof=1)) if n > 1 else 0.0
    p95 = float(np.percentile(arr, 95))
    p99 = float(np.percentile(arr, 99))
    ips = float(1000.0 / mean) if mean > 0 else 0.0

    # 95% t-interval for mean
    if n > 1 and std > 0:
        se = std / np.sqrt(n)
        t_crit = float(sp_stats.t.ppf(0.975, df=n - 1))
        ci_low, ci_high = mean - t_crit * se, mean + t_crit * se
    else:
        ci_low, ci_high = mean, mean

    # Tukey IQR outlier detection (flagged only; raw data preserved!)
    q1, q3 = float(np.percentile(arr, 25)), float(np.percentile(arr, 75))
    iqr = q3 - q1
    if iqr > 0:
        lo_f, hi_f = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        flags = [bool(v < lo_f or v > hi_f) for v in arr]
    else:
        flags = [False] * n

    summary = {
        "completed_trials": n,
        "mean_latency_ms": round(mean, 4),
        "median_latency_ms": round(median, 4),
        "min_latency_ms": round(mn, 4),
        "max_latency_ms": round(mx, 4),
        "std_latency_ms": round(std, 4),
        "var_latency_ms": round(var, 6),
        "p95_latency_ms": round(p95, 4),
        "p99_latency_ms": round(p99, 4),
        "ci95_low_ms": round(float(ci_low), 4),
        "ci95_high_ms": round(float(ci_high), 4),
        "outlier_count": int(sum(flags)),
        "throughput_ips": round(ips, 2),
    }
    return summary, flags
