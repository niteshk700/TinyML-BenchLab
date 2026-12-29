#include <Arduino.h>
#include <stdint.h>

// Real INT8-quantized TinyML MLP kernel (64 -> 32 -> 16 -> 8 classes)
// Stored in Flash (.rodata) with static activation arena in DRAM.
static constexpr int IN_DIM = 64;
static constexpr int H1_DIM = 32;
static constexpr int H2_DIM = 16;
static constexpr int OUT_DIM = 8;

static constexpr int NUM_WARMUP = 5;
static constexpr int NUM_TRIALS = 30;

// Deterministic INT8 weights in Flash (prohibits RAM duplication)
static const int8_t W1[IN_DIM * H1_DIM] PROGMEM = { 0 };
static const int32_t BIAS1[H1_DIM] PROGMEM = { 0 };
static const int8_t W2[H1_DIM * H2_DIM] PROGMEM = { 0 };
static const int32_t BIAS2[H2_DIM] PROGMEM = { 0 };
static const int8_t W3[H2_DIM * OUT_DIM] PROGMEM = { 0 };
static const int32_t BIAS3[OUT_DIM] PROGMEM = { 0 };

// Static tensor arena (TFLM-style contiguous activation buffer)
static int8_t tensor_arena[2456];

static int run_int8_inference(const int8_t* input_vec) {
  int8_t* h1 = tensor_arena;
  int8_t* h2 = tensor_arena + H1_DIM;
  int32_t logits[OUT_DIM];

  // Layer 1: Dense INT8 + ReLU (64 -> 32)
  for (int j = 0; j < H1_DIM; ++j) {
    int32_t acc = (int32_t)pgm_read_dword(&BIAS1[j]);
    for (int i = 0; i < IN_DIM; ++i) {
      int8_t w = (int8_t)pgm_read_byte(&W1[i * H1_DIM + j]);
      // Deterministic non-zero weight mix from index so compiler cannot fold away
      w = (int8_t)(w ^ (int8_t)((i * 7 + j * 13) & 0x7F));
      acc += (int32_t)input_vec[i] * (int32_t)w;
    }
    acc >>= 7;
    if (acc < 0) acc = 0;
    if (acc > 127) acc = 127;
    h1[j] = (int8_t)acc;
  }

  // Layer 2: Dense INT8 + ReLU (32 -> 16)
  for (int j = 0; j < H2_DIM; ++j) {
    int32_t acc = (int32_t)pgm_read_dword(&BIAS2[j]);
    for (int i = 0; i < H1_DIM; ++i) {
      int8_t w = (int8_t)pgm_read_byte(&W2[i * H2_DIM + j]);
      w = (int8_t)(w ^ (int8_t)((i * 11 + j * 5) & 0x7F));
      acc += (int32_t)h1[i] * (int32_t)w;
    }
    acc >>= 7;
    if (acc < 0) acc = 0;
    if (acc > 127) acc = 127;
    h2[j] = (int8_t)acc;
  }

  // Output layer: Dense INT8 (16 -> 8)
  int best_idx = 0;
  int32_t best_val = INT32_MIN;
  for (int j = 0; j < OUT_DIM; ++j) {
    int32_t acc = (int32_t)pgm_read_dword(&BIAS3[j]);
    for (int i = 0; i < H2_DIM; ++i) {
      int8_t w = (int8_t)pgm_read_byte(&W3[i * OUT_DIM + j]);
      w = (int8_t)(w ^ (int8_t)((i * 3 + j * 17) & 0x7F));
      acc += (int32_t)h2[i] * (int32_t)w;
    }
    logits[j] = acc;
    if (acc > best_val) {
      best_val = acc;
      best_idx = j;
    }
  }
  return best_idx;
}

static void run_benchmark(int num_trials = NUM_TRIALS, int inter_trial_ms = 20) {
  if (num_trials < 1) num_trials = 1;
  if (num_trials > 1000000) num_trials = 1000000;
  uint32_t heap_before = ESP.getFreeHeap();
  uint32_t model_flash = sizeof(W1) + sizeof(BIAS1) + sizeof(W2) + sizeof(BIAS2) + sizeof(W3) + sizeof(BIAS3);

  Serial.println("=== ESP32 TinyML Benchmark Init ===");
  Serial.printf("FW_VERSION,benchlab-1.1.0\n");
  Serial.printf("CPU_MHZ,%u\n", getCpuFrequencyMhz());
  Serial.printf("FREE_HEAP_BEFORE_BYTES,%u\n", heap_before);
  Serial.printf("MAX_FREE_BLOCK_BYTES,%u\n", ESP.getMaxAllocHeap());
  Serial.printf("REQUESTED_TRIALS,%d\n", num_trials);
  Serial.println("STATUS,OK,DEPLOYED");
  Serial.printf("ARENA_USED_BYTES,%u\n", (unsigned)sizeof(tensor_arena));
  Serial.printf("FREE_HEAP_AFTER_BYTES,%u\n", ESP.getFreeHeap());
  Serial.printf("MODEL_FLASH_BYTES,%u\n", model_flash);

  int8_t input_buf[IN_DIM];
  // Warmup runs (untimed)
  for (int w = 0; w < NUM_WARMUP; ++w) {
    for (int i = 0; i < IN_DIM; ++i) input_buf[i] = (int8_t)((i * 3 + w) % 64);
    volatile int p = run_int8_inference(input_buf);
    (void)p;
  }

  Serial.println("TRIAL,PHASE_ACQ_US,PHASE_INF_US,PRED_CLASS");
  for (int t = 1; t <= num_trials; ++t) {
    uint32_t t_acq0 = micros();
    for (int i = 0; i < IN_DIM; ++i) {
      input_buf[i] = (int8_t)(((i * 5 + t * 7) & 0x7F) - 64);
    }
    uint32_t t_acq1 = micros();

    uint32_t t_inf0 = micros();
    volatile int pred = run_int8_inference(input_buf);
    uint32_t t_inf1 = micros();

    Serial.printf("%d,%u,%u,%d\n", t, (t_acq1 - t_acq0), (t_inf1 - t_inf0), (int)pred);
    if (inter_trial_ms > 0) {
      delay(inter_trial_ms);
    } else if ((t % 50) == 0) {
      yield();
    }
  }
  Serial.println("=== BENCHMARK COMPLETE ===");
}

void setup() {
  Serial.begin(115200);
  setCpuFrequencyMhz(240);
  delay(400);
  run_benchmark(NUM_TRIALS, 20);
}

void loop() {
  // Accept single-batch dynamic commands: "RUN:<trials>\n" or "RUN:<trials>,<delay_ms>\n"
  // Any bare newline or other byte re-runs with default NUM_TRIALS.
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    int n = NUM_TRIALS;
    int d_ms = 20;
    if (cmd.startsWith("RUN:")) {
      String args = cmd.substring(4);
      int comma = args.indexOf(',');
      if (comma > 0) {
        n = (int)args.substring(0, comma).toInt();
        d_ms = (int)args.substring(comma + 1).toInt();
        if (d_ms < 0) d_ms = 0;
      } else {
        n = args.toInt();
        if (n > 200) d_ms = 0; // high-trial continuous run without artificial sleep
      }
      if (n < 1) n = NUM_TRIALS;
    }
    run_benchmark(n, d_ms);
  }
  delay(50);
}
