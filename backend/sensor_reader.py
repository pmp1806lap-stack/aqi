# -*- coding: utf-8 -*-
"""
sensor_reader.py – Đọc dữ liệu từ file sensor_data.json.
Dữ liệu này do script read_sensor.py (chạy độc lập) tạo ra.
"""
import json
import os
from datetime import datetime

def read_sensor_json(path):
    """
    Đọc file JSON và parse thành format row chuẩn của app.
    """
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                d = json.load(f)
            
            # Ưu tiên lấy AQI đã tính sẵn từ sensor_service
            aqi_total = float(d.get("aqi_total", 0))
                
            return {
                "date": "Cảm biến",
                "PM25": d.get("PM25", 0),
                "PM10": d.get("PM10", 0),
                "CO":   d.get("CO", 0),
                "aqi_pm25": d.get("aqi_pm25", 0),
                "aqi_pm10": d.get("aqi_pm10", 0),
                "aqi_co":   d.get("aqi_co", 0),
                "Temp": d.get("Temp", 0),
                "Hum":  d.get("Hum", 0),
                "RainA": d.get("RainA", 1024),
                "RainD": d.get("RainD", 1),
                "AQI":  aqi_total,
                "sensor": True,
                "time": d.get("time", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            }


    except Exception as e:
        print(f"DEBUG: Sensor Read Error: {e}")
        
    return None

