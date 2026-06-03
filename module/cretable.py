from sqlalchemy import Integer,Column,String,Date,ForeignKey,Float
from database import base

class data(base):
    __tablename__="expelog"
    Id=Column(Integer,primary_key=True,autoincrement=True)
    name=Column(String(78))
    email=Column(String(78))
    password=Column(String(67))
    
class exp(base):
    __tablename__="expense"
    id=Column(Integer,autoincrement=True,primary_key=True)  
    user_id=Column(Integer,ForeignKey("expelog.Id"))
    amount=Column(Float)
    category=Column(String(89))
    date=Column(Date)
    description=Column(String(78))
    
class limit(base):
    __tablename__="budget"
    id=Column(Integer,primary_key=True, autoincrement=True)    
    user_id=Column(Integer,ForeignKey("expelog.Id"))
    limits=Column(Integer)
    
    
    