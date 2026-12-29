"""Central configuration, paths, board definitions, and model presets."""
import os
import sys

APP_NAME = "TinyML BenchLab"
APP_VERSION = "1.0.0"

BASE_DIR = (
    os.path.dirname(sys.executable)
    if getattr(sys, "frozen", False)
    else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

def _find_up(name):
    for rel in (name, f"../{name}", f"../../{name}", f"../../../{name}", f"../../../../{name}", f"../../../../../{name}"):
        cand = os.path.abspath(os.path.join(BASE_DIR, rel))
        if os.path.isdir(cand):
            return cand
    return os.path.abspath(os.path.join(BASE_DIR, name))

DATASETS_DIR = _find_up("Datasets")
FW_ESP32_DIR = _find_up("firmware_esp32")
FW_ESP8266_DIR = os.path.abspath(os.path.join(os.path.dirname(FW_ESP32_DIR), "firmware_esp8266"))
DATA_DIR = os.path.join(BASE_DIR, "records")
BACKUP_DIR = os.path.join(DATA_DIR, "backups")
DB_PATH = os.path.join(DATA_DIR, "benchlab.db")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(BACKUP_DIR, exist_ok=True)

IGNORE_PORT_KEYWORDS = (
    "bluetooth", "debug-console", "rockerz", "buds", "airpods", "headphone",
    "speaker", "jbl", "sony", "bose", "wlan-debug", "iphone", "ipad",
)

MCU_VID_PIDS = {
    0x10C4: ("ESP32 DevKit / WROOM", "ESP32", "Silicon Labs CP210x"),
    0x1A86: ("ESP8266 / ESP32 (CH340)", "ESP32/ESP8266", "QinHeng CH340/CH341"),
    0x303A: ("ESP32-S3 / C3 / C6", "ESP32-S3/C3/C6", "Espressif Native USB"),
    0x0403: ("MCU (FTDI USB-UART)", "Unknown MCU", "FTDI FT232"),
    0x2341: ("Arduino Board", "AVR/ARM", "Arduino USB"),
    0x239A: ("Adafruit Board", "ARM/ESP", "Adafruit USB"),
    0x0483: ("STM32 Board", "STM32", "ST-Link / VCP"),
    0x2E8A: ("Raspberry Pi Pico", "RP2040", "Raspberry Pi USB"),
}

MODEL_PRESETS = {
    "small": {
        "key": "small",
        "name": "Small INT8 MLP (32-16-8)",
        "architecture": "Dense MLP (ReLU)",
        "layers": 3,
        "in_dim": 32, "h1_dim": 16, "h2_dim": 8, "out_dim": 8,
        "quantization": "INT8 (Affine)",
        "est_flash_bytes": 768,
        "est_arena_bytes": 1024,
    },
    "std": {
        "key": "std",
        "name": "Standard INT8 MLP (64-32-16-8)",
        "architecture": "Dense MLP (ReLU)",
        "layers": 3,
        "in_dim": 64, "h1_dim": 32, "h2_dim": 16, "out_dim": 8,
        "quantization": "INT8 (Affine)",
        "est_flash_bytes": 2912,
        "est_arena_bytes": 2456,
    },
    "wide": {
        "key": "wide",
        "name": "Wide INT8 MLP (128-64-32-8)",
        "architecture": "Dense MLP (ReLU)",
        "layers": 3,
        "in_dim": 128, "h1_dim": 64, "h2_dim": 32, "out_dim": 8,
        "quantization": "INT8 (Affine)",
        "est_flash_bytes": 10880,
        "est_arena_bytes": 4096,
    },
}

KNOWN_ARENA_FINGERPRINTS = {
    22232: "IC_SmallCNN_INT8 (TFLM)",
    14648: "KWS_DSCNN_INT8 (TFLM)",
    12616: "KWS_MobileNetTiny_INT8 (TFLM)",
    11656: "KWS_SmallCNN_INT8 (TFLM)",
    6260:  "KWS_TinyMLP_FP32 (TFLM)",
    4096:  "Wide INT8 MLP (128-64-32-8)",
    2456:  "Standard INT8 MLP (64-32-16-8)",
    1024:  "Small INT8 MLP (32-16-8)",
}

SUPPORTED_TFLM_OPS = {
    "CONV_2D", "DEPTHWISE_CONV_2D", "FULLY_CONNECTED", "AVERAGE_POOL_2D",
    "MAX_POOL_2D", "RESHAPE", "SOFTMAX", "ADD", "MUL", "RELU", "RELU6",
    "QUANTIZE", "DEQUANTIZE", "MEAN", "CONCATENATION", "LOGISTIC",
}
