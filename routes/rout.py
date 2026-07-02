from fastapi import Request,Depends,APIRouter,Form,requests,responses
from sqlalchemy import func
from authes.oauth import verify
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from module.cretable import data ,exp,limit
from fastapi.responses import HTMLResponse,RedirectResponse
from datetime import date
from database import SessionLocal
from authes.auth import create
from werkzeug.security import generate_password_hash,check_password_hash
templates=Jinja2Templates(directory="templates")
app=APIRouter()

def getdb():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()    


@app.get("/",response_class=HTMLResponse)
def start(request:Request,db:Session=Depends(getdb)):
    return templates.TemplateResponse(request,"home.html")

@app.get("/sign",response_class=HTMLResponse)
def sign(request:Request):
    return templates.TemplateResponse(request,"sign.html")
    
@app.post("/sign",response_class=HTMLResponse)
def signin(request:Request,name:str=Form(...),email:str=Form(...),password:str=Form(...),db:Session=Depends(getdb)): 
    generate=generate_password_hash(password)
    user=data(name=name,email=email,password=generate)   
    exist=db.query(data).filter(data.email==email).all()
    if exist:
        return templates.TemplateResponse(request,"home.html",{"msg":"Account Already exist"})
    db.add(user)
    db.commit()
    db.refresh(user)
    return RedirectResponse("/login",status_code=303) 
    
@app.get("/login",response_class=HTMLResponse)
def log(request:Request):
    return templates.TemplateResponse(request,"login.html")

@app.post("/login",response_class=HTMLResponse)
def login(request:Request,email:str=Form(...),password:str=Form(...),db:Session=Depends(getdb)) :
    
    check=db.query(data).filter(data.email==email).first()
    if not check:
        return templates.TemplateResponse(request,"login.html",{ "msg":"User not found"})
    if not check_password_hash(check.password,password):
        return templates.TemplateResponse(request,"login.html",{"msg":"Password Is Wrong"})
    if check:
        token=create(data={
        "ID":check.Id,
        "email":check.email,
          })
        resp=RedirectResponse("/menu",status_code=303)
        resp.set_cookie(key="tokens",
                    value=token,
                    httponly=True)
        return resp 
      
@app.get("/menu", response_class=HTMLResponse)
def menus(request:Request ,db:Session=Depends(getdb),user=Depends(verify)):

    user_id = user["ID"]
    if not user_id:
        return RedirectResponse("/login", status_code=303)
    
    check=db.query(limit).filter(limit.user_id==user_id).first()
    if check:
        bud=check.limits
    else :
        bud=0
    total=db.query(func.sum(exp.amount)).filter(exp.user_id==user_id).first()
    
    return templates.TemplateResponse(request,"menu.html",{"balance":total ,"budget":bud})

@app.post("/setbudget" ,response_class=HTMLResponse)
def set(request:Request ,ranges:int=Form(...),db:Session=Depends(getdb),user=Depends(verify)):
    user_id=user["ID"]
    check=db.query(limit).filter(limit.user_id==user_id).first()
  
    if check:
        check.limit=ranges
        
    else:
        sets=limit(
                   user_id=user_id,
                   limits=ranges)    
    
        db.add(sets)
    db.commit()
    
        
    return RedirectResponse("/menu",status_code=303)
@app.get("/search", response_class=HTMLResponse)
def search(
    request: Request,
    search: str = "",
    db: Session = Depends(getdb),
    user=Depends(verify)
):

    user_id =user["ID"]

    finds = db.query(exp).filter(
        exp.user_id == user_id,
        exp.category==search or  exp.description==search ).all()

    

    return templates.TemplateResponse(
        request,
        "search.html",
        {"finds": finds,"msg":"NOt Found"}
    )
    
    
@app.get("/category",response_class=HTMLResponse)
def cate(request:Request,db:Session=Depends(getdb),user=Depends(verify)):
    user_id=user["ID"]
    if user_id:
        catelogs=db.query(exp.category,func.sum(exp.amount)).filter(exp.user_id==user_id).group_by(exp.category).all()
        return templates.TemplateResponse(request,"category.html",{"cate":catelogs})
    
@app.get("/Add",response_class=HTMLResponse)
def add(request:Request,user=Depends(verify)):
    user_id=user["ID"]
    if user_id:
      return templates.TemplateResponse(request,"add.html")

@app.post("/Add",response_class=HTMLResponse)
def adding(request:Request,amount:float=Form(...),category:str=Form(...),date:date=Form(...),description:str=Form(...),db:Session=Depends(getdb),user=Depends(verify)):
    user_id=user["ID"]
    all_amt=db.query(limit).filter(limit.user_id==user_id).first()
    total=db.query(func.sum(exp.amount)).filter(exp.user_id==user_id).scalar() or 0
    new_total=total+amount
    
    
    if all_amt and new_total>all_amt.limits:
        return templates.TemplateResponse(request,"add.html",{"msg":"Budget Limit Exceded"})    
    user=exp(amount=amount,category=category,date=date,description=description,user_id=user_id) 
    db.add(user)
    db.commit()
    db.refresh(user)  
    return templates.TemplateResponse(request,"add.html",{"msg":"Added Succesfully"})
    
    

@app.get("/view",response_class=HTMLResponse)
def view(request:Request,db:Session=Depends(getdb),user=Depends(verify)):
    user_id=user["ID"]
    valid=db.query(exp).filter(exp.user_id==user_id).all()
    if valid:
        return templates.TemplateResponse(request,"view.html",{"users":valid})
    if not valid:
        return "not found"
     
@app.get("/edit/{id}",response_class=HTMLResponse)
def view(request:Request,id:int,db:Session=Depends(getdb),user=Depends(verify)):
    user_id=user["ID"]
    valid=db.query(exp).filter(exp.user_id==user_id).first()
    if valid:
        return templates.TemplateResponse(request,"edit.html",{"users":valid})
    if not valid:
        return "not found"

@app.post("/change/{id}",response_class=HTMLResponse)
def editt(request:Request, amount:float=Form(...),category:str=Form(...),date:date=Form(...),description:str=Form(...),db:Session=Depends(getdb),user=Depends(verify))  :
    user_id=user["ID"]
    edii=db.query(exp).filter(exp.user_id==user_id).first()   
    if edii:
        edii.amount=amount
        edii.category=category
        edii.date=date
        edii.description=description
        
        
        db.commit()
        db.refresh(edii)
        return templates.TemplateResponse(request,
            "edit.html",
            {
    
                "users": edii,
                "msg": "Expense Updated Successfully"
            }
        )
        
        
@app.get("/delete",response_class=HTMLResponse)
def dele(request:Request,db:Session=Depends(getdb),user=Depends(verify))  :
    user_id=user["ID"]
    validate=db.query(exp).filter(exp.user_id==user_id).all()
    if validate:
        return templates.TemplateResponse(request,"delete.html",{"users":validate})
    if not validate:
        return "Not Found"
            
@app.post("/Remove",response_class=HTMLResponse)
def rem(request:Request,db:Session=Depends(getdb),user=Depends(verify)):
    user_id=user["ID"]
    delete=db.query(exp).filter(exp.user_id==user_id).first()
    if delete:
       db.delete(delete)
       db.commit()
       print("deleted")
    
       return "Deleted Successfully"
    
    
    
    
@app.get("/logout")
def logout(request:Request):
    request.session.clear()
    return RedirectResponse("/login",status_code=303)    