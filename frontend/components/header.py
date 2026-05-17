# -*- coding: utf-8 -*-
import customtkinter as ctk
from frontend.styles import COLOR_PRIMARY, COLOR_HEADER_SUB, FONT_MAIN

def build_header(parent):
    hdr = ctk.CTkFrame(parent, fg_color=COLOR_PRIMARY, corner_radius=0, height=64)
    hdr.grid(row=0, column=0, sticky="ew")
    hdr.columnconfigure(1, weight=1)
    hdr.grid_propagate(False)
    
    ctk.CTkLabel(hdr, text="🍃", font=ctk.CTkFont(size=26)).grid(
        row=0, column=0, padx=(18, 8), pady=10
    )
    
    ctk.CTkLabel(
        hdr,
        text="QUAN TRẮC CHẤT LƯỢNG KHÔNG KHÍ",
        font=ctk.CTkFont(family=FONT_MAIN, size=18, weight="bold"),
        text_color="white",
    ).grid(row=0, column=1, sticky="w")
    
    rh = ctk.CTkFrame(hdr, fg_color="transparent")
    rh.grid(row=0, column=2, padx=16)
    
    lbl_time = ctk.CTkLabel(
        rh,
        text="",
        font=ctk.CTkFont(family=FONT_MAIN, size=13),
        text_color=COLOR_HEADER_SUB,
    )
    lbl_time.pack(anchor="e")
    
    loc_badge_row = ctk.CTkFrame(rh, fg_color="transparent")
    loc_badge_row.pack(anchor="e", pady=(3, 0))
    
    live_badge = ctk.CTkLabel(
        loc_badge_row,
        text="● LIVE  Đang tải...",
        font=ctk.CTkFont(family=FONT_MAIN, size=11),
        fg_color="#1a5ba0",
        text_color="#90caf9",
        corner_radius=8,
        padx=6,
        pady=2,
    )
    live_badge.pack(side="left", padx=(0, 6))
    
    ctk.CTkLabel(
        loc_badge_row,
        text="  📍  Hà Nội  ",
        font=ctk.CTkFont(family=FONT_MAIN, size=12, weight="bold"),
        fg_color="white",
        text_color="#1565c0",
        corner_radius=8,
        padx=4,
        pady=2,
    ).pack(side="left")
    
    return {
        "lbl_time": lbl_time,
        "live_badge": live_badge
    }
