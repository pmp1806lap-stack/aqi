# -*- coding: utf-8 -*-
"""Script kiểm tra chi tiết pipeline và model"""
import os, sys
sys.path.append(os.getcwd())

import joblib
import json
import pandas as pd
import numpy as np

PIPELINE_PATH = r"backend\models\exog_pipeline.joblib"
METADATA_PATH = r"backend\models\model_metadata.json"

with open(METADATA_PATH, "r") as f:
    meta = json.load(f)

print("=== METADATA ===")
print("exog_features:", meta['exog_features'])
print("lags:", meta['lags'])
print("steps:", meta['steps'])

pipeline = joblib.load(PIPELINE_PATH)
print("\n=== PIPELINE STEPS ===")
for step_name, step in pipeline.steps:
    print(f"  Step: {step_name} -> {type(step).__name__}")
    if hasattr(step, 'feature_names_in_'):
        print(f"    feature_names_in_: {list(step.feature_names_in_)}")
    if hasattr(step, 'n_features_in_'):
        print(f"    n_features_in_: {step.n_features_in_}")

print("\n=== THỬ TẠO EXOG ===")
# Tạo đúng theo metadata
future_dates = pd.date_range(start="2026-04-27", periods=30, freq='D')
df = pd.DataFrame(index=future_dates)

# Time features
def encode_cyclic(series, max_val):
    return np.sin(2 * np.pi * series / max_val), np.cos(2 * np.pi * series / max_val)

df['month_sin'], df['month_cos'] = encode_cyclic(df.index.month, 12)
df['week_sin'], df['week_cos'] = encode_cyclic(df.index.isocalendar().week.astype(float), 52)
df['day_of_week_sin'], df['day_of_week_cos'] = encode_cyclic(df.index.dayofweek, 7)
df['day_of_year_sin'], df['day_of_year_cos'] = encode_cyclic(df.index.dayofyear, 365)
df['quarter_sin'], df['quarter_cos'] = encode_cyclic(df.index.quarter, 4)

df['pm25'] = 140.0
df['pm10'] = 48.0
df['co'] = 0.0
df['no2'] = 5.5
df['so2'] = 0.1

print(f"Số cột exog tạo ra: {len(df.columns)}")
print(f"Tên cột: {list(df.columns)}")
print(f"Metadata yêu cầu {len(meta['exog_features'])} cột: {meta['exog_features']}")

try:
    df_transformed = pipeline.transform(df)
    print(f"\n==> Pipeline.transform THANH CONG! Shape: {df_transformed.shape}")
except Exception as e:
    print(f"\n==> Pipeline.transform LOI: {e}")
