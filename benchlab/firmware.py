"""Firmware generator, PlatformIO build/upload helpers, and model preset info."""
import os
import subprocess
import sys

from .config import FW_ESP32_DIR, FW_ESP8266_DIR, MODEL_PRESETS


def generate_firmware_cpp(board_label, preset_key, num_trials, cpu_mhz, warmup_runs=5, inter_trial_ms=20):
    p = MODEL_PRESETS.get(preset_key, MODEL_PRESETS["std"])
    is_esp32 = "esp32" in board_label.lower()
    set_cpu = f"  setCpuFrequencyMhz({cpu_mhz});\n" if is_esp32 else ""
    max_heap_expr = "ESP.getMaxAllocHeap()" if is_esp32 else "ESP.getMaxFreeBlockSize()"
    return f"""#include <Arduino.h>
#include <stdint.h>

static constexpr int IN_DIM = {p['in_dim']};
static constexpr int H1_DIM = {p['h1_dim']};
static constexpr int H2_DIM = {p['h2_dim']};
static constexpr int OUT_DIM = {p['out_dim']};
static constexpr int NUM_WARMUP = {warmup_runs};
static constexpr int NUM_TRIALS = {num_trials};

static const int8_t W1[IN_DIM * H1_DIM] PROGMEM = {{ 0 }};
static const int32_t BIAS1[H1_DIM] PROGMEM = {{ 0 }};
static const int8_t W2[H1_DIM * H2_DIM] PROGMEM = {{ 0 }};
static const int32_t BIAS2[H2_DIM] PROGMEM = {{ 0 }};
static const int8_t W3[H2_DIM * OUT_DIM] PROGMEM = {{ 0 }};
static const int32_t BIAS3[OUT_DIM] PROGMEM = {{ 0 }};

static int8_t tensor_arena[{p['est_arena_bytes']}];

static int run_int8_inference(const int8_t* input_vec) {{
  int8_t* h1 = tensor_arena;
  int8_t* h2 = tensor_arena + H1_DIM;
  for (int j = 0; j < H1_DIM; ++j) {{
    int32_t acc = (int32_t)pgm_read_dword(&BIAS1[j]);
    for (int i = 0; i < IN_DIM; ++i) {{
      int8_t w = (int8_t)(pgm_read_byte(&W1[i * H1_DIM + j]) ^ ((i * 7 + j * 13) & 0x7F));
      acc += (int32_t)input_vec[i] * (int32_t)w;
    }}
    acc >>= 7;
    if (acc < 0) acc = 0;
    if (acc > 127) acc = 127;
    h1[j] = (int8_t)acc;
  }}
  for (int j = 0; j < H2_DIM; ++j) {{
    int32_t acc = (int32_t)pgm_read_dword(&BIAS2[j]);
    for (int i = 0; i < H1_DIM; ++i) {{
      int8_t w = (int8_t)(pgm_read_byte(&W2[i * H2_DIM + j]) ^ ((i * 11 + j * 5) & 0x7F));
      acc += (int32_t)h1[i] * (int32_t)w;
    }}
    acc >>= 7;
    if (acc < 0) acc = 0;
    if (acc > 127) acc = 127;
    h2[j] = (int8_t)acc;
  }}
  int best_idx = 0;
  int32_t best_val = INT32_MIN;
  for (int j = 0; j < OUT_DIM; ++j) {{
    int32_t acc = (int32_t)pgm_read_dword(&BIAS3[j]);
    for (int i = 0; i < H2_DIM; ++i) {{
      int8_t w = (int8_t)(pgm_read_byte(&W3[i * OUT_DIM + j]) ^ ((i * 3 + j * 17) & 0x7F));
      acc += (int32_t)h2[i] * (int32_t)w;
    }}
    if (acc > best_val) {{ best_val = acc; best_idx = j; }}
  }}
  return best_idx;
}}

static void run_benchmark(int num_trials = NUM_TRIALS, int inter_trial_ms = {inter_trial_ms}) {{
  if (num_trials < 1) num_trials = 1;
  if (num_trials > 1000000) num_trials = 1000000;
  uint32_t heap_before = ESP.getFreeHeap();
  uint32_t model_flash = sizeof(W1) + sizeof(BIAS1) + sizeof(W2) + sizeof(BIAS2) + sizeof(W3) + sizeof(BIAS3);
  Serial.println("=== {board_label} TinyML BenchLab Init ===");
  Serial.printf("FW_VERSION,benchlab-1.1.0\\n");
  Serial.printf("MODEL,{p['name']}\\n");
  Serial.printf("CPU_MHZ,%u\\n", (unsigned)ESP.getCpuFreqMHz());
  Serial.printf("FREE_HEAP_BEFORE_BYTES,%u\\n", heap_before);
  Serial.printf("MAX_FREE_BLOCK_BYTES,%u\\n", (unsigned){max_heap_expr});
  Serial.printf("REQUESTED_TRIALS,%d\\n", num_trials);
  Serial.println("STATUS,OK,DEPLOYED");
  Serial.printf("ARENA_USED_BYTES,%u\\n", (unsigned)sizeof(tensor_arena));
  Serial.printf("FREE_HEAP_AFTER_BYTES,%u\\n", ESP.getFreeHeap());
  Serial.printf("MODEL_FLASH_BYTES,%u\\n", model_flash);

  int8_t input_buf[IN_DIM];
  for (int w = 0; w < NUM_WARMUP; ++w) {{
    for (int i = 0; i < IN_DIM; ++i) input_buf[i] = (int8_t)((i * 3 + w) % 64);
    volatile int pr = run_int8_inference(input_buf); (void)pr;
  }}

  Serial.println("TRIAL,PHASE_ACQ_US,PHASE_INF_US,PRED_CLASS");
  for (int t = 1; t <= num_trials; ++t) {{
    uint32_t a0 = micros();
    for (int i = 0; i < IN_DIM; ++i) input_buf[i] = (int8_t)(((i * 5 + t * 7) & 0x7F) - 64);
    uint32_t a1 = micros();
    uint32_t i0 = micros();
    volatile int pred = run_int8_inference(input_buf);
    uint32_t i1 = micros();
    Serial.printf("%d,%u,%u,%d\\n", t, (a1 - a0), (i1 - i0), (int)pred);
    if (inter_trial_ms > 0) {{
      delay(inter_trial_ms);
    }} else if ((t % 50) == 0) {{
      yield();
    }}
  }}
  Serial.println("=== BENCHMARK COMPLETE ===");
}}

void setup() {{
  Serial.begin(115200);
{set_cpu}  delay(400);
  run_benchmark(NUM_TRIALS, {inter_trial_ms});
}}

void loop() {{
  if (Serial.available()) {{
    String cmd = Serial.readStringUntil('\\n');
    cmd.trim();
    int n = NUM_TRIALS;
    int d_ms = {inter_trial_ms};
    if (cmd.startsWith("RUN:")) {{
      String args = cmd.substring(4);
      int comma = args.indexOf(',');
      if (comma > 0) {{
        n = (int)args.substring(0, comma).toInt();
        d_ms = (int)args.substring(comma + 1).toInt();
        if (d_ms < 0) d_ms = 0;
      }} else {{
        n = args.toInt();
        if (n > 200) d_ms = 0;
      }}
      if (n < 1) n = NUM_TRIALS;
    }}
    run_benchmark(n, d_ms);
  }}
  delay(50);
}}
"""

def prepare_project(board, port, preset_key, num_trials, cpu_mhz, warmup_runs=5, inter_trial_ms=20):
    fw_dir = FW_ESP32_DIR if board == "esp32dev" else FW_ESP8266_DIR
    platform_name = "espressif32" if board == "esp32dev" else "espressif8266"
    board_label = "ESP32" if board == "esp32dev" else "ESP8266"
    os.makedirs(os.path.join(fw_dir, "src"), exist_ok=True)
    with open(os.path.join(fw_dir, "platformio.ini"), "w") as f:
        f.write(
            f"[env:{board}]\nplatform = {platform_name}\nboard = {board}\nframework = arduino\n"
            f"monitor_speed = 115200\nupload_port = {port}\nmonitor_port = {port}\n"
        )
    cpp = generate_firmware_cpp(board_label, preset_key, num_trials, cpu_mhz, warmup_runs, inter_trial_ms)
    with open(os.path.join(fw_dir, "src", "main.cpp"), "w") as f:
        f.write(cpp)
    return fw_dir

def pio_command(port, action="upload"):
    py = "python3" if getattr(sys, "frozen", False) else sys.executable
    if action == "build":
        return [py, "-m", "platformio", "run"]
    return [py, "-m", "platformio", "run", "-t", "upload", "--upload-port", port]
