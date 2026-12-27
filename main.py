from fastapi import FastAPI,Depends,HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import models 
from pydantic import BaseModel,Field
from models import Todos,Users
from typing import Annotated
from database import engine,SessionLocal
from typing import Optional
from router import auth,admin
from router.auth import get_current_user
app=FastAPI()

models.Base.metadata.create_all(bind=engine)
app.include_router(auth.router)
app.include_router(admin.router)

class Todo(BaseModel):
    title:str
    description:str=Field(max_length=100)
    priority:int=Field(gt=0,lt=6)
    completed:bool

    
class updated_Todo(BaseModel):
    title:Optional[str]=Field(default=None)
    description:Optional[str]=Field(max_length=100,default=None)
    priority:Optional[int]=Field(gt=0,lt=6,default=None)
    completed:Optional[bool]=Field(default=None)

    
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency=Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]

@app.get('/')
def view_Todo(user:user_dependency,db:db_dependency):
    if user is None:
            raise HTTPException(status_code=401,detail='Authenticated failed')
    return db.query(Todos).filter(user.get('id')==Todos.owner_id).all()

@app.get('/view/{view_id}')
def view_todo(user:user_dependency,db:db_dependency,view_id:int):
    if user is None:
        raise HTTPException(status_code=401,detail='Authenticated failed')
    specific_todo= db.query(Todos).filter(user.get('id')==Todos.owner_id).filter(Todos.id==view_id).first()
    if specific_todo is not None:
        return specific_todo
    else:
        raise HTTPException(404,detail='To Do Not found')

@app.post('/create')
def create_todo(user:user_dependency,db:db_dependency,new_todo:Todo):
    
    if user is None:
        raise HTTPException(status_code=401,detail='Authenticated failed')

    
    todo_model=Todos(**new_todo.model_dump(),owner_id=user.get('id'))
    db.add(todo_model)
    db.commit()
    return JSONResponse(status_code=201,content={'message':'To Do create successfully'})


@app.put('/edit/{view_id}')
def edit_todo(user:user_dependency,db:db_dependency,view_id:int,todoupdate:updated_Todo):
    if user is None:
            raise HTTPException(status_code=401,detail='Authenticated failed')
    
    todo= db.query(Todos).filter(user.get('id')==Todos.owner_id).filter(Todos.id==view_id).first()
    if todo is None:
        raise HTTPException(status_code=404,detail="To Do not found")
    
    updated_data=todoupdate.model_dump(exclude_unset=True)
    for key,value in updated_data.items():
        setattr(todo,key,value)
    db.commit()
    return JSONResponse(status_code=200,content={'message':"To Do updated  successfully"})



@app.delete('/delete/{view_id}')
def delete_todo(user:user_dependency,db:db_dependency,view_id:int):
    if user is None:
        raise HTTPException(status_code=401,detail='Authenticated failed')
        
    todo= db.query(Todos).filter(user.get('id')==Todos.owner_id).filter(Todos.id==view_id).first()
    if todo is None:
        raise HTTPException(status_code=404,detail="To Do not found")
    db.query(Todos).filter(user.get('id')==Todos.owner_id).filter(Todos.id==view_id).delete()
    db.commit()
    return JSONResponse(status_code=200,content={'message':"To Do delete successfully"})


@app.get('/user')
def view_user(user:user_dependency,db:db_dependency):
    if user is None:
            raise HTTPException(status_code=401,detail='Authenticated failed')
    return db.query(Users).filter(user.get('id')==Users.id).first()
