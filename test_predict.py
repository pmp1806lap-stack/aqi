import traceback
from backend.predictor import predictor
try:
    res = predictor.predict({})
    print("RESULT:", res)
except Exception as e:
    traceback.print_exc()
