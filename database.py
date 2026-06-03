
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base,sessionmaker
data_url="mysql+pymysql://root:1234567@localhost/fastapi"

engine=create_engine(data_url)
SessionLocal=sessionmaker(bind=engine)
base=declarative_base()