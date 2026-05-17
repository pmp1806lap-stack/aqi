# -*- coding: utf-8 -*-
import customtkinter as ctk
from backend.aqi_calculator import aqi_info

def build_date_list(parent, data_list, on_show_callback, on_refresh_callback):
    left = ctk.CTkFrame(parent, fg_color="white", corner_radius=14,
                        border_width=1, border_color="#e0eaf5")
    left.grid(row=0, column=0, padx=(14, 6), pady=14, sticky="nsew")
    left.columnconfigure(0, weight=1); left.rowconfigure(1, weight=1)
    
    lh = ctk.CTkFrame(left, fg_color="#e65100", corner_radius=8)
    lh.pack(fill="x", padx=8, pady=(8, 4))
    ctk.CTkLabel(lh, text="\U0001f525", font=ctk.CTkFont(size=12), text_color="white").pack(side="left", padx=(10,4), pady=7)
    ctk.CTkLabel(lh, text="XEM D\u1ef0 B\u00c1O CHI TI\u1ebeT",
                 font=ctk.CTkFont(size=11, weight="bold"), text_color="white").pack(side="left")
    
    # Nút Refresh nhỏ xinh (Đã khôi phục)
    refresh_btn = ctk.CTkButton(
        lh, text="🔄", width=28, height=24, fg_color="transparent", 
        hover_color="#f57c00", text_color="white",
        font=ctk.CTkFont(size=14), 
        command=lambda: [print("[UI] Bam nut du bao AI"), on_refresh_callback()], 
        cursor="hand2"
    )
    refresh_btn.pack(side="right", padx=(0,5))
    
    scroll = ctk.CTkScrollableFrame(left, fg_color="transparent",
                                    scrollbar_button_color="#c8d8ec",
                                    scrollbar_button_hover_color="#a0b8d8")
    scroll.pack(fill="both", expand=True, padx=4, pady=(0, 8))
    scroll.columnconfigure(0, weight=1)
    
    date_row_widgets = []
    for idx, dr in enumerate(data_list):
        _, bc = aqi_info(dr["AQI"])
        row_f = ctk.CTkFrame(scroll, fg_color="transparent", corner_radius=8, cursor="hand2")
        row_f.pack(fill="x", padx=4, pady=2); row_f.columnconfigure(1, weight=1)
        
        ctk.CTkLabel(row_f, text="\U0001f4cb", font=ctk.CTkFont(size=11),
                     text_color="#90a4ae").grid(row=0, column=0, padx=(6,3), pady=5)
        
        date_lbl = ctk.CTkLabel(row_f, text=dr["date"]+"-2026",
                                font=ctk.CTkFont(size=11), text_color="#37474f", anchor="w")
        date_lbl.grid(row=0, column=1, sticky="w")
        
        if dr.get("is_forecast") and "AQI_lower" in dr:
            aqi_text = f"AQI {dr['AQI_lower']}-{dr['AQI_upper']}"
        else:
            aqi_text = f"AQI {dr['AQI']}"
            
        ctk.CTkLabel(row_f, text=aqi_text,
                     font=ctk.CTkFont(size=10, weight="bold"), text_color=bc,
                     anchor="e", width=85).grid(row=0, column=2, padx=(0,3))
        
        ctk.CTkLabel(row_f, text="\u203a", font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#aaa").grid(row=0, column=3, padx=(0,4))
        
        # Closure to capture dr
        def bind_click(row_data=dr):
            on_show_callback(row_data)
            
        row_f.bind("<Button-1>", lambda e, r=dr: on_show_callback(r))
        for child in row_f.winfo_children():
            child.bind("<Button-1>", lambda e, r=dr: on_show_callback(r))
            
        date_row_widgets.append((row_f, date_lbl, dr))
        
    return date_row_widgets
