from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.ext.declarative import declarative_base

# SQLALCHEMY_DATABASE_URL = "sqlite:///./todoApp.db" --SQLite
# SQLALCHEMY_DATABASE_URL = "postgresql://postgres:password@localhost/database_name" --PostgreSQL
# SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:password@127.0.0.1:3306/database_name" --mysql
SQLALCHEMY_DATABASE_URL = "postgresql://postgres.idedracuvgdavmwvvmzs:242134019!!pw@aws-1-eu-west-1.pooler.supabase.com:5432/postgres"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL
    # ,connect_args={"check_same_thread": False} ##-- for SQLite 
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()