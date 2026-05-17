# -*- coding: utf-8 -*-
import tkinter as tk
import customtkinter as ctk
from datetime import datetime
from frontend.styles import FONT_MAIN, GRADIENT
from backend.aqi_calculator import aqi_info, aqi_to_pct

def make_aqi_card(parent, title="Chỉ số AQI"):
    card = ctk.CTkFrame(parent, fg_color="white", corner_radius=16,
                         border_width=1, border_color="#dde4f0")
    card.columnconfigure(0, weight=1)
    
    # --- CHÚ THÍCH MŨI TÊN (chỉ hiện ở chế độ cảm biến) ---
    legend_f = ctk.CTkFrame(card, fg_color="transparent", corner_radius=0, border_width=0)
    row1 = ctk.CTkFrame(legend_f, fg_color="transparent")
    row1.pack(anchor="w", padx=6, pady=(4, 0))
    ctk.CTkLabel(row1, text="▼", font=ctk.CTkFont(size=10), text_color="#333333", fg_color="transparent", width=14).pack(side="left")
    ctk.CTkLabel(row1, text="AQI hiện tại", font=ctk.CTkFont(family=FONT_MAIN, size=11, weight="bold"), text_color="#1976d2", fg_color="transparent").pack(side="left")
    row2 = ctk.CTkFrame(legend_f, fg_color="transparent")
    row2.pack(anchor="w", padx=6, pady=(2, 4))
    ctk.CTkLabel(row2, text="▼", font=ctk.CTkFont(size=10), text_color="#f44336", fg_color="transparent", width=14).pack(side="left")
    ctk.CTkLabel(row2, text="AQI 1 giờ trước", font=ctk.CTkFont(family=FONT_MAIN, size=11, weight="bold"), text_color="#1976d2", fg_color="transparent").pack(side="left")

    lbl_title = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(family=FONT_MAIN, size=13, weight="bold"), text_color="#5c7a9a")
    lbl_title.pack(pady=(2, 0))
    
    # --- VÙNG THÔNG TIN PHỤ (Cùng cấp độ cao) ---
    info_area = ctk.CTkFrame(card, fg_color="transparent", height=18)
    info_area.pack(fill="x", pady=(0, 0))
    info_area.pack_propagate(False)

    lbl_info = ctk.CTkLabel(info_area, text="", font=ctk.CTkFont(family=FONT_MAIN, size=12, weight="bold"), text_color="#455a64")
    lbl_info.place(relx=0.5, rely=0.5, anchor="center")
    

    # ======================================================
    # VÙNG CHỨA GIÁ TRỊ - KHÓA CỨNG CHIỀU CAO (CÂN BẰNG TUYỆT ĐỐI)
    # ======================================================
    val_area = ctk.CTkFrame(card, fg_color="transparent", height=130)
    val_area.pack(fill="x", padx=10)
    val_area.pack_propagate(False)

    # --- PHẦN 1: GIAO DIỆN GỐC ---
    orig_content = ctk.CTkFrame(val_area, fg_color="transparent")
    orig_content.place(relx=0.5, rely=0.5, anchor="center", relwidth=1)

    lbl_aqi = ctk.CTkLabel(orig_content, text="---", font=ctk.CTkFont(family=FONT_MAIN, size=52, weight="bold"), text_color="#27ae60", height=58)
    lbl_aqi.pack(pady=0)
    lbl_status = ctk.CTkLabel(orig_content, text="  ---  ", font=ctk.CTkFont(family=FONT_MAIN, size=13, weight="bold"),
                              text_color="white", fg_color="#27ae60", corner_radius=12, padx=12, pady=4, width=160)
    lbl_status.pack(pady=(2, 4))

    # --- PHẦN 2: GIAO DIỆN CHIA ĐÔI ---
    dual_content = ctk.CTkFrame(val_area, fg_color="transparent")

    # Hàng Giá trị và Trạng thái
    dual_inner = ctk.CTkFrame(dual_content, fg_color="transparent")
    dual_inner.pack(expand=True, fill="both")

    # Cột Trái (Hiện tại)
    left_f = ctk.CTkFrame(dual_inner, fg_color="transparent")
    left_f.pack(side="left", expand=True, padx=(35, 0))
    lbl_title_now = ctk.CTkLabel(left_f, text="---", font=ctk.CTkFont(family=FONT_MAIN, size=13, weight="bold"), text_color="#455a64")
    lbl_title_now.pack(pady=(0, 0))
    lbl_aqi_now = ctk.CTkLabel(left_f, text="---", font=ctk.CTkFont(family=FONT_MAIN, size=52, weight="bold"), text_color="#27ae60", height=58)
    lbl_aqi_now.pack(pady=0)
    lbl_status_now = ctk.CTkLabel(left_f, text="---", font=ctk.CTkFont(family=FONT_MAIN, size=13, weight="bold"), 
                                  text_color="white", fg_color="#27ae60", corner_radius=12, padx=12, pady=4, width=160)
    lbl_status_now.pack(pady=(2, 6))

    # Vạch ngăn
    sep = ctk.CTkFrame(dual_inner, fg_color="#dde4f0", width=1)
    sep.pack(side="left", fill="y", pady=(0, 10), padx=1)

    # Cột Phải (Giờ trước)
    right_f = ctk.CTkFrame(dual_inner, fg_color="transparent")
    right_f.pack(side="left", expand=True, padx=(0, 35))
    lbl_title_hr = ctk.CTkLabel(right_f, text="AQI 1 giờ trước", font=ctk.CTkFont(family=FONT_MAIN, size=13, weight="bold"), text_color="#455a64")
    lbl_title_hr.pack(pady=(0, 0))
    lbl_aqi_hr = ctk.CTkLabel(right_f, text="---", font=ctk.CTkFont(family=FONT_MAIN, size=52, weight="bold"), text_color="#27ae60", height=58)
    lbl_aqi_hr.pack(pady=0)
    lbl_status_hr = ctk.CTkLabel(right_f, text="---", font=ctk.CTkFont(family=FONT_MAIN, size=13, weight="bold"),
                                 text_color="white", fg_color="#27ae60", corner_radius=12, padx=12, pady=4, width=160)
    lbl_status_hr.pack(pady=(2, 6))

    # ======================================================
    
    lbl_range = ctk.CTkLabel(card, text="", font=ctk.CTkFont(family=FONT_MAIN, size=11), text_color="#78909c")
    
    bar_cv = tk.Canvas(card, height=16, bg="white", highlightthickness=0, bd=0)
    bar_cv.pack(fill="x", padx=22, pady=(12, 0))
    pct_ref = [0.0]
    pct_hr_ref = [None] # None để ẩn khi không ở chế độ dual
    
    def draw_bar(e=None, cv=bar_cv, p=pct_ref):
        cv.delete("all")
        bw = cv.winfo_width() or 300
        x = 0
        for c2, frac in GRADIENT:
            sw = int(bw * frac)
            cv.create_rectangle(x, 8, x+sw, 16, fill=c2, outline="")
            x += sw
        # Chỉ thị 1 giờ trước (nếu có)
        if pct_hr_ref[0] is not None:
            hx = int(pct_hr_ref[0] * bw)
            cv.create_polygon(hx-7, 0, hx+7, 0, hx, 12, fill="#f44336", outline="#fff")

        # Chỉ thị Hiện tại
        mx = int(p[0] * bw)
        cv.create_polygon(mx-7, 0, mx+7, 0, mx, 12, fill="#333")
        
    bar_cv.bind("<Configure>", draw_bar)
    
    leg = ctk.CTkFrame(card, fg_color="transparent")
    leg.pack(fill="x", padx=14, pady=(2, 2))
    for i, (rng, nm, lc) in enumerate([
        ("0-50","Tốt","#27ae60"),("51-100","Trung bình","#f9a825"),
        ("101-150","Kém","#e67e22"),("151-200","Xấu","#e74c3c"),
        ("201-300","Rất xấu","#8e44ad"),("301-500","Nguy hại","#6b2d3e"),
    ]):
        leg.columnconfigure(i, weight=1)
        f = ctk.CTkFrame(leg, fg_color="transparent")
        f.grid(row=0, column=i, sticky="nsew")
        ctk.CTkLabel(f, text=rng, font=ctk.CTkFont(size=11, weight="bold"), text_color=lc).pack()
        ctk.CTkLabel(f, text=nm, font=ctk.CTkFont(size=11, weight="bold"), text_color=lc).pack()
    
    refs = {
        "lbl_title": lbl_title, "lbl_info": lbl_info, 
        "lbl_aqi": lbl_aqi, "lbl_status": lbl_status, "orig_content": orig_content,
        "lbl_title_now": lbl_title_now, "lbl_aqi_now": lbl_aqi_now, "lbl_status_now": lbl_status_now,
        "lbl_title_hr": lbl_title_hr, "lbl_aqi_hr": lbl_aqi_hr, "lbl_status_hr": lbl_status_hr, "dual_content": dual_content,
        "legend_f": legend_f,
        "bar_cv": bar_cv, "pct": pct_ref, "pct_hr": pct_hr_ref, "draw_bar": draw_bar, "lbl_range": lbl_range
    }
    return card, refs

def update_aqi_card(refs, row, station_name="", time_ago_fn=None):
    pass
