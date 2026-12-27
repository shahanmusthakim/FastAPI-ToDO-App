from fastapi import HTTPException,APIRouter,Depends
from pydantic import BaseModel
from datetime import timedelta,datetime,timezone
from sqlalchemy.orm import Session
from models import Todos
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from typing import Annotated
from database import SessionLocal
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import jwt
from router.auth import get_current_user

router=APIRouter()
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency=Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]

@router.get('/admin/todo')
def view_all(user:user_dependency,db:db_dependency):
    if user is None or user.get('role')!='admin':            
        raise HTTPException(status_code=401,detail='Authenticated failed')
    return db.query(Todos).all()

@router.delete('/admin/delete/{view_id}')
def delete_todo_by_admin(user:user_dependency,db:db_dependency,view_id:int):
    if user is None or user.get('role')!='admin':
        raise HTTPException(status_code=401,detail='Authenticated failed')
        
    todo= db.query(Todos).filter(Todos.id==view_id).first()
    if todo is None:
        raise HTTPException(status_code=404,detail="To Do not found")
    db.query(Todos).filter(Todos.id==view_id).delete()
    db.commit()
    return JSONResponse(status_code=200,content={'message':"To Do delete successfully"})