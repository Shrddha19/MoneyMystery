from fastapi import FastAPI
from module.cretable import data
from database import engine,base
from schema.valid import BaseModel
from routes import rout
from fastapi.staticfiles import StaticFiles
base.metadata.create_all(bind=engine)
from starlette.middleware.sessions import SessionMiddleware



good=FastAPI()
good.add_middleware(
    SessionMiddleware,
    secret_key="shr"
)
good.mount("/static",StaticFiles(directory="static"),name="static")
good.include_router(rout.app)
