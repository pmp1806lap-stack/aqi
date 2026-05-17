# -*- coding: utf-8 -*-
"""
Entry point cho ứng dụng Quan trắc Không khí.
"""
import sys
import os

# Đảm bảo thư mục hiện tại nằm trong PYTHONPATH
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from frontend.app import AirQualityApp

if __name__ == "__main__":
    app = AirQualityApp()
    app.mainloop()
