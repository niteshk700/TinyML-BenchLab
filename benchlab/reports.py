"""Academic report & data exporters: PDF (ReportLab), Excel (openpyxl), CSV, JSON, Markdown."""
import csv
import io
import json
import os
from datetime import datetime

from .config import APP_NAME, APP_VERSION


def export_csv_bytes(experiments):
    buf = io.StringIO()
    fields = [
        "exp_id", "exp_name", "created_at", "researcher", "project",
        "device_port", "board_name", "mcu", "cpu_mhz", "firmware_model",
        "dataset_name", "dataset_size_mb", "dataset_sha256",
        "requested_trials", "completed_trials", "mean_latency_ms", "median_latency_ms",
        "min_latency_ms", "max_latency_ms", "std_latency_ms", "p95_latency_ms", "p99_latency_ms",
        "ci95_low_ms", "ci95_high_ms", "outlier_count", "throughput_ips",
        "arena_used_bytes", "free_heap_before", "free_heap_after", "max_free_block",
        "model_flash_bytes", "status",
    ]
    w = csv.DictWriter(buf, fieldnames=fields)
    w.writeheader()
    for e in experiments:
        w.writerow({k: e.get(k, "") for k in fields})
    return buf.getvalue().encode("utf-8")


def export_markdown_bytes(experiments):
    lines = [
        f"# {APP_NAME} — Experimental Benchmark Records",
        f"_Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Version: {APP_VERSION}_",
        "",
        "| Exp ID | Date | Board | Model | CPU (MHz) | Dataset | Trials | Mean Lat (ms) | P95 (ms) | IPS | Arena (B) | Heap (B) | Flash (B) | Status |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for e in experiments:
        lines.append(
            f"| {e.get('exp_id','')} | {e.get('created_at','')} | {e.get('board_name','')} "
            f"| {e.get('firmware_model','')} | {e.get('cpu_mhz','')} | {e.get('dataset_name','')} "
            f"| {e.get('completed_trials','')} | {e.get('mean_latency_ms','')} | {e.get('p95_latency_ms','')} "
            f"| {e.get('throughput_ips','')} | {e.get('arena_used_bytes','')} | {e.get('free_heap_after','')} "
            f"| {e.get('model_flash_bytes','')} | {e.get('status','')} |"
        )
    return "\n".join(lines).encode("utf-8")


def export_xlsx_bytes(experiments):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "Experiments"
    headers = [
        "Exp ID", "Date", "Board", "Port", "MCU", "CPU (MHz)", "Model",
        "Dataset", "SHA-256", "Trials", "Mean (ms)", "Median (ms)", "SD (ms)",
        "P95 (ms)", "P99 (ms)", "95% CI Low", "95% CI High", "Outliers",
        "IPS", "Arena (B)", "Heap After (B)", "Flash (B)", "Status",
    ]
    ws.append(headers)
    fill = PatternFill(start_color="1E3A5F", end_color="1E3A5F", fill_type="solid")
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = fill
    for e in experiments:
        ws.append([
            e.get("exp_id"), e.get("created_at"), e.get("board_name"), e.get("device_port"),
            e.get("mcu"), e.get("cpu_mhz"), e.get("firmware_model"),
            e.get("dataset_name"), e.get("dataset_sha256"), e.get("completed_trials"),
            e.get("mean_latency_ms"), e.get("median_latency_ms"), e.get("std_latency_ms"),
            e.get("p95_latency_ms"), e.get("p99_latency_ms"), e.get("ci95_low_ms"),
            e.get("ci95_high_ms"), e.get("outlier_count"), e.get("throughput_ips"),
            e.get("arena_used_bytes"), e.get("free_heap_after"), e.get("model_flash_bytes"),
            e.get("status"),
        ])
    bio = io.BytesIO()
    wb.save(bio)
    return bio.getvalue()


def generate_pdf_bytes(experiments, single_exp=None):
    """Generate a formal academic PDF research report using ReportLab."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    bio = io.BytesIO()
    doc = SimpleDocTemplate(
        bio, pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm, topMargin=20*mm, bottomMargin=20*mm,
        title=f"{APP_NAME} Research Report",
    )
    styles = getSampleStyleSheet()
    navy = colors.HexColor("#1E3A5F")
    light = colors.HexColor("#F1F5F9")
    border = colors.HexColor("#CBD5E1")

    h1 = ParagraphStyle("H1", parent=styles["Title"], textColor=navy, fontSize=18, spaceAfter=6, alignment=0)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], textColor=navy, fontSize=12, spaceBefore=14, spaceAfter=5)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=9.5, leading=13, spaceAfter=5)

    story = []
    story.append(Paragraph(f"{APP_NAME} — Experimental Benchmark Report", h1))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} &nbsp;|&nbsp; Version: {APP_VERSION} "
        f"&nbsp;|&nbsp; Experiments Included: {1 if single_exp else len(experiments)}", body
    ))
    story.append(Spacer(1, 8))

    target_list = [single_exp] if single_exp else experiments
    if not target_list:
        story.append(Paragraph("No recorded experiments available for reporting.", body))
    else:
        # Summary Table (widened columns so Exp ID & Model never clip)
        story.append(Paragraph("1. Experiment Summary", h2))
        tbl_data = [["Exp ID", "Board / Port", "Model", "Trials", "Mean (ms)", "P95 (ms)", "IPS", "Arena (B)", "Heap (B)"]]
        for e in target_list:
            tbl_data.append([
                Paragraph(str(e.get("exp_id", "")), ParagraphStyle("Cell", fontSize=6.8, leading=8)),
                Paragraph(f"{e.get('mcu','')} ({str(e.get('device_port',''))[-10:]})", ParagraphStyle("Cell2", fontSize=6.8, leading=8)),
                Paragraph(str(e.get("firmware_model", "")), ParagraphStyle("Cell3", fontSize=6.8, leading=8)),
                str(e.get("completed_trials", "")),
                f"{e.get('mean_latency_ms', 0):.3f}" if e.get("mean_latency_ms") is not None else "-",
                f"{e.get('p95_latency_ms', 0):.3f}" if e.get("p95_latency_ms") is not None else "-",
                f"{e.get('throughput_ips', 0):.2f}" if e.get("throughput_ips") is not None else "-",
                str(e.get("arena_used_bytes", "-")),
                str(e.get("free_heap_after", "-")),
            ])
        t = Table(tbl_data, repeatRows=1, colWidths=[30*mm, 26*mm, 34*mm, 11*mm, 15*mm, 14*mm, 14*mm, 13*mm, 13*mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), navy),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, light]),
            ("GRID", (0, 0), (-1, -1), 0.4, border),
            ("ALIGN", (3, 1), (-1, -1), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t)

        # Detailed statistics & provenance for single_exp or latest experiment
        detail = single_exp or target_list[0]
        story.append(Paragraph(f"2. Detailed Statistical Analysis — {detail.get('exp_id','')}", h2))
        det_rows = [
            ["Field", "Value", "Field", "Value"],
            ["Researcher", detail.get("researcher", "-"), "CPU Frequency", f"{detail.get('cpu_mhz','-')} MHz"],
            ["Dataset", detail.get("dataset_name", "-"), "Dataset SHA-256", str(detail.get("dataset_sha256", "-"))[:22]],
            ["Mean Latency", f"{detail.get('mean_latency_ms','-')} ms", "Median Latency", f"{detail.get('median_latency_ms','-')} ms"],
            ["Min / Max", f"{detail.get('min_latency_ms','-')} / {detail.get('max_latency_ms','-')} ms", "Std. Deviation", f"{detail.get('std_latency_ms','-')} ms"],
            ["P95 / P99", f"{detail.get('p95_latency_ms','-')} / {detail.get('p99_latency_ms','-')} ms", "95% CI", f"[{detail.get('ci95_low_ms','-')}, {detail.get('ci95_high_ms','-')}] ms"],
            ["Outliers (IQR)", str(detail.get("outlier_count", 0)), "Model Flash", f"{detail.get('model_flash_bytes','-')} B"],
            ["INA219 Power", "Not connected" if not detail.get("ina219_connected") else f"{detail.get('avg_power_mw','-')} mW", "Status", detail.get("status", "-")],
        ]
        dt = Table(det_rows, colWidths=[32*mm, 52*mm, 32*mm, 54*mm])
        dt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), navy),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (2, 1), (2, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.4, border),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, light]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(dt)

        story.append(Paragraph("3. Methodology & Reproducibility Notes", h2))
        story.append(Paragraph(
            "All latency measurements were captured directly on physical microcontroller hardware over USB serial "
            "after untimed warm-up inferences. IQR-based outliers are flagged in the raw trial dataset rather than "
            "removed so that all aggregate statistics remain independently reproducible from SQLite/CSV exports. "
            "Power metrics are reported only when a physical INA219 sensor is connected.",
            body
        ))

    def _footer(canvas, d):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawString(20*mm, 11*mm, f"{APP_NAME} v{APP_VERSION} — Reproducible TinyML Benchmark Report")
        canvas.drawRightString(A4[0]-20*mm, 11*mm, f"Page {d.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return bio.getvalue()


def export_reproducibility_bundle_bytes(experiments):
    """Build a self-contained .zip reproducibility bundle with manifest & SHA-256 checksums."""
    import hashlib
    import platform
    import zipfile
    from .config import DB_PATH, FW_ESP32_DIR

    bio = io.BytesIO()
    manifest_files = {}

    def _add(zf, arcname, data):
        zf.writestr(arcname, data)
        manifest_files[arcname] = {
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }

    with zipfile.ZipFile(bio, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        _add(zf, "experiments.csv", export_csv_bytes(experiments))
        _add(zf, "experiments.json", json.dumps(experiments, indent=2).encode("utf-8"))
        _add(zf, "report.md", export_markdown_bytes(experiments))
        _add(zf, "experiments.xlsx", export_xlsx_bytes(experiments))
        _add(zf, "research_report.pdf", generate_pdf_bytes(experiments))
        if os.path.exists(DB_PATH):
            _add(zf, "benchlab.db", open(DB_PATH, "rb").read())
        for rel in ("platformio.ini", "src/main.cpp"):
            fp = os.path.join(FW_ESP32_DIR, rel)
            if os.path.exists(fp):
                _add(zf, f"firmware_esp32/{rel}", open(fp, "rb").read())
        manifest = {
            "app": APP_NAME,
            "version": APP_VERSION,
            "generated_at": datetime.now().isoformat(),
            "platform": platform.platform(),
            "python": platform.python_version(),
            "experiment_count": len(experiments),
            "files": manifest_files,
        }
        zf.writestr("manifest.json", json.dumps(manifest, indent=2).encode("utf-8"))
    return bio.getvalue()
