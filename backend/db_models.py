from sqlalchemy import Column, Integer, Float, String, DateTime
from datetime import datetime
from database import Base

class HeartPrediction(Base):
    __tablename__ = "heart_predictions"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Inputs
    age = Column(Float)
    sex = Column(Integer)
    cp = Column(Integer)
    trestbps = Column(Float)
    chol = Column(Float)
    fbs = Column(Integer)
    restecg = Column(Integer)
    thalach = Column(Float)
    exang = Column(Integer)
    oldpeak = Column(Float)
    slope = Column(Integer)
    ca = Column(Integer)
    thal = Column(Integer)
    
    # Results
    prediction = Column(Integer)
    probability = Column(Float)
    risk_level = Column(String)

class DiabetesPrediction(Base):
    __tablename__ = "diabetes_predictions"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Inputs
    pregnancies = Column(Integer)
    glucose = Column(Float)
    blood_pressure = Column(Float)
    skin_thickness = Column(Float)
    insulin = Column(Float)
    bmi = Column(Float)
    diabetes_pedigree = Column(Float)
    age = Column(Integer)
    
    # Results
    prediction = Column(Integer)
    probability = Column(Float)
    risk_level = Column(String)
