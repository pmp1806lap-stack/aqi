# -*- coding: utf-8 -*-
import customtkinter as ctk
from backend.aqi_calculator import POLL_CARDS
from frontend.styles import FONT_MAIN

def build_pollutant_cards(parent):
    cf = ctk.CTkFrame(parent, fg_color="transparent")
    cf.grid(row=2, column=0, sticky="nsew")
    cf.columnconfigure(0, weight=1)
    for ri in range(5): cf.rowconfigure(ri, weight=1)
    
    PBGS = ["#e8f3fd","#fff3e0","#e8f5e9","#e1f5fe","#ffebee","#e0f2f1"]
    PBDS = ["#b3d4f5","#ffcc80","#a5d6a7","#b3e5fc","#ffcdd2","#b2dfdb"]

    
    poll_val_lbls = {} # Dùng dict để dễ truy cập
    
    # ─── 3 Card đầu (PM2.5, PM10, CO) ───────────────────────────────────────
    for ri in range(3):
        name, sub, key, unit, ico, icon_col, bg = POLL_CARDS[ri]
        card = ctk.CTkFrame(cf, fg_color=PBGS[ri], corner_radius=12,
                            border_width=1, border_color=PBDS[ri])
        card.grid(row=ri, column=0, pady=(0, 5), sticky="nsew")
        card.columnconfigure(0, weight=1)
        
        ctk.CTkLabel(card, text=name, font=ctk.CTkFont(family=FONT_MAIN, size=14, weight="bold"),
                     text_color=icon_col).pack(pady=(6, 0))
        ctk.CTkLabel(card, text=sub, font=ctk.CTkFont(size=11, weight="bold"), 
                     text_color="#78909c").pack()
        
        val_lbl = ctk.CTkLabel(card, text="--", font=ctk.CTkFont(family=FONT_MAIN, size=24, weight="bold"),


                               text_color=icon_col)

        val_lbl.pack(pady=(2, 12))
        poll_val_lbls[key] = val_lbl



    # ─── Card 4: Mức độ mưa ────────────────────────────────────────────────
    ri = 3
    name, sub, key, unit, ico, icon_col, bg = POLL_CARDS[ri]
    card_rain = ctk.CTkFrame(cf, fg_color=PBGS[ri], corner_radius=12,
                             border_width=1, border_color=PBDS[ri])
    card_rain.grid(row=ri, column=0, pady=(0, 5), sticky="nsew")
    card_rain.columnconfigure(0, weight=1)
    
    ctk.CTkLabel(card_rain, text=name, font=ctk.CTkFont(family=FONT_MAIN, size=14, weight="bold"),
                 text_color=icon_col).pack(pady=(12, 0))
    
    val_rain = ctk.CTkLabel(card_rain, text="Không mưa", font=ctk.CTkFont(family=FONT_MAIN, size=18, weight="bold"),
                            text_color=icon_col)
    val_rain.pack(pady=(8, 12)) # Tăng pady trên từ 2 lên 8 để dịch xuống
    poll_val_lbls["Rain"] = val_rain

    # ─── Card 5: Chia đôi (Nhiệt độ | Độ ẩm) ────────────────────────────────
    ri = 4
    split_f = ctk.CTkFrame(cf, fg_color="transparent")
    split_f.grid(row=ri, column=0, sticky="nsew")
    split_f.columnconfigure(0, weight=1)
    split_f.columnconfigure(1, weight=1)
    split_f.rowconfigure(0, weight=1)
    
    # Nhiệt độ (Trái)
    name, _, key, unit, _, icon_col, _ = POLL_CARDS[4]
    card_t = ctk.CTkFrame(split_f, fg_color=PBGS[4], corner_radius=12,
                          border_width=1, border_color=PBDS[4])
    card_t.grid(row=0, column=0, padx=(0, 2.5), sticky="nsew")
    card_t.columnconfigure(0, weight=1)
    
    ctk.CTkLabel(card_t, text=name, font=ctk.CTkFont(family=FONT_MAIN, size=14, weight="bold"),
                 text_color=icon_col).pack(pady=(8, 0))
    
    # Frame chứa Số + Đơn vị
    val_t_f = ctk.CTkFrame(card_t, fg_color="transparent")
    val_t_f.pack(pady=(6, 10))
    
    val_t = ctk.CTkLabel(val_t_f, text="--", font=ctk.CTkFont(family=FONT_MAIN, size=20, weight="bold"),
                         text_color=icon_col)
    val_t.pack(side="left")
    ctk.CTkLabel(val_t_f, text=f" {unit}", font=ctk.CTkFont(size=12, weight="bold"), 
                 text_color="#78909c").pack(side="left", pady=(4, 0))
    poll_val_lbls["Temp"] = val_t

    # Độ ẩm (Phải)
    name, _, key, unit, _, icon_col, _ = POLL_CARDS[5]
    card_h = ctk.CTkFrame(split_f, fg_color=PBGS[5], corner_radius=12,
                          border_width=1, border_color=PBDS[5])
    card_h.grid(row=0, column=1, padx=(2.5, 0), sticky="nsew")
    card_h.columnconfigure(0, weight=1)
    
    ctk.CTkLabel(card_h, text=name, font=ctk.CTkFont(family=FONT_MAIN, size=14, weight="bold"),
                 text_color=icon_col).pack(pady=(8, 0))

    # Frame chứa Số + Đơn vị
    val_h_f = ctk.CTkFrame(card_h, fg_color="transparent")
    val_h_f.pack(pady=(6, 10))
    
    val_h = ctk.CTkLabel(val_h_f, text="--", font=ctk.CTkFont(family=FONT_MAIN, size=20, weight="bold"),
                         text_color=icon_col)
    val_h.pack(side="left")
    ctk.CTkLabel(val_h_f, text=f" {unit}", font=ctk.CTkFont(size=12, weight="bold"), 
                 text_color="#78909c").pack(side="left", pady=(4, 0))
    poll_val_lbls["Hum"] = val_h

    return poll_val_lbls



