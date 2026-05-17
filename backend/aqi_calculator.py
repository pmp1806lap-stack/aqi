# -*- coding: utf-8 -*-
"""
aqi_calculator.py – Tính toán AQI, phân loại mức ô nhiễm.
Tầng này thuần logic, KHÔNG phụ thuộc UI.
"""

# ─── Bảng phân loại AQI (Việt Nam) ──────────────────────────────────────────
LEVELS = [
    (50, "Tốt", "#27ae60"),
    (100, "Trung bình", "#f9a825"),
    (150, "Kém", "#e67e22"),
    (200, "Xấu", "#e74c3c"),
    (300, "Rất xấu", "#8e44ad"),
    (400, "Nguy hại", "#6b2d3e"),
    (500, "Nguy hại", "#6b2d3e"),
]

# ─── Lời khuyên theo mức AQI ───────────────────────────────────────────────
ADVICE = {
    "Tốt": (
        "✔", "#27ae60",
        "Không khí trong lành.",
        "Thích hợp cho mọi hoạt động ngoài trời.",
    ),
    "Trung bình": (
        "✔", "#f9a825",
        "Không khí ở mức trung bình.",
        "Nên đeo khẩu trang khi ra ngoài.",
    ),
    "Kém": (
        "⚠", "#e67e22",
        "Không khí kém.",
        "Hạn chế ở ngoài, đặc biệt khi có bệnh hô hấp.",
    ),
    "Xấu": (
        "⚠", "#e74c3c",
        "Không khí ô nhiễm!",
        "Hạn chế ra ngoài, dùng máy lọc không khí.",
    ),
    "Rất xấu": ("⚠", "#8e44ad", "Không khí cực tệ.", "Không nên ra ngoài."),
    "Nguy hại": ("🚨", "#c62828", "NGUY HIỂM!", "Ở trong nhà tuyệt đối."),
}

# ─── Gradient cho thanh AQI ─────────────────────────────────────────────────
GRADIENT = [
    ("#27ae60", 0.17),
    ("#f9a825", 0.17),
    ("#e67e22", 0.17),
    ("#e74c3c", 0.17),
    ("#8e44ad", 0.16),
    ("#6b2d3e", 0.16),
]

AQI_RANGES = [(0, 50), (50, 100), (100, 150), (150, 200), (200, 300), (300, 400), (400, 500)]

# ─── Bảng Breakpoints VN (QĐ 1459/QĐ-TCMT) ──────────────────────────────────
# i: [0, 50, 100, 150, 200, 300, 400, 500]
VN_BP = {
    "PM25": [0, 25, 50, 80, 150, 250, 350, 500],
    "PM10": [0, 50, 150, 250, 350, 420, 500, 600],
    "CO":   [0, 10000, 30000, 45000, 60000, 90000, 120000, 150000],
    "NO2":  [0, 100, 200, 700, 1200, 2350, 3100, 3850],
    "SO2":  [0, 125, 350, 550, 800, 1600, 2100, 2630],
}
I_BP = [0, 50, 100, 150, 200, 300, 400, 500]

# ─── Thông tin card chất ô nhiễm ───────────────────────────────────────────
POLL_CARDS = [
    ("PM2.5", "Bụi mịn", "PM25", "", "💧", "#1565c0", "#e8f3fd"),
    ("PM10", "Bụi thô", "PM10", "", "🌫", "#e65100", "#fff3e0"),
    ("CO", "Khí CO", "CO", "", "💨", "#2e7d32", "#e8f5e9"),


    ("Mức độ mưa", "Cảm biến", "Rain", "", "🌧", "#0288d1", "#e1f5fe"),
    ("Nhiệt độ", "Cảm biến", "Temp", "°C", "🌡", "#d32f2f", "#ffebee"),
    ("Độ ẩm", "Cảm biến", "Hum", "%", "💧", "#00796b", "#e0f2f1"),
]



LEVEL_LIGHT = {
    "#27ae60": "#e8f5e9",
    "#f9a825": "#fffde7",
    "#e67e22": "#fff3e0",
    "#e74c3c": "#ffebee",
    "#8e44ad": "#f3e5f5",
    "#6b2d3e": "#fce4ec",
}


# ─── Hàm tính toán ─────────────────────────────────────────────────────────
def calculate_nowcast(samples):
    """
    Tính giá trị Nowcast từ danh sách 12 mẫu (c1 đến c12).
    c1 là mẫu mới nhất, c12 là mẫu cũ nhất.
    """
    # Lọc bỏ các giá trị None hoặc âm
    vals = [v for v in samples if v is not None and v >= 0]
    if len(vals) < 2:  # Cần ít nhất 2 mẫu
        return vals[0] if vals else 0
    
    # Quy tắc: Ít nhất 2 trong 3 giá trị c1, c2, c3 phải có dữ liệu
    # samples[0] là c1, samples[1] là c2, samples[2] là c3
    valid_c123 = [v for v in samples[:3] if v is not None and v >= 0]
    if len(valid_c123) < 2:
        return 0 # Coi như không có dữ liệu
        
    c_min = min(vals)
    c_max = max(vals)
    
    w_star = c_min / c_max if c_max > 0 else 0
    w = max(w_star, 0.5)
    
    numerator = 0
    denominator = 0
    
    for i, c in enumerate(samples):
        if c is not None and c >= 0:
            weight = w ** i # w^(i-1) với i chạy từ 1, ở đây i chạy từ 0 nên là w^i
            numerator += weight * c
            denominator += weight
            
    return numerator / denominator if denominator > 0 else 0


def aqi_vn(c, pollutant):
    """Tính AQI theo bảng quy đổi Việt Nam."""
    if pollutant not in VN_BP:
        return 0
    
    bps = VN_BP[pollutant]
    
    # Tìm khoảng i
    for i in range(len(bps) - 1):
        if bps[i] <= c <= bps[i+1]:
            c_low = bps[i]
            c_high = bps[i+1]
            i_low = I_BP[i]
            i_high = I_BP[i+1]
            
            if c_high == c_low: return i_low
            return (i_high - i_low) / (c_high - c_low) * (c - c_low) + i_low
            
    # Nếu vượt ngưỡng cao nhất
    if c > bps[-1]:
        return 500
    return 0


def aqi_pm25(samples_or_val):
    if isinstance(samples_or_val, list):
        c = calculate_nowcast(samples_or_val)
    else:
        c = samples_or_val
    return aqi_vn(c, "PM25")


def aqi_pm10(samples_or_val):
    if isinstance(samples_or_val, list):
        c = calculate_nowcast(samples_or_val)
    else:
        c = samples_or_val
    return aqi_vn(c, "PM10")


def aqi_co(c_ppm):
    """CO được tính theo công thức 1 (linear). Đổi PPM sang ug/m3."""
    c_ugm3 = c_ppm * 1145
    return aqi_vn(c_ugm3, "CO")


def aqi_to_pct(aqi):
    for i, (lo, hi) in enumerate(AQI_RANGES):
        if aqi <= hi:
            return (i + max(0.0, min(1.0, (aqi - lo) / (hi - lo)))) / len(AQI_RANGES)
    return 1.0


def aqi_info(aqi):
    if isinstance(aqi, str):
        return "Đang tính...", "#9e9e9e"
    for lim, lbl, col in LEVELS:
        if aqi <= lim:
            return lbl, col
    return "Nguy hại", "#6b2d3e"


def poll_level(key, val):
    # Dùng ngưỡng trong VN_BP để phân cấp màu sắc cho từng chất
    if key not in VN_BP: return "Bình thường", "#9e9e9e"
    bps = VN_BP[key]
    for i in range(len(bps)):
        if val <= bps[i]:
            _, lbl, col = LEVELS[max(0, i-1)]
            return lbl, col
    return "Nguy hại", "#6b2d3e"


def top_pollutant(row):
    # Tìm chất có tỷ lệ AQI cao nhất
    norms = {
        "PM2.5": (row.get("PM25", 0), "µg/m³", aqi_pm25(row.get("PM25", 0))),
        "PM10": (row.get("PM10", 0), "µg/m³", aqi_pm10(row.get("PM10", 0))),
        "CO": (row.get("CO", 0), "ppm", aqi_co(row.get("CO", 0))),
    }
    best = max(norms, key=lambda k: norms[k][2])
    val, unit, _ = norms[best]
    return best, val, unit

