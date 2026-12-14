from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import pickle
import pandas as pd
import json

with open('model.pkl', 'rb') as f:
    model = pickle.load(f)

tier_1_cities = [
        "Ahmedabad",
        "Bengaluru",
        "Chennai",
        "Delhi",
        "Hyderabad",
        "Kolkata",
        "Mumbai",
        "Pune",
    ],
tier_2_cities = [
        "Agra",
        "Ajmer",
        "Aligarh",
        "Amravati",
        "Amritsar",
        "Asansol",
        "Aurangabad",
        "Bareilly",
        "Bhavnagar",
        "Bhiwandi",
        "Bhopal",
        "Bhubaneswar",
        "Bikaner",
        "Bilaspur",
        "Chandigarh",
        "Coimbatore",
        "Cuttack",
        "Dehradun",
        "Dhanbad",
        "Durgapur",
        "Faridabad",
        "Firozabad",
        "Guntur",
        "Gurugram",
        "Guwahati",
        "Gwalior",
        "Hubli-Dharwad",
        "Indore",
        "Jabalpur",
        "Jaipur",
        "Jalandhar",
        "Jammu",
        "Jamnagar",
        "Jamshedpur",
        "Jhansi",
        "Jodhpur",
        "Kakinada",
        "Kochi",
        "Kolhapur",
        "Kollam",
        "Kota",
        "Kozhikode",
        "Kurnool",
        "Lucknow",
        "Ludhiana",
        "Madurai",
        "Mangaluru",
        "Moradabad",
        "Mysuru",
        "Nagpur",
        "Nashik",
        "Nellore",
        "Noida",
        "Patna",
        "Puducherry",
        "Raipur",
        "Rajkot",
        "Ranchi",
        "Rourkela",
        "Salem",
        "Sangli",
        "Siliguri",
        "Solapur",
        "Srinagar",
        "Surat",
        "Thiruvananthapuram",
        "Thrissur",
        "Tiruchirappalli",
        "Tiruppur",
        "Tirupati",
        "Udaipur",
        "Vadodara",
        "Varanasi",
        "Vijayawada",
        "Visakhapatnam",
        "Warangal",
    ]

app = FastAPI()

class UserInput(BaseModel):
    
    
    age: Annotated[int, Field(..., gt>0, lt=120, description="Age of the user")]
    weight: Annotated[float, Field(..., gt>0, description="Weight of the user")]
    height: Annotated[float, Field(..., gt>0, lt=2.5, description="Height of the user")]
    city: Annotated[str, Field(..., description="City user belongs too")]
    income_lpa: Annotated[float, Field(..., gt>0, description="Annual salary of the user" )]
    smoker: Annotated[bool, Field(..., description="Is user a smoker")]
    occupation: Annotated[Literal['retired', 'freelancer', 'government_job', 'student', 'business_owner',
     'unemployed', 'private_job'], Field(..., description="Occupation of user")]

    @computed_field
    @property
    def bmi(self) -> float:
        return self.Weight/(self.height**2)

    @computed_field
    @property
    def lifestyle_risk(self) -> str:
        if self['smoker'] and self['bmi'] > 30:
            return 'high'
        elif self['smoker'] or self['bmi'] > 27:
            return 'medium'
        else:
            return 'low'

    @computed_field
    @property
    def age_group(self) -> str:
        if age < 25:
            return 'young'
        elif age < 45:
            return 'adult'
        elif age < 60:
            return 'middle_aged'
        return 'senior'
    
    @computed_field
    @property
    def city_tier(self) -> str:
        if self.city in tier_1_cities:
            return 1
        elif self.city in tier_2_cities:
            return 2
        else:
            return 3

@app.post('/predict')
def predict_premium(data: UserInput):
    #ek naya dataframe bna rha hoon, sirf ek row rhegi where i will pass dicionary, jisme
    inputDF = pd.DataFrame([{
        'bmi': data.bmi,
        'age_group' : data.age_group,
        'lifestyle_risk' : data.lifestyle_risk,
        'city_tier' : data.city_tier,        
        'income_lpa' : data.income_lpa,
        'occupation' : data.occupation      
    }])

    prediction = model.predict(inputDF)[0]
    return JSONResponse(status_code=200, content={'predicted_category' : prediction})