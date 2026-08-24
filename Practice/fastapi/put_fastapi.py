import json
import uuid
from typing import Annotated, Literal, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field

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
    id: Annotated[str, Field(..., description="ID of the patient")]
    name: Annotated[str, Field(..., description="Name of the patient")]
    city: Annotated[str, Field(..., description="City of the patient")]
    age: Annotated[int, Field(..., gt=0, lt=120, description="Age of the patient")]
    gender: Annotated[Literal['male', 'female', 'other'], Field(..., description="Gender of Patient")]
    height: Annotated[float, Field(..., gt=0, description="Height of Patient in meters")]
    weight: Annotated[float, Field(..., gt=0, description="Weight of Patient in kg")]

class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None, description="Name of the patient")]
    city: Annotated[Optional[str], Field(default=None, description="City of the patient")]
    age: Annotated[Optional[int], Field(default=None, gt=0, description="Age of the patient")]
    gender: Annotated[Optional[Literal['male', 'female', 'other']], Field(default=None, description="Gender of Patient")]
    height: Annotated[Optional[float], Field(default=None, gt=0, description="Height of Patient in meters")]
    weight: Annotated[Optional[float], Field(default=None, gt=0, description="Weight of Patient in kg")]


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
def update_patient(patient_id: str, patient_update: PatientUpdate):

    data = load_data()
    #I am having an data utility function that will read the data from the JSON file
    # ab check lagange kya jo patient_id h wo data main h ya nhi
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')

    existing_patient_info = data[patient_id]
    #isme ek object ko dictionary main convert kr rhe h
    updated_patient_info = patient_update.model_dump(exclude_unset=True)
    # ye krta kya h?? basically only the fields which are set to true will only 
    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value   
    #ab hum is dictionary ka pydantic object banayenge jisse ek naya pydantic process bnega and us object ke pass updated bmi and verdict honge hmare weight and height ke according
    existing_patient_info['id'] = patient_id
    patient_pydantic_object = Patient(**existing_patient_info)
    #abhi object bna gya and fir se dictionary bnanai h ab
    existing_patient_info = patient_pydantic_object.model_dump(exclude='id')
    # This above loop is responsible for updating the key, value pairs of existing patients
    # into the existing data 
    data[patient_id] = existing_patient_info 

    save_data(data)

    return JSONResponse(status_code=200, content={'message' : 'Patient Updated'})

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')

    del data[patient_id]
    
    save_data(data)
    return JSONResponse(status_code=200, content={   'message': 'Patient deleted successfully' })