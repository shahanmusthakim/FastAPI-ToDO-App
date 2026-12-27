from fastapi import HTTPException,APIRouter,Depends
from pydantic import BaseModel,Field
from datetime import timedelta,datetime,timezone
from sqlalchemy.orm import Session
from models import Users
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from typing import Annotated,Optional
from database import SessionLocal
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import jwt

router=APIRouter()

SECRET_KEY='c339b935bc495ce0e03964dc8bca199a24f3ebb78756aad807f27a5ed47c28a0'
ALGORITHM='HS256'


OAUTH2_Bearer=OAuth2PasswordBearer(tokenUrl='login')

bcrypt_context=CryptContext(schemes=['bcrypt'],deprecated='auto')

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_access_token(username:str,user_id:int,role:str,expires_delta:timedelta):
    encode={'sub':username,'id':user_id,'role':role}
    expires=datetime.now(timezone.utc)+expires_delta
    encode.update({'exp':expires})
    return jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)

def get_current_user(token:Annotated[str,Depends(OAUTH2_Bearer)]):
    payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
    username:str=payload.get('sub')
    user_id:int=payload.get('id')
    role:str=payload.get('role')
    if username is None or user_id is None:
        raise HTTPException(status_code=404,detail='User  not found')
    return {'username':username,'id':user_id,'role':role}

def Authenticate_user(username,password,db):
    user=db.query(Users).filter(Users.username==username).first()
    if user is  None:
        return False
    if bcrypt_context.verify(password,user.hash_password):
        return user
    return False

db_dependency=Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]

class create_Users(BaseModel):
    email: str
    username: str
    firstname: str
    lastname: str
    password: str
    role: str
    phone_number:str

class updated_user(BaseModel):
    email:Optional[str]=Field(default=None)
    username:Optional[str]=Field(default=None)
    firstname:Optional[str]=Field(default=None)
    lastname:Optional[str]=Field(default=None)
    phone_number:Optional[str]=Field(default=None)

class update_password(BaseModel):
    current_password:str
    new_password:str



@router.post('/createuser')
def create_user(db:db_dependency,new_user:create_Users):
    newU=Users(
        email=new_user.email,
        username=new_user.username,
        firstname=new_user.firstname,
        lastname=new_user.lastname,
        hash_password=bcrypt_context.hash(new_user.password),
        role=new_user.role,
        phone_number=new_user.phone_number
    )
    db.add(newU)
    db.commit()
    return JSONResponse(status_code=201,content=({'massege' :'New user create successfully'}))

@router.post('/login')
def login_user(db:db_dependency,form_data:Annotated[OAuth2PasswordRequestForm,Depends()]):
    user=Authenticate_user(form_data.username,form_data.password,db)
    if not user:
        raise HTTPException(status_code=401,detail='Authenticated failed')
    token=create_access_token(user.username,user.id,user.role,timedelta(minutes=30))
    return {'access_token':token,'token_type' : 'bearer'}

@router.put('/edituser/')
def edit_user(user:user_dependency,db:db_dependency,userUpdate:updated_user):
    if user is None:
            raise HTTPException(status_code=401,detail='Authenticated failed')
    
    user= db.query(Users).filter(user.get('id')==Users.id).first()

    updated_data=userUpdate.model_dump(exclude_unset=True)
    for key,value in updated_data.items():
        setattr(user,key,value)
    db.commit()
    return JSONResponse(status_code=200,content={'message':"user updated  successfully"})


       
@router.put('/changepassword/')
def change_Password(user:user_dependency,db:db_dependency,passwordUpdate:update_password):
    if user is None:
        raise HTTPException(status_code=401,detail='Authenticated failed')
    
    user=db.query(Users).filter(user.get('id')==Users.id).first()

    if not bcrypt_context.verify(passwordUpdate.current_password,user.hash_password):
        raise HTTPException(status_code=401,detail='wrong password')

    user.hash_password=bcrypt_context.hash(passwordUpdate.new_password)
    db.add(user)
    db.commit()
    return JSONResponse(status_code=200,content={'message':"Password updated  successfully"})
       