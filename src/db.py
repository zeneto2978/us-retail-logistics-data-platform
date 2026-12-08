from sqlalchemy import create_engine

DB_USER = "postgres"
DB_HOST = "localhost"
DB_PORT = 5435
DB_NAME = "retail_db"

DATABASE_URL = f"postgresql+psycopg://{DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

def get_engine():
    return create_engine(DATABASE_URL)