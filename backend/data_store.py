# -*- coding: utf-8 -*-
"""
data_store.py – Dữ liệu lịch sử 30 ngày (dự báo / ghi nhận).
"""

import os
import glob
import pandas as pd
from datetime import datetime, timedelta
from backend.config import DATA_DIR

def load_historical_data():
    """
    Tạo danh sách 30 ngày tương lai để hiển thị trên UI.
    """
    try:
        # Ưu tiên lấy ngày bắt đầu từ file dudoan1.csv của người dùng
        # DATA_DIR thường là c:\Users\pmp18\OneDrive\Desktop\GiaoDien\data
        dudoan_csv = os.path.join(DATA_DIR, "dudoan1.csv")
        base_date = datetime.now()
        
        if os.path.exists(dudoan_csv):
            try:
                df_dd = pd.read_csv(dudoan_csv)
                # Đọc ngày từ dòng cuối cùng, cột đầu tiên
                last_d_str = str(df_dd.iloc[-1, 0])
                base_date = pd.to_datetime(last_d_str)
                print(f"[DataStore] Bat dau danh sach tu sau ngay: {base_date.strftime('%d/%m/%Y')}")
            except Exception as e:
                print(f"[DataStore] Loi doc ngay tu dudoan1.csv: {e}")
        
        history = []
        # Bắt đầu từ ngày sau base_date
        for i in range(30):
            future_dt = base_date + timedelta(days=i+1)
            history.append({
                "date": future_dt.strftime("%d-%b"),
                "CO": "...", "NO2": "...", "SO2": "...", "PM25": "...", "PM10": "...", "AQI": "...",
                "is_forecast": True
            })
                
        return history
    except Exception as e:
        print(f"Loi khi tao khung du bao: {e}")
        return [{"date": "No Data", "AQI": 0, "is_forecast": True}] * 30

from backend.aqi_calculator import calculate_nowcast, aqi_pm25, aqi_pm10, aqi_co

def get_last_hour_avg():
    """
    Tính AQI bằng công thức Nowcast từ dữ liệu 1 giờ qua (12 mẫu, mỗi mẫu cách nhau 5 phút).
    """
    try:
        now = datetime.now()
        start_time = now - timedelta(hours=1)
        
        files_to_check = []
        files_to_check.append(os.path.join(DATA_DIR, f"air_aqi_{now.strftime('%Y%m%d')}.csv"))
        if now.day != start_time.day:
            files_to_check.append(os.path.join(DATA_DIR, f"air_aqi_{start_time.strftime('%Y%m%d')}.csv"))
            
        all_dfs = []
        for filename in files_to_check:
            if os.path.exists(filename):
                try:
                    df = pd.read_csv(filename)
                    df['Time'] = pd.to_datetime(df['Time'])
                    all_dfs.append(df)
                except: continue
        
        if not all_dfs: return "---"
            
        combined_df = pd.concat(all_dfs).sort_values('Time', ascending=False)
        if combined_df.empty: return "---"
            
        # Lấy 12 mẫu cách nhau 5 phút (nếu có thể)
        # Vì dữ liệu ghi 1 phút/lần, ta lấy các dòng ở phút :00, :05, :10... hoặc đơn giản là bước nhảy 5
        # Ở đây ta lấy mẫu mới nhất, rồi lùi dần mỗi 5 dòng (vì 1 dòng = 1 phút)
        samples_df = combined_df.iloc[::5].head(12)
        
        if len(samples_df) < 2: return "---"
        
        pm25_list = samples_df['PM25'].tolist()
        pm10_list = samples_df['PM10'].tolist()
        co_avg = samples_df['CO'].mean()
        
        # Nowcast (c1 là mới nhất, list đã sort ascending=False nên samples_df[0] là c1)
        aqi_25 = aqi_pm25(pm25_list)
        aqi_10 = aqi_pm10(pm10_list)
        aqi_c = aqi_co(co_avg)
        
        res = int(max(aqi_25, aqi_10, aqi_c) + 0.5)
        return res
    except Exception as e:
        print(f"Error calculating last hour Nowcast: {e}")
        return "---"


# Khởi tạo DATA
DATA = load_historical_data()
