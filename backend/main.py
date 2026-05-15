import os
from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import engine, get_db, Base
from db_models import HeartPrediction as DBHeartPrediction, DiabetesPrediction as DBDiabetesPrediction

# Create DB tables
Base.metadata.create_all(bind=engine)
import joblib
import numpy as np
import pandas as pd
from tensorflow.keras.models import load_model
from dotenv import load_dotenv
import google.generativeai as genai
import PIL.Image
import io

load_dotenv()
genai.configure(api_key=os.environ.get("GEMINI_API_KEY", ""))

app = FastAPI(title="Disease Prediction API")

# Setup CORS to allow Next.js frontend to communicate
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict to your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Models
try:
    heart_model = load_model("models/heart_dnn.keras")
    heart_scaler = joblib.load("models/heart_scaler.pkl")
    diabetes_model = load_model("models/diabetes_dnn.keras")
    diabetes_scaler = joblib.load("models/diabetes_scaler.pkl")
    print("Models loaded successfully.")
except Exception as e:
    print(f"Error loading models. Run train_models.py first. Error: {e}")

# Data Models for Request Validation
class HeartDiseaseInput(BaseModel):
    age: float
    sex: int # 1 = male, 0 = female
    cp: int # Chest pain type (1-4)
    trestbps: float # Resting blood pressure
    chol: float # Serum cholesterol
    fbs: int # Fasting blood sugar > 120 (1=true, 0=false)
    restecg: int # Resting ECG results (0-2)
    thalach: float # Maximum heart rate achieved
    exang: int # Exercise induced angina (1=yes, 0=no)
    oldpeak: float # ST depression induced by exercise
    slope: int # Slope of peak exercise ST segment (1-3)
    ca: int # Number of major vessels colored by fluoroscopy (0-3)
    thal: int # 3 = normal; 6 = fixed defect; 7 = reversible defect

class DiabetesInput(BaseModel):
    pregnancies: int
    glucose: float
    blood_pressure: float
    skin_thickness: float
    insulin: float
    bmi: float
    diabetes_pedigree: float
    age: int

@app.get("/")
def read_root():
    return {"message": "Disease Prediction API is running"}

@app.post("/extract/heart")
async def extract_heart_report(file: UploadFile = File(...)):
    if not os.environ.get("GEMINI_API_KEY"):
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured in backend/.env")

    try:
        content = await file.read()
        image = PIL.Image.open(io.BytesIO(content))
        
        # Configure Gemini 2.5 Flash
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = """
        You are a medical data extraction assistant. I am providing an image of a clinical heart report.
        Extract the following fields and return ONLY a valid JSON object. 
        If a field is missing, estimate it as null or omit it, but try your best to find it.
        The JSON keys must be strictly these:
        - "age" (number)
        - "sex" (1 for male, 0 for female)
        - "cp" (Chest pain type: 0: Typical Angina, 1: Atypical Angina, 2: Non-anginal, 3: Asymptomatic)
        - "trestbps" (Resting blood pressure, number)
        - "chol" (Serum cholesterol mg/dl, number)
        - "fbs" (Fasting blood sugar > 120 mg/dl, 1=true, 0=false)
        - "restecg" (Resting ECG: 0: Normal, 1: ST-T abnormality, 2: LV hypertrophy)
        - "thalach" (Maximum heart rate achieved, number)
        - "exang" (Exercise induced angina, 1=yes, 0=no)
        - "oldpeak" (ST depression, number)
        - "slope" (Slope of peak exercise ST segment: 0: Upsloping, 1: Flat, 2: Downsloping)
        - "ca" (Number of major vessels colored by fluoroscopy: 0 to 4)
        - "thal" (0: Normal, 1: Fixed Defect, 2: Reversible Defect, 3: Other)
        """
        
        response = model.generate_content(
            [prompt, image], 
            generation_config={"response_mime_type": "application/json"}
        )
        
        import json
        data = json.loads(response.text)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process image: {str(e)}")

@app.post("/predict/heart")
def predict_heart_disease(data: HeartDiseaseInput, db: Session = Depends(get_db)):
    try:
        # The frontend uses 0-indexed values for enums, but the UCI dataset uses 1-indexed or specific specific numbers
        mapped_cp = data.cp + 1  # UI (0-3) -> UCI (1-4)
        mapped_slope = data.slope + 1  # UI (0-2) -> UCI (1-3)
        
        # Thal: UI (0: Normal, 1: Fixed, 2: Reversible) -> UCI (3: Normal, 6: Fixed, 7: Reversible)
        thal_map = {0: 3, 1: 6, 2: 7, 3: 3} 
        mapped_thal = thal_map.get(data.thal, 3)

        # Prepare data array matching the training feature order
        features_dict = {
            "age": [data.age], "sex": [data.sex], "cp": [mapped_cp], "trestbps": [data.trestbps], 
            "chol": [data.chol], "fbs": [data.fbs], "restecg": [data.restecg], 
            "thalach": [data.thalach], "exang": [data.exang], "oldpeak": [data.oldpeak], 
            "slope": [mapped_slope], "ca": [data.ca], "thal": [mapped_thal]
        }
        features = pd.DataFrame(features_dict)

        # Scale features
        features_scaled = heart_scaler.transform(features)

        # Predict with Keras Deep Neural Network
        raw_probability = float(heart_model.predict(features_scaled, verbose=0)[0][0])
        
        # Apply Temperature Scaling to soften the DNN's extreme overconfidence (e.g. 99% -> 80%)
        # This keeps the probabilities 'balanced' and visually friendly for the frontend UI.
        import math
        raw_probability = max(0.0001, min(0.9999, raw_probability)) # Prevent math domain errors
        logit = math.log(raw_probability / (1 - raw_probability))
        temperature = 1.2 # T=1.2 (Minor softening, trusting the new Keras Label Smoothing)
        softened_logit = logit / temperature
        softened_probability = 1 / (1 + math.exp(-softened_logit))

        prediction = 1 if softened_probability > 0.5 else 0

        risk_level = "High Risk" if prediction == 1 else "Low Risk"
        
        # Save to database
        db_record = DBHeartPrediction(
            age=data.age, sex=data.sex, cp=data.cp, trestbps=data.trestbps,
            chol=data.chol, fbs=data.fbs, restecg=data.restecg, thalach=data.thalach,
            exang=data.exang, oldpeak=data.oldpeak, slope=data.slope, ca=data.ca,
            thal=data.thal, prediction=prediction, probability=softened_probability,
            risk_level=risk_level
        )
        db.add(db_record)
        db.commit()
        db.refresh(db_record)

        return {
            "id": db_record.id,
            "prediction": prediction,
            "probability": softened_probability,
            "risk_level": risk_level
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/diabetes")
def predict_diabetes(data: DiabetesInput, db: Session = Depends(get_db)):
    try:
        # Prepare data array matching the training feature order
        features_dict = {
            "Pregnancies": [data.pregnancies], "Glucose": [data.glucose], 
            "BloodPressure": [data.blood_pressure], "SkinThickness": [data.skin_thickness], 
            "Insulin": [data.insulin], "BMI": [data.bmi],
            "DiabetesPedigreeFunction": [data.diabetes_pedigree], "Age": [data.age]
        }
        features = pd.DataFrame(features_dict)

        # Scale features
        features_scaled = diabetes_scaler.transform(features)

        # Predict with Keras Deep Neural Network
        probability = float(diabetes_model.predict(features_scaled, verbose=0)[0][0])
        prediction = 1 if probability > 0.5 else 0

        risk_level = "High Risk" if prediction == 1 else "Low Risk"
        
        # Save to database
        db_record = DBDiabetesPrediction(
            pregnancies=data.pregnancies, glucose=data.glucose, 
            blood_pressure=data.blood_pressure, skin_thickness=data.skin_thickness,
            insulin=data.insulin, bmi=data.bmi, 
            diabetes_pedigree=data.diabetes_pedigree, age=data.age,
            prediction=prediction, probability=probability, risk_level=risk_level
        )
        db.add(db_record)
        db.commit()
        db.refresh(db_record)

        return {
            "id": db_record.id,
            "prediction": prediction,
            "probability": probability,
            "risk_level": risk_level
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history/heart")
def get_heart_history(db: Session = Depends(get_db)):
    records = db.query(DBHeartPrediction).order_by(DBHeartPrediction.created_at.desc()).all()
    return records

@app.get("/history/diabetes")
def get_diabetes_history(db: Session = Depends(get_db)):
    records = db.query(DBDiabetesPrediction).order_by(DBDiabetesPrediction.created_at.desc()).all()
    return records

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
