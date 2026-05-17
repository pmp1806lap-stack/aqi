# -*- coding: utf-8 -*-
"""
config.py – Hằng số cấu hình cho toàn bộ ứng dụng.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ─── Đường dẫn gốc ─────────────────────────────────────────────────────────
# BASE_DIR trỏ về thư mục GiaoDien (cha của backend/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

# ─── WAQI API ───────────────────────────────────────────────────────────────
API_KEY = os.getenv("WAQI_API_KEY")

# ─── Danh sách trạm quan trắc ──────────────────────────────────────────────
STATION_MAP = {
    "UBND Minh Khai - Bắc Từ Liêm": "@13251",
    "Hà Đông - Mỗ Lao": "A573400",
    "UNIS - Tây Hồ": "@8688",
    "Chi cục BVMT": "@13026",
}
DEFAULT_STATION = os.getenv("DEFAULT_STATION")

# ─── Đường dẫn file dữ liệu ────────────────────────────────────────────────
LIVE_DATA_JSON = os.path.join(BASE_DIR, "live_data.json")
SENSOR_DATA_JSON = os.path.join(BASE_DIR, "sensor_data.json")
FORECAST_DATA_JSON = os.path.join(BASE_DIR, "forecast_data.json")

# ─── Serial (cảm biến Arduino) ─────────────────────────────────────────────
SERIAL_PORT = os.getenv("SERIAL_PORT")
BAUD_RATE = int(os.getenv("BAUD_RATE", 9600))
