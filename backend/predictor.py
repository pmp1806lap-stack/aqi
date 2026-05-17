# -*- coding: utf-8 -*-
"""
predictor.py – Phien ban CHINH XAC.
Pipeline tu xu ly datetime features, chi can truyen 6 cot goc vao.
"""
import os
os.environ['KERAS_BACKEND'] = 'torch'
import json
import joblib
import pandas as pd
import numpy as np
from datetime import timedelta
from backend.config import BASE_DIR, DATA_DIR

MODEL_PATH   = os.path.join(BASE_DIR, "backend", "models", "forecaster_aqi_rnn.joblib")
METADATA_PATH= os.path.join(BASE_DIR, "backend", "models", "model_metadata.json")
PIPELINE_PATH= os.path.join(BASE_DIR, "backend", "models", "exog_pipeline.joblib")
DUDOAN_CSV   = os.path.join(BASE_DIR, "data", "dudoan1.csv")

class AQIPredictor:
    def __init__(self):
        self.model = None
        self.metadata = None
        self.pipeline = None
        self.load_model()

    def load_model(self):
        try:
            if os.path.exists(MODEL_PATH):
                self.model = joblib.load(MODEL_PATH)
                with open(METADATA_PATH, "r") as f:
                    self.metadata = json.load(f)
                if os.path.exists(PIPELINE_PATH):
                    self.pipeline = joblib.load(PIPELINE_PATH)
                print("[Predictor] Mo hinh AI da san sang.")
        except Exception as e:
            print(f"[Predictor] Loi load mo hinh: {e}")

    def predict(self, last_data_row, steps=30):
        if not os.path.exists(DUDOAN_CSV) or self.model is None:
            return None

        try:
            # 1. Doc va chuan hoa du lieu dau vao
            df_input = pd.read_csv(DUDOAN_CSV)
            df_input.columns = [c.strip().lower() for c in df_input.columns]
            last_date = pd.to_datetime(str(df_input['date'].iloc[-1]))
            future_dates = pd.date_range(
                start=last_date + timedelta(days=1), periods=steps, freq='D'
            )

            # 2. Tao cua so 10 lags (ForecasterRnn yeu cau DataFrame)
            lags = self.metadata['lags']
            history_values = df_input['aqi'].tail(lags).values.astype(float)
            last_window = pd.DataFrame(
                {'AQI': history_values},
                index=pd.date_range(end=last_date, periods=lags, freq='D')
            )

            # 3. Tao exog voi DUNG 6 COT ma pipeline da duoc fit
            # Pipeline (DatetimeFeatures + CyclicalFeatures) tu sinh ra cac dac trung thoi gian
            avg = df_input[['pm25','pm10','so2','no2','co']].mean()
            exog_future = pd.DataFrame(
                {
                    'pm25': avg['pm25'],
                    'pm10': avg['pm10'],
                    'so2':  avg['so2'],
                    'no2':  avg['no2'],
                    'co':   avg['co'],
                    'AQI':  float(df_input['aqi'].mean()),
                },
                index=future_dates
            )

            # 4. Chuyen qua pipeline (tu dong them datetime features)
            exog_transformed = self.pipeline.transform(exog_future)

            # 5. Chi giu lai cac cot ma model can
            exog_transformed = exog_transformed[self.metadata['exog_features']]

            # 6. Chay du bao thuc su (dung predict thay vi predict_interval)
            print(f"[Predictor] Dang du bao {steps} ngay tu mo hinh AI...")
            predictions = self.model.predict(
                steps=steps,
                last_window=last_window,
                exog=exog_transformed,
            )

            # 7. Dinh dang ket qua
            # skforecast ForecasterRnn tra ve DataFrame voi cot ['level', 'pred']
            result = []
            aqi_preds = predictions[predictions['level'] == 'AQI']['pred'].values.flatten()
            if len(aqi_preds) == 0:
                aqi_preds = predictions['pred'].values.flatten()

            for i in range(steps):
                val   = float(aqi_preds[i])
                ratio = val / float(history_values[-1]) if history_values[-1] > 0 else 1
                result.append({
                    "date":      future_dates[i].strftime("%d-%b"),
                    "AQI":       int(val),
                    "AQI_lower": int(val * 0.9),
                    "AQI_upper": int(val * 1.1),
                    "PM25": round(avg['pm25'] * ratio, 1),
                    "PM10": round(avg['pm10'] * ratio, 1),
                    "CO":   round(avg['co']   * ratio, 1),
                    "NO2":  round(avg['no2']  * ratio, 1),
                    "SO2":  round(avg['so2']  * ratio, 1),
                    "is_forecast": True
                })
            print(f"[Predictor] Du bao thanh cong! AQI ngay dau: {result[0]['AQI']}")
            return result

        except Exception as e:
            print(f"[Predictor] Loi: {e}")
            import traceback; traceback.print_exc()
            return None

predictor = AQIPredictor()
