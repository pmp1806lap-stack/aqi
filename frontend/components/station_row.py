# -*- coding: utf-8 -*-
import customtkinter as ctk
from frontend.styles import FONT_MAIN

def build_station_row(parent, station_map, on_station_change, on_show_live, on_show_sensor):
    # Station Frame
    live_f = ctk.CTkFrame(parent, fg_color="#fff3e0", corner_radius=8,
                          border_width=2, border_color="#ffcc80")
    live_f.grid(row=0, column=0, sticky="ew", pady=(0, 5))
    
    ctk.CTkLabel(live_f, text="\U0001f4e1", font=ctk.CTkFont(size=14),
                 text_color="#e65100").pack(side="left", padx=(8, 0), pady=8)
    
    station_menu = ctk.CTkOptionMenu(
        live_f,
        values=list(station_map.keys()),
        command=on_station_change,
        font=ctk.CTkFont(family=FONT_MAIN, size=11, weight="bold"),
        fg_color="#fff3e0",
        button_color="#ffb74d",
        button_hover_color="#ffa726",
        text_color="#e65100",
        dropdown_fg_color="#fffde7",
        dropdown_text_color="#e65100",
        dropdown_hover_color="#fff9c4",
        height=28,
        width=210
    )
    station_menu.pack(side="left", padx=(5, 5), pady=8)
    station_menu.set("DỮ LIỆU TỪ TRẠM QUAN TRẮC")

    live_row_aqi_lbl = ctk.CTkLabel(live_f, text="", font=ctk.CTkFont(size=1), text_color="#fff3e0")
    live_row_aqi_lbl.pack(side="left")
    
    live_f.bind("<Button-1>", lambda e: on_show_live())
    
    # Sensor Frame
    sensor_f = ctk.CTkFrame(parent, fg_color="#f1f8e9", corner_radius=8,
                            border_width=2, border_color="#a5d6a7", cursor="hand2")
    sensor_f.grid(row=1, column=0, sticky="ew", pady=(0, 8))
    
    ctk.CTkLabel(sensor_f, text="\u203a", font=ctk.CTkFont(size=14, weight="bold"),
                 text_color="#81c784").pack(side="right", padx=(0,8))
    
    ctk.CTkLabel(sensor_f, text="\U0001f50c  D\u1eee LI\u1ec6U \u0110O T\u1eea C\u1ea2M BI\u1ebeN",
                 font=ctk.CTkFont(family=FONT_MAIN, size=12, weight="bold"), text_color="#2e7d32").pack(side="left", padx=(8,0), pady=8)
                 
    sensor_aqi_lbl = ctk.CTkLabel(sensor_f, text="", font=ctk.CTkFont(size=1), text_color="#f1f8e9")
    sensor_aqi_lbl.pack(side="left")
    
    sensor_status_lbl = ctk.CTkLabel(sensor_f, text="", font=ctk.CTkFont(size=1), text_color="#f1f8e9")
    sensor_status_lbl.pack(side="left")
    
    sensor_f.bind("<Button-1>", lambda e: on_show_sensor())
    for c in sensor_f.winfo_children(): 
        c.bind("<Button-1>", lambda e: on_show_sensor())
        
    return {
        "station_menu": station_menu,
        "live_row_frame": live_f,
        "live_row_aqi_lbl": live_row_aqi_lbl,
        "sensor_row_frame": sensor_f,
        "sensor_aqi_lbl": sensor_aqi_lbl,
        "sensor_status_lbl": sensor_status_lbl
    }
