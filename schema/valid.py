
from pydantic import BaseModel
from datetime import date
class data(BaseModel):
    id:int
    name:str
    email:str
    password:str
    
class expense(BaseModel):
    id:int
    user_id:int
    amount:float
    category:str
    date:date
    description:str   
class   budget(BaseModel):
    id:int
    limits:str  
     