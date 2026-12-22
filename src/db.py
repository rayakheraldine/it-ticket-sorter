import sqlalchemy as db
from dotenv import load_dotenv
import os

load_dotenv()            
user=os.getenv("POSTGRES_USER")
password=os.getenv("POSTGRES_PASSWORD")
db_name=os.getenv("POSTGRES_DB")


engine = db.create_engine(
    f"postgresql+psycopg://{user}:{password}@localhost:5432/{db_name}"
)