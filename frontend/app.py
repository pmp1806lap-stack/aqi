# -*- coding: utf-8 -*-
import os
import threading
import queue
from datetime import datetime, timedelta
import customtkinter as ctk

# Import Backend
from backend.config import STATION_MAP, DEFAULT_STATION, SENSOR_DATA_JSON
from backend.data_store import DATA, get_last_hour_avg
from backend.aqi_calculator import aqi_info, POLL_CARDS
from backend.live_api import fetch_live_data, get_time_ago
from backend.sensor_reader import read_sensor_json
from backend.sensor_service import SensorService
from backend.predictor import predictor

# Import Frontend Components
from frontend.components.header import build_header
from frontend.components.aqi_card import make_aqi_card, update_aqi_card
from frontend.components.date_list import build_date_list
from frontend.components.chart import build_chart
from frontend.components.pollutant_cards import build_pollutant_cards
from frontend.components.station_row import build_station_row
from frontend.styles import FONT_MAIN

class AirQualityApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Quan Trắc Chất Lượng Không Khí (Refactored)")
        self.geometry("1280x860")
        self.minsize(1100, 780)
        self.configure(fg_color="#ffffff")
        
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        
        # State
        self._selected_station_name = DEFAULT_STATION
        self._live_row = None
        self._sensor_row = None
        self._selected_row_idx = -1
        self._station_cache = {}
        self._sensor_file_mtime = None
        self._last_hour_aqi_val = get_last_hour_avg()
        self._last_hour_aqi_time = datetime.now().strftime("%H:%M")
        self._next_aqi_hr_update = datetime.now() + timedelta(hours=1)
        
        # Build UI
        self._header_refs = build_header(self)
        
        self._body = ctk.CTkFrame(self, fg_color="#f0f4fa", corner_radius=0)
        self._body.grid(row=1, column=0, sticky="nsew")
        self._body.columnconfigure(0, weight=3, minsize=195)   # LEFT
        self._body.columnconfigure(1, weight=27, minsize=550)  # CENTER
        self._body.columnconfigure(2, weight=1, minsize=175)   # RIGHT
        self._body.rowconfigure(0, weight=1)
        
        self._build_main_content()
        
        # Start Sensor Service in background
        self._sensor_service = SensorService()
        self._sensor_service.start()
        
        # Logic Start
        self._fetch_and_refresh()
        self._watch_sensor_file()
        self._tick()
        
        # Pre-fetch stations
        for sname in STATION_MAP:
            if sname != self._selected_station_name:
                self.after(2000, lambda s=sname: self._fetch_and_refresh(force_station=s, silent=True))
                
        # Initial View
        self.after(200, self._show_live)
        
        import queue
        self.predict_queue = queue.Queue()
        self._check_predict_queue()
        
        # Tự động chạy dự báo AI ngay khi khởi động
        self.after(1000, self._on_ai_predict_click) 
        
        # Tự động chạy dự báo AI ngay khi khởi động
        # self.after(1000, self._on_ai_predict_click)  # Đã tắt theo yêu cầu người dùng


    def _check_predict_queue(self):
        try:
            while True:
                predictions = self.predict_queue.get_nowait()
                self._apply_predictions(predictions)
        except queue.Empty:
            pass
        finally:
            self.after(500, self._check_predict_queue)

    def _build_main_content(self):
        # LEFT: Date List
        self._date_row_widgets = build_date_list(self._body, DATA, self._show_history_row, self._on_ai_predict_click)
        
        # CENTER: AQI Cards & Chart
        mid = ctk.CTkFrame(self._body, fg_color="transparent")
        mid.grid(row=0, column=1, padx=(0, 6), pady=14, sticky="nsew")
        mid.columnconfigure(0, weight=1)
        mid.rowconfigure(0, weight=0, minsize=178)
        mid.rowconfigure(1, weight=0, minsize=178)
        mid.rowconfigure(2, weight=1, minsize=115)
        
        top_card, self._top_refs = make_aqi_card(mid, title="AQI GHI NHẬN TẠI TRẠM QUAN TRẮC")
        top_card.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        
        bot_card, self._bot_refs = make_aqi_card(mid, title="AQI DỰ BÁO")
        bot_card.grid(row=1, column=0, sticky="ew", pady=(0, 5))
        
        self._chart_cv, self._chart_state, self._draw_chart_fn = build_chart(mid)
        
        # RIGHT: Station Row & Pollutants
        right = ctk.CTkFrame(self._body, fg_color="transparent")
        right.grid(row=0, column=2, padx=(0, 14), pady=14, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(2, weight=1)
        
        self._station_refs = build_station_row(
            right, STATION_MAP, 
            self._on_station_change, 
            self._show_live, 
            self._show_sensor
        )
        
        self._poll_val_lbls = build_pollutant_cards(right)

    def _fetch_and_refresh(self, force_station=None, silent=False):
        def _bg(station_name):
            slug = STATION_MAP.get(station_name)
            row = fetch_live_data(slug)
            now_str = datetime.now().strftime("%H:%M")
            
            if row:
                self._station_cache[station_name] = row
                if self._selected_station_name == station_name:
                    self._live_row = row
                    _, col = aqi_info(row["AQI"])
                    
                    def _update():
                        if self._selected_station_name == station_name:
                            self._header_refs["live_badge"].configure(
                                text=f"\u25cf LIVE  {now_str}", text_color="#a5d6a7"
                            )
                            self._station_refs["live_row_aqi_lbl"].configure(
                                text=f"AQI {row['AQI']}", text_color=col
                            )
                            if self._selected_row_idx == -2:
                                update_aqi_card(self._top_refs, row, station_name, get_time_ago)
                    
                    if not silent: self.after(0, _update)
            else:
                if not silent:
                    self.after(0, lambda: self._header_refs["live_badge"].configure(
                        text="\u25cf LIVE  Lỗi kết nối", text_color="#ef9a9a"
                    ))

        target = force_station if force_station else self._selected_station_name
        threading.Thread(target=_bg, args=(target,), daemon=True).start()
        
        if not force_station:
            self.after(60000, self._fetch_and_refresh)

    def _on_station_change(self, v):
        self._selected_station_name = v
        if v in self._station_cache:
            cached = self._station_cache[v]
            self._live_row = cached
            self._show_live()
            _, col = aqi_info(cached["AQI"])
            now_str = datetime.now().strftime("%H:%M")
            self._header_refs["live_badge"].configure(text=f"\u25cf LIVE  {now_str}", text_color="#a5d6a7")
            self._station_refs["live_row_aqi_lbl"].configure(text=f"AQI {cached['AQI']}", text_color=col)
            update_aqi_card(self._top_refs, cached, v, get_time_ago)
        else:
            self._show_live()
            for lbl in self._poll_val_lbls: lbl.configure(text="...")
        
        self.after(10, lambda: self._station_refs["station_menu"].set("DỮ LIỆU TỪ TRẠM QUAN TRẮC"))
        self._fetch_and_refresh(force_station=v)

    def _show_live(self):
        self._reset_selection_styles()
        self._station_refs["live_row_frame"].configure(fg_color="#fff8e1")
        self._selected_row_idx = -2
        if self._live_row:
            self._update_aqi_card_refined(self._top_refs, self._live_row, is_forecast_card=False, 
                                          station_name=self._selected_station_name)


    def _show_sensor(self):
        self._reset_selection_styles()
        self._station_refs["sensor_row_frame"].configure(fg_color="#c8e6c9")
        self._selected_row_idx = -3
        if self._sensor_row:
            self._sensor_row["AQI_hr"] = self._last_hour_aqi_val
            self._sensor_row["AQI_hr_time"] = self._last_hour_aqi_time
            self._update_aqi_card_refined(self._top_refs, self._sensor_row, is_forecast_card=False, 
                                          station_name="Cảm biến hiện tại")

    def _show_history_row(self, row_data):
        """Khi click vào 1 dòng trong danh sách bên trái."""
        if row_data.get("is_forecast"):
            self._update_aqi_card_refined(self._bot_refs, row_data, is_forecast_card=True)

            # Hiển thị 7 ngày kể từ ngày được chọn
            idx = next((i for i, d in enumerate(DATA) if d["date"] == row_data["date"]), -1)
            if idx >= 0:
                self._chart_state["days"] = DATA[idx : idx + 7]
                self._chart_state["cur"]  = row_data["date"]
                self._draw_chart_fn()
                self._chart_cv.update_idletasks()
        else:
            self._update_aqi_card_refined(self._top_refs, row_data, is_forecast_card=False)
            # Cập nhật biểu đồ về toàn bộ dự báo khi click lịch sử
            self._update_chart_to_forecast()
        
        # Cập nhật style chọn dòng
        new_idx = next((i for i, (rf, dl, dr) in enumerate(self._date_row_widgets) if dr["date"] == row_data["date"]), -1)
        if new_idx >= 0:
            self._reset_selection_styles()
            new_f, new_lbl, _ = self._date_row_widgets[new_idx]
            new_f.configure(fg_color="#eef4ff"); new_lbl.configure(text_color="#1565c0")
            self._selected_row_idx = new_idx

    def _reset_selection_styles(self):
        if self._selected_row_idx >= 0:
            old_f, old_lbl, _ = self._date_row_widgets[self._selected_row_idx]
            old_f.configure(fg_color="transparent"); old_lbl.configure(text_color="#37474f")
        elif self._selected_row_idx == -2:
            self._station_refs["live_row_frame"].configure(fg_color="#fff3e0")
        elif self._selected_row_idx == -3:
            self._station_refs["sensor_row_frame"].configure(fg_color="#f1f8e9")

    def _apply_predictions(self, predictions):
        if not predictions: return
            
        history_count = sum(1 for d in DATA if not d.get("is_forecast"))
        for i, new_data in enumerate(predictions):
            idx = history_count + i
            if idx < len(DATA):
                DATA[idx].update(new_data)
                DATA[idx]["is_forecast"] = True
                row_f, date_lbl, dr = self._date_row_widgets[idx]
                date_lbl.configure(text=new_data["date"])
                aqi_lbl = row_f.winfo_children()[2]
                _, bc = aqi_info(new_data["AQI"])
                aqi_text = f"AQI {new_data['AQI_lower']}-{new_data['AQI_upper']}"
                aqi_lbl.configure(text=aqi_text, text_color=bc)

        self._update_aqi_card_refined(self._bot_refs, predictions[0], is_forecast_card=True)
        self._update_chart_to_forecast()
        print("[UI] Da cap nhat ket qua du bao tu mo hinh moi.")

    def _on_ai_predict_click(self):
        """Xử lý dự báo."""
        def _bg_predict():
            try:
                predictions = predictor.predict({}) 
                if predictions:
                    self.predict_queue.put(predictions)
            except Exception as e:
                print(f"[UI] Loi AI: {e}")
                
        import threading
        threading.Thread(target=_bg_predict, daemon=True).start()

    def _update_chart_to_forecast(self):
        forecast_days = [d for d in DATA if d.get("is_forecast")]
        if forecast_days:
            # Hiển thị 7 ngày dự báo đầu tiên
            self._chart_state["days"] = forecast_days[:7]
            self._chart_state["cur"]  = forecast_days[0]["date"]
            self._draw_chart_fn()

    def _update_aqi_card_refined(self, refs, data, is_forecast_card=False, station_name=""):
        """Hàm cập nhật Card AQI duy nhất, chuẩn chỉ."""
        raw_val = data.get("AQI", 0)
        try:
            # Làm tròn chuẩn: .5 trở lên thì lên
            val = int(float(raw_val) + 0.5)
        except:
            val = raw_val
        from backend.aqi_calculator import aqi_info
        desc, color = aqi_info(val)
        
        # --- LOGIC HOÁN ĐỔI GIAO DIỆN (SAFE SWAP) ---
        has_dual = "dual_content" in refs
        is_sensor = data.get("sensor")
        aqi_hr = data.get("AQI_hr")

        if has_dual and is_sensor and aqi_hr:
            # HIỆN DUAL - ẨN ORIG
            refs["lbl_info"].place_forget()
            refs["legend_f"].place(x=8, y=10)
            refs["legend_f"].lift()
            
            refs["orig_content"].place_forget()
            refs["dual_content"].place(relx=0.5, rely=0.5, anchor="center", relwidth=1, relheight=1)
            
            # Cập nhật Trái (Dòng CẬP NHẬT IN ĐẬM)
            s_time = data.get("time", "")
            try:
                dt_s = datetime.strptime(s_time, "%Y-%m-%d %H:%M:%S")
                time_str = dt_s.strftime("%d/%m/%Y %I:%M %p")
            except: time_str = s_time
            
            refs["lbl_title_now"].configure(text=f"Cập nhật lúc: {time_str}")
            refs["lbl_aqi_now"].configure(text=str(val), text_color=color)
            refs["lbl_status_now"].configure(text=f"  {desc}  ", fg_color=color)
            from backend.aqi_calculator import aqi_to_pct
            refs["pct"][0] = aqi_to_pct(val)
            
            # Cập nhật Phải (AQI 1 giờ trước - IN ĐẬM)
            hr_time = data.get("AQI_hr_time", "")
            title_hr = f"AQI 1 giờ trước - Cập nhật lúc {hr_time}" if hr_time else "AQI 1 giờ trước"
            refs["lbl_title_hr"].configure(text=title_hr)

            if aqi_hr == "---":
                d_desc, d_color = "Chờ dữ liệu", "#999999"
                refs["lbl_aqi_hr"].configure(text="---", text_color=d_color)
                refs["lbl_status_hr"].configure(text=f"  {d_desc}  ", fg_color=d_color)
                refs["pct_hr"][0] = None
            else:
                try:
                    val_hr = int(float(aqi_hr) + 0.5)
                    d_desc, d_color = aqi_info(val_hr)
                    refs["lbl_aqi_hr"].configure(text=str(val_hr), text_color=d_color)
                    refs["lbl_status_hr"].configure(text=f"  {d_desc}  ", fg_color=d_color)
                    from backend.aqi_calculator import aqi_to_pct
                    refs["pct_hr"][0] = aqi_to_pct(val_hr)
                except:
                    refs["lbl_aqi_hr"].configure(text="---", text_color="#999999")
                    refs["lbl_status_hr"].configure(text="  Lỗi  ", fg_color="#999999")
                    refs["pct_hr"][0] = None
            
            # Không cần xóa text của lbl_info nữa vì ta dùng place_forget()
            pass
        else:
            # HIỆN ORIG - ẨN DUAL
            if has_dual:
                refs["lbl_info"].place(relx=0.5, rely=0.5, anchor="center")
                refs["legend_f"].place_forget()
                
                refs["dual_content"].place_forget()
                refs["orig_content"].place(relx=0.5, rely=0.5, anchor="center", relwidth=1)
                refs["pct_hr"][0] = None

            if is_forecast_card and "AQI_lower" in data:
                # Mũi tên trỏ vào giá trị trung bình của khoảng dự báo
                refs["lbl_aqi"].configure(
                    text=f"{data['AQI_lower']} - {data['AQI_upper']}", 
                    text_color=color,
                    font=ctk.CTkFont(family=FONT_MAIN, size=52, weight="bold")
                )
                mid_val = (data['AQI_lower'] + data['AQI_upper']) / 2
                from backend.aqi_calculator import aqi_to_pct
                refs["pct"][0] = aqi_to_pct(mid_val)
            else:
                refs["lbl_aqi"].configure(
                    text=str(val), text_color=color,
                    font=ctk.CTkFont(family=FONT_MAIN, size=52, weight="bold")
                )
                from backend.aqi_calculator import aqi_to_pct
                refs["pct"][0] = aqi_to_pct(val)
            
            refs["lbl_status"].configure(text=f"  {desc}  ", fg_color=color, width=160)
        
        # 2. Cố định tiêu đề & Thông tin phụ
        if is_forecast_card:
            title = "AQI DỰ BÁO"
            d_str = data.get("date", "N/A")
            refs["lbl_info"].configure(text=f"Dự báo cho ngày: {d_str}")
        elif is_sensor:
            title = "AQI GHI NHẬN TỪ CẢM BIẾN"
            s_time = data.get("time", "")
            try:
                dt_s = datetime.strptime(s_time, "%Y-%m-%d %H:%M:%S")
                time_str = dt_s.strftime("%d/%m/%Y %I:%M %p")
            except: time_str = s_time
            
            # CHỈ hiện info ở giữa nếu KHÔNG có chế độ chia đôi
            if not (has_dual and aqi_hr):
                refs["lbl_info"].configure(text=f"Cập nhật lúc: {time_str}")
        else:
            title = "AQI GHI NHẬN TẠI TRẠM QUAN TRẮC"
            tago = get_time_ago(data.get("raw_time")) if data.get("live") else ""
            info_text = f"{station_name}  •  {tago}" if station_name else data.get("date", "N/A")
            refs["lbl_info"].configure(text=info_text)
            
        refs["lbl_title"].configure(text=title)
        refs["draw_bar"]()

    def _watch_sensor_file(self):
        try:
            if os.path.exists(SENSOR_DATA_JSON):
                mtime = os.path.getmtime(SENSOR_DATA_JSON)
                if mtime != self._sensor_file_mtime:
                    self._sensor_file_mtime = mtime
                    srow = read_sensor_json(SENSOR_DATA_JSON)
                    if srow:
                        # Kiểm tra cập nhật mỗi giờ
                        now = datetime.now()
                        if now >= self._next_aqi_hr_update:
                            self._last_hour_aqi_val = get_last_hour_avg()
                            self._last_hour_aqi_time = now.strftime("%H:%M")
                            self._next_aqi_hr_update = now + timedelta(hours=1)
                            print(f"[Sensor] Cap nhat AQI gio truoc: {self._last_hour_aqi_val} luc {self._last_hour_aqi_time}")

                        srow["AQI_hr"] = self._last_hour_aqi_val
                        srow["AQI_hr_time"] = self._last_hour_aqi_time
                        self._sensor_row = srow
                        aqi_val = int(float(srow["AQI"]) + 0.5)
                        _, col = aqi_info(aqi_val)
                        self._station_refs["sensor_aqi_lbl"].configure(text=f"AQI {aqi_val}", text_color=col)
                        # Luôn cập nhật các thẻ thông số bên phải từ cảm biến
                        # 1. PM2.5, PM10, CO (Hiển thị AQI thay vì Nồng độ)
                        if "PM25" in self._poll_val_lbls:
                            self._poll_val_lbls["PM25"].configure(text=str(int(srow.get("aqi_pm25", 0) + 0.5)))
                        if "PM10" in self._poll_val_lbls:
                            self._poll_val_lbls["PM10"].configure(text=str(int(srow.get("aqi_pm10", 0) + 0.5)))
                        if "CO" in self._poll_val_lbls:
                            self._poll_val_lbls["CO"].configure(text=str(int(srow.get("aqi_co", 0) + 0.5)))

                        
                        # 2. Mức độ mưa (Rain Level) - Ưu tiên Digital trước
                        if "Rain" in self._poll_val_lbls:
                            rd = srow.get("RainD", 1) # Mặc định 1 (Khô)
                            ra = srow.get("RainA", 1024)
                            
                            if rd == 1:
                                rain_text = "Không mưa"
                            else:
                                # Nếu Digital báo có mưa (0), dùng Analog để phân loại
                                if ra > 700: rain_text = "Mưa nhỏ"
                                elif ra > 300: rain_text = "Mưa vừa"
                                else: rain_text = "Mưa to"
                                
                            self._poll_val_lbls["Rain"].configure(text=rain_text)
                            
                        # 3. Nhiệt độ & Độ ẩm
                        if "Temp" in self._poll_val_lbls:
                            self._poll_val_lbls["Temp"].configure(text=str(srow.get("Temp", 0)))
                        if "Hum" in self._poll_val_lbls:
                            self._poll_val_lbls["Hum"].configure(text=str(srow.get("Hum", 0)))

                        if self._selected_row_idx == -3:
                            self._update_aqi_card_refined(self._top_refs, srow, is_forecast_card=False, station_name="Cảm biến")
        except Exception as e:
            print(f"DEBUG: Watch Sensor Error: {e}")
        self.after(2000, self._watch_sensor_file)

    def _tick(self):
        self._header_refs["lbl_time"].configure(text=datetime.now().strftime("%d-%b-%Y  •  %H:%M"))
        self.after(30000, self._tick)

if __name__ == "__main__":
    app = AirQualityApp()
    app.mainloop()
