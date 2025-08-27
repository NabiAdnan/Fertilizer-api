from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from enum import Enum
import joblib
import numpy as np
import pandas as pd

# Load the trained model pipeline (with preprocessing included)
model = joblib.load("fert_model_compat.pkl")



# Define Enums for validation
class SoilType(str, Enum):
    Clay = "Clay"
    Sandy = "Sandy"
    Loamy = "Loamy"
    Black = "Black"
    Red = "Red"
    @classmethod
    def _missing_(cls, value):
        for member in cls:
            if member.value.lower() == value.lower():
                return member
        raise ValueError(f"{value} is not a valid SoilType")

class CropType(str, Enum):
    Rice = "rice"
    Wheat = "wheat"
    Maize = "maize"
    Jute = "jute"
    Cotton = "cotton"
    Coconut = "coconut"
    Papaya = "papaya"
    Orange = "orange"
    Apple = "apple"
    Muskmelon = "muskmelon"
    Watermelon = "watermelon"
    Grapes = "grapes"
    Mango = "mango"
    Banana = "banana"
    Pomegranate = "pomegranate"
    Lentil = "lentil"
    Blackgram = "blackgram"
    Mungbean = "mungbean"
    Mothbeans = "mothbeans"
    Pigeonpeas = "pigeonpeas"
    Kidneybeans = "kidneybeans"
    Chickpea = "chickpea"
    Coffee = "coffee"
    Barley = "barley"
    Bajra = "bajra"
    Ragi = "ragi"
    Jowar = "jowar"
    Mustard = "mustard"
    Groundnut = "groundnut"
    Soybean = "soybean"
    Sunflower = "sunflower"
    Sesame = "sesame"
    Potato = "potato"
    Tomato = "tomato"
    Onion = "onion"
    Brinjal = "brinjal"
    Guava = "guava"
    Lemon = "lemon"
    Litchi = "litchi"
    Sugarcane = "sugarcane"
    Tea = "tea"
    Tobacco = "tobacco"
    # Add more as per your dataset

    @classmethod
    def _missing_(cls, value):
        for member in cls:
            if member.value.lower() == value.lower():
                return member
        raise ValueError(f"{value} is not a valid CropType")

# Input data schema
class FertilizerRequest(BaseModel):
    Soil_Type: SoilType
    Crop_Type: CropType
    temparature: float
    humidity: float
    Moisture: float
    N: int
    P: int
    K: int

# Create FastAPI app
app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Fertilizer Recommendation API is running."}

@app.post("/predict")
def predict_fertilizer(data: FertilizerRequest):
    try:
        # Option 1: if your model handles preprocessing (strings allowed)
        input_dict = {
            "Soil_Type": [data.Soil_Type.value],
            "Crop_Type": [data.Crop_Type.value],
            "temparature": [data.temparature],
            "humidity": [data.humidity],
            "Moisture": [data.Moisture],
            "N": [data.N],
            "P": [data.P],
            "K": [data.K]
        }

        # Option 2: if your model requires encoded inputs
        # soil_encoded = soil_encoder.transform([data.Soil_Type.value])[0]
        # crop_encoded = crop_encoder.transform([data.Crop_Type.value])[0]
        # input_data = [[soil_encoded, crop_encoded, data.Temparature, data.Humidity, data.Moisture, data.N, data.P, data.K]]
        input_df = pd.DataFrame(input_dict)

        prediction = model.predict(input_df)
        fert_dict = {
        1: 'Urea',
        2: 'DAP',
        3: '14-35-14',
        4: '28-28',
        5: '17-17-17',
        6: '20-20',
        7: '10-26-26'
        }

        recommended_fert = fert_dict.get(int(prediction[0]), "unknown")


        return {
            "fertilizer": recommended_fert
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
