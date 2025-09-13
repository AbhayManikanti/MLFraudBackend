# filepath: /anti-credit-card-fraud-backend/anti-credit-card-fraud-backend/src/main.py
# main.py
import joblib
import pandas as pd
import numpy as np
import shap
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any

# --- App & Middleware Setup ---
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

# --- Load Assets at Startup ---
try:
    full_dataset = pd.read_csv('creditcard.csv')
    model = joblib.load('best_xgb_model.joblib')
    scaler = joblib.load('scaler.joblib')
    model_features = scaler.get_feature_names_out()
    explainer = shap.TreeExplainer(model)
except FileNotFoundError:
    raise RuntimeError("Ensure required files are present: creditcard.csv, best_xgb_model.joblib, scaler.joblib")

# --- Pydantic Models ---
class Transaction(BaseModel):
    V1: float; V2: float; V3: float; V4: float; V5: float; V6: float; V7: float; V8: float; V9: float;
    V10: float; V11: float; V12: float; V13: float; V14: float; V15: float; V16: float; V17: float;
    V18: float; V19: float; V20: float; V21: float; V22: float; V23: float; V24: float;
    V25: float; V26: float; V27: float; V28: float; Amount: float

class FeatureImportance(BaseModel):
    feature: str
    importance: float
    impact_on_fraud: str

class PredictionResponse(BaseModel):
    is_fraud: bool
    fraud_probability: float
    top_features: List[FeatureImportance]

# --- Internal Helper Function for Prediction Logic ---
def get_prediction_with_explanation(transaction_df: pd.DataFrame) -> Dict:
    """A helper function to avoid duplicating prediction logic."""
    input_df = transaction_df[model_features]
    scaled_data = scaler.transform(input_df)
    
    prediction = model.predict(scaled_data)[0]
    probability = model.predict_proba(scaled_data)[0][1]

    shap_values = explainer.shap_values(scaled_data)
    abs_shap_values = np.abs(shap_values[0])
    total_impact = np.sum(abs_shap_values)
    feature_importances = (abs_shap_values / total_impact) * 100 if total_impact > 0 else abs_shap_values

    top_indices = np.argsort(feature_importances)[-5:][::-1]
    
    top_features_list = [
        FeatureImportance(
            feature=model_features[i],
            importance=float(round(feature_importances[i], 2)),
            impact_on_fraud='INCREASES' if shap_values[0][i] > 0 else 'DECREASES'
        ).dict()  # FIX: Convert each Pydantic object to a dictionary for JSON serialization
        for i in top_indices
    ]

    return {
        "is_fraud": bool(prediction == 1),
        "fraud_probability": float(round(probability, 4)),
        "top_features": top_features_list
    }

# --- API Endpoints ---
@app.get("/random_transaction")
def get_random_transaction(transaction_type: str = "any") -> Dict[str, Any]:
    if transaction_type == "legitimate":
        subset = full_dataset[full_dataset['Class'] == 0]
    elif transaction_type == "fraud":
        subset = full_dataset[full_dataset['Class'] == 1]
    else:
        subset = full_dataset
    
    random_row = subset.sample(1)
    transaction_data = random_row.drop('Class', axis=1).to_dict(orient='records')[0]
    actual_class = "Fraud" if random_row['Class'].iloc[0] == 1 else "Legitimate"
    
    return {"transaction": transaction_data, "actual_class": actual_class}


@app.post("/predict_original", response_model=PredictionResponse)
def predict_original_fraud(transaction: Transaction):
    input_df = pd.DataFrame([transaction.dict()])
    return get_prediction_with_explanation(input_df)

# --- WebSocket Endpoint for Live Feed ---
@app.websocket("/ws/live_feed")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("WebSocket client connected")
    try:
        while True:
            await asyncio.sleep(3)
            random_row = full_dataset.sample(1)
            transaction_data = random_row.drop('Class', axis=1)
            actual_class = "Fraud" if random_row['Class'].iloc[0] == 1 else "Legitimate"
            prediction_result = get_prediction_with_explanation(transaction_data)
            response_data = {
                "transaction": transaction_data.to_dict(orient='records')[0],
                "prediction": prediction_result,
                "actual_class": actual_class
            }
            await websocket.send_json(response_data)
    except WebSocketDisconnect:
        print("WebSocket client disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")