# -*- coding: utf-8 -*-
"""
fetch_aqi.py  –  Lấy dữ liệu AQI thực tế từ AQICN API
Lưu kết quả vào live_data.json → giao diện air_quality_app.py tự cập nhật
"""
import requests, json, os
from datetime import datetime

# ─── CONFIG ───────────────────────────────────────────────────────────────────
from backend.config import API_KEY
API_URL   = f"https://api.waqi.info/feed/hanoi/?token={API_KEY}"
SAVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "live_data.json")

# ─── HÀM LẤY GIÁ TRỊ AN TOÀN ─────────────────────────────────────────────────
def get(iaqi, p):
    return iaqi.get(p, {}).get("v", 0)

# ─── GỌI API ──────────────────────────────────────────────────────────────────
print("🔄 Đang lấy dữ liệu từ AQICN API...")

try:
    response = requests.get(API_URL, timeout=10)
    data     = response.json()
except Exception as e:
    print(f"❌ Lỗi kết nối: {e}")
    exit(1)

if data.get("status") != "ok":
    print("❌ Lỗi API:", data)
    exit(1)

info    = data["data"]
iaqi    = info.get("iaqi", {})
time_s  = info["time"]["s"]   # "2026-03-30 10:00:00"
aqi_val = info["aqi"]

# ─── IN RA CONSOLE ────────────────────────────────────────────────────────────
print()
print("=" * 38)
print("   DỮ LIỆU KHÔNG KHÍ HÀ NỘI – THỰC TẾ")
print("=" * 38)
print(f"  Thời gian           : {time_s}")
print(f"  AQI                 : {aqi_val}")
print(f"  PM2.5               : {get(iaqi,'pm25')} µg/m³")
print(f"  PM10                : {get(iaqi,'pm10')} µg/m³")
print(f"  CO                  : {get(iaqi,'co')}  ppb")
print(f"  NO2                 : {get(iaqi,'no2')} ppb")
print(f"  SO2                 : {get(iaqi,'so2')} ppb")
print(f"  Chất ô nhiễm chính  : {info.get('dominentpol','N/A')}")
print("=" * 38)

# ─── LƯU VÀO live_data.json (giao diện sẽ tự đọc) ────────────────────────────
result = {
    "fetched_at" : datetime.now().isoformat(),   # thời điểm chạy script
    "time"       : time_s,                        # thời gian đo thực tế
    "aqi"        : int(aqi_val),
    "pm25"       : round(float(get(iaqi,"pm25")), 1),
    "pm10"       : round(float(get(iaqi,"pm10")), 1),
    "co"         : round(float(get(iaqi,"co")),   1),
    "no2"        : round(float(get(iaqi,"no2")),  1),
    "so2"        : round(float(get(iaqi,"so2")),  1),
    "dominant"   : info.get("dominentpol","N/A"),
}

with open(SAVE_PATH, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"\n✅ Đã lưu vào: {SAVE_PATH}")
print("   → Giao diện sẽ tự cập nhật trong vòng 10 giây!\n")
