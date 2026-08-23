import json
import uuid
from typing import Annotated, Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field, Optional

# Literal is used that we can only take input mention in teh array/literal
# Annotated is used when we have to give more information regarding the variable like (data_type, the information regarding that variable)
# HTTPException is used that we should get readable errors with status code that will help the user to understand where is exactly th issue in the backend on the database or anywhere else. 
#JSONResponse it is used to return the output in the JSON format
# why we are using BaseModel? it is used to define the structure of the data which we are expecting from the user
# why we are using field? It is used to customize and add validation rules, metadata
# why we are using computed_field? it is used to calculate the value of a field based on the value of other fields

app = FastAPI()
# app is the object of FastAPI class
class Patient(BaseModel):
    name: str = Annotated(..., description="Name of the patient")
    city: str = Annotated(..., description="City of the patient")
    age: int = Annotated(..., description="Age of the patient")
    gender: Literal['male', 'female', 'other'] = Annotated(..., description="Gender of Patient")
    height: float = Annotated(..., gt=0, description="Height of Patient in meters")
    weight: float = Annotated(..., gt=0, description="Weight of Patient in kg")

class PatientUpdate(BaseModel):
    name: Annotated(Optional[str], description="Name of the patient")
    city: Annotated(Optional[str], description="City of the patient")
    age: Annotated(Optional[int], description="Age of the patient")
    gender: Annotated(Optional[Literal['male', 'female', 'other']], description="Gender of Patient")
    height: Annotated(Optional[float], gt=0, description="Height of Patient in meters")
    weight: Annotated(Optional[float], gt=0, description="Weight of Patient in kg")


    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)
# what is use of property, It is used to make function as a variable, Self: It is used to refer current instance of the class

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return 'underweight'
        elif 18.5 <= self.bmi < 25:
            return 'normal'
        elif 25 <= self.bmi < 30:
            return 'overweight'
        elif 30 <= self.bmi < 40:
            return 'obesity'
        else:
            return 'extreme obesity'

def load_data():
    try:
        with open('patients.json', 'r') as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_data(data):
    with open('patients.json', 'w') as file:
        json.dump(data, file, indent=4)
#json.dump is used in serialzing of the data into json and save it

@app.get('/')
def read_root():
    return {"message": "Welcome to the Patient API! Go to /docs to see the documentation."}

@app.post('/create')
def create_patient(patient: Patient):
    # Existing data ko load krenge
    data = load_data()
    
    # 1. Unique ID generate karenge
    new_id = str(uuid.uuid4())
    
    # 2. Patient ka data dictionary (JSON) format mein lenge
    patient_data = patient.model_dump()
    
    # 3. Naye generated ID ko JSON data mein daal denge
    patient_data["id"] = new_id
    
    # 4. Data dictionary mein new patient add karenge
    data[new_id] = patient_data
    
    # 5. Updated data ko file me save krenge
    save_data(data)
    
    # Response me new ID bhi return kr dete h
    return JSONResponse(status_code=201, content={"message": "Patient created successfully","id": new_id})

@app.put('/edit/{patient_id}')
def update_patient(patient_id: str, patient_update: PatientUpdate)