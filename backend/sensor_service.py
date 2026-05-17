# -*- coding: utf-8 -*-
"""
sensor_service.py – Dịch vụ chạy nền đọc dữ liệu từ Arduino.
"""

import serial
import time
import csv
import json
import os
import threading
from collections import deque
from datetime import datetime

from backend.config import SERIAL_PORT, BAUD_RATE, SENSOR_DATA_JSON, DATA_DIR
from backend.aqi_calculator import aqi_pm25, aqi_pm10, aqi_co


class SensorService(threading.Thread):
    def __init__(self):
        super().__init__()
        self.daemon = True
        self.running = False
        # Buffer chứa 720 mẫu (1 giờ với chu kỳ 5s)
        self.buffer = deque(maxlen=720)
        self.sample_count = 0

    def parse_line(self, line):
        """
        Arduino: pm2_5, pm10, co_f, rainAnalog, rainDigital, temp, hum
        """
        try:
            parts = line.split(",")
            if len(parts) < 7:
                return None
            return {
                "PM25": float(parts[0]),
                "PM10": float(parts[1]),
                "CO": float(parts[2]),
                "RainA": float(parts[3]),
                "RainD": float(parts[4]),
                "Temp": float(parts[5]),
                "Hum": float(parts[6]),
            }
        except Exception as e:
            print(f"[SensorService] Parse error: {e}")
            return None

    def run(self):
        self.running = True
        print(f"[SensorService] Dang mo cong {SERIAL_PORT}...")

        ser = None
        f = None
        writer = None
        last_date = None

        try:
            ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
            time.sleep(2)

            while self.running:
                line = ser.readline().decode("utf-8").strip()
                if not line:
                    continue

                parsed = self.parse_line(line)
                if not parsed:
                    continue

                # Thêm vào buffer
                self.buffer.append(parsed)
                self.sample_count += 1

                # Chỉ xử lý và ghi dữ liệu sau mỗi 12 mẫu (khoảng 1 phút)
                if self.sample_count >= 12:
                    self.sample_count = 0
                    self.process_minute_data(ser, last_date)

        except Exception as e:
            print(f"[SensorService] Loi: {e}")
        finally:
            self.running = False
            if ser:
                ser.close()

    def process_minute_data(self, ser, last_date):
        # Lấy 12 mẫu gần nhất
        last_12 = list(self.buffer)[-12:]
        if not last_12:
            return

        now_dt = datetime.now()
        curr_date = now_dt.strftime("%Y%m%d")
        now_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")

        # Tính trung bình các thông số môi trường
        avg_temp = sum(d["Temp"] for d in last_12) / len(last_12)
        avg_hum = sum(d["Hum"] for d in last_12) / len(last_12)
        avg_co = sum(d["CO"] for d in last_12) / len(last_12)
        avg_rain_a = sum(d["RainA"] for d in last_12) / len(last_12)
        min_rain_d = min(d["RainD"] for d in last_12)

        # Tính Nowcast cho PM2.5 và PM10
        pm25_samples = [d["PM25"] for d in reversed(last_12)] # c1 là mới nhất
        pm10_samples = [d["PM10"] for d in reversed(last_12)]

        aqi_pm25_val = round(aqi_pm25(pm25_samples), 1)
        aqi_pm10_val = round(aqi_pm10(pm10_samples), 1)
        aqi_co_val = round(aqi_co(avg_co), 1)

        aqi_total = max(aqi_pm25_val, aqi_pm10_val, aqi_co_val)

        # Lưu CSV
        filename = os.path.join(DATA_DIR, f"air_aqi_{curr_date}.csv")
        file_exists = os.path.exists(filename)
        
        with open(filename, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if not file_exists or os.path.getsize(filename) == 0:
                writer.writerow([
                    "Time", "PM25", "PM10", "CO", "Temp", "Hum", "RainA", "RainD",
                    "AQI_PM25", "AQI_PM10", "AQI_CO", "AQI_Total"
                ])
            writer.writerow([
                now_str, 
                round(pm25_samples[0], 2), round(pm10_samples[0], 2), round(avg_co, 2),
                round(avg_temp, 1), round(avg_hum, 1), round(avg_rain_a, 0), min_rain_d,
                aqi_pm25_val, aqi_pm10_val, aqi_co_val, aqi_total
            ])

        # Cập nhật JSON để UI đọc
        data = {
            "time": now_str,
            "PM25": round(pm25_samples[0], 2),
            "PM10": round(pm10_samples[0], 2),
            "CO": round(avg_co, 2),
            "Temp": round(avg_temp, 1),
            "Hum": round(avg_hum, 1),
            "RainA": round(avg_rain_a, 0),
            "RainD": min_rain_d,
            "aqi_pm25": aqi_pm25_val,
            "aqi_pm10": aqi_pm10_val,
            "aqi_co": aqi_co_val,
            "aqi_total": aqi_total,
        }
        with open(SENSOR_DATA_JSON, "w", encoding="utf-8") as jf:
            json.dump(data, jf, ensure_ascii=False)

    def stop(self):
        self.running = False

