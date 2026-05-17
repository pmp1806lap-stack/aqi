# -*- coding: utf-8 -*-
import os
import sys
# Thêm thư mục hiện tại vào path để import được backend
sys.path.append(os.getcwd())

try:
    from backend.predictor import predictor
    import pandas as pd
    
    print("--- DANG KIEM TRA MODEL AI ---")
    # Giả lập gọi hàm predict
    res = predictor.predict({})
    if res:
        print(f"THANH CONG: Da du bao ra {len(res)} ket qua.")
        print(f"Gia tri dau tien: {res[0]['AQI']}")
    else:
        print("THAT BAI: Ham predict tra ve None.")
except Exception as e:
    print(f"LOI KY THUAT: {str(e)}")
    import traceback
    traceback.print_exc()
