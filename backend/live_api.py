# -*- coding: utf-8 -*-
"""
live_api.py – Gọi WAQI API để lấy dữ liệu chất lượng không khí thời gian thực.
"""
import requests
from datetime import datetime

from backend.config import API_KEY, STATION_MAP, DEFAULT_STATION


def fetch_live_data(station_slug=None):
    """Gọi WAQI API, trả về dict dữ liệu hoặc None nếu lỗi."""
    if not station_slug:
        station_slug = STATION_MAP[DEFAULT_STATION]
    try:
        url = f"https://api.waqi.info/feed/{station_slug}/?token={API_KEY}"
        print(f"DEBUG: Fetching {url}")
        resp = requests.get(url, timeout=10)
        d = resp.json()
        if d.get("status") != "ok":
            print(f"DEBUG: API Error status: {d.get('status')} - Data: {d.get('data')}")
            return None
        info = d["data"]
        iaqi = info.get("iaqi", {})

        def iaqi_val(k):
            try:
                return round(float(iaqi[k]["v"]), 1) if k in iaqi else 0.0
            except:
                return 0.0

        time_data = info.get("time", {})
        ts = time_data.get("s") or time_data.get("v") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            date = datetime.strptime(str(ts), "%Y-%m-%d %H:%M:%S").strftime("%d-%b").lstrip("0")
        except:
            date = datetime.now().strftime("%d-%b").lstrip("0")
        try:
            aqi_val = int(info.get("aqi", 0))
        except:
            aqi_val = 0

        print(f"DEBUG: Success {station_slug} - AQI: {aqi_val}")
        return {
            "date": date, "CO": iaqi_val("co"), "NO2": iaqi_val("no2"),
            "SO2": iaqi_val("so2"), "PM25": iaqi_val("pm25"), "PM10": iaqi_val("pm10"),
            "AQI": aqi_val, "live": True, "raw_time": ts,
        }
    except Exception as e:
        print(f"DEBUG: Fetch Exception: {e}")
        return None


def get_time_ago(ts_str):
    """Trả về chuỗi mô tả thời gian đã trôi qua kể từ ts_str."""
    try:
        dt = datetime.strptime(str(ts_str), "%Y-%m-%d %H:%M:%S")
        diff = datetime.now() - dt
        mins = int(diff.total_seconds() / 60)
        day_str = dt.strftime("%A")
        days_vn = {
            "Monday": "Thứ Hai", "Tuesday": "Thứ Ba", "Wednesday": "Thứ Tư",
            "Thursday": "Thứ Năm", "Friday": "Thứ Sáu", "Saturday": "Thứ Bảy",
            "Sunday": "Chủ Nhật",
        }
        vn_day = days_vn.get(day_str, day_str)
        time_str = dt.strftime("%d/%m/%Y %I:%M %p")
        if mins < 1:
            return f"Vừa cập nhật ({time_str})"
        if mins < 60:
            return f"Cập nhật {mins} phút trước ({time_str})"
        hrs = mins // 60
        return f"Cập nhật {hrs} giờ trước ({time_str})"
    except:
        return ""
