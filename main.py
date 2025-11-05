
from typing import Union, AsyncGenerator
from fastapi import FastAPI, HTTPException, Depends
from contextlib import asynccontextmanager

#importo sqlitemodel 
from sqlmodel import SQLModel, Session, select
from app.users.models import User, create_tables, engine, get_session
from utilities.security.security import get_password_hash, verify_password

#importo pydantic
from pydantic import BaseModel


#user model
class UserModel(BaseModel):
    name: str
    email: str
    password: str   

#user login model
class UserLoginModel(BaseModel):
    email: str
    password: str   


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Esta funcion se ejecuta al inicio y al final de la aplicacion"""
    try:
        print("Iniciando la aplicacion")
        create_tables()
        yield
    except Exception as e:
        print(e)
        engine.close()
        raise HTTPException(status_code=500, detail="Error al iniciar la aplicacion")
    finally:
        engine.close()


app = FastAPI(lifespan=lifespan)

@app.get("/")
async def read_root():
    return {"message": "Hello World"}


@app.get("/items/{item_id}")
async def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}



@app.post("/login")
async def login(*, session: Session = Depends(get_session), user: UserLoginModel):
    user_data = session.exec(select(User).where(User.email == user.email)).first()
    if not user_data:
        raise HTTPException(status_code=400, detail="Invalid email or password")
    if not verify_password(user.password, user_data.password):
        raise HTTPException(status_code=400, detail="Invalid email or password")
    return {
        "message": "Login successful",
        "body": {
            "id": user_data.id,
            "name": user_data.name,
            "email": user_data.email,
            "created_at": user_data.created_at.isoformat() if user_data.created_at else None
        }
    }


@app.post("/users")
async def create_user(*, session: Session = Depends(get_session), user: UserModel):
    await validate_user_data(session, user.email, user.name)
    await validate_user(user)
    
    # get_password_hash ya maneja la validación y truncamiento del password
    hashed_password = get_password_hash(user.password)
    
    new_user = User(name=user.name, email=user.email, password=hashed_password)
    
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    
    return {
        "message": "User created successfully",
        "body": {
            "id": new_user.id,
            "name": new_user.name,
            "email": new_user.email,
            "created_at": new_user.created_at.isoformat() if new_user.created_at else None
        }
    }


async def validate_user(user: UserModel):
    if not user.name or not user.email or not user.password:
        raise HTTPException(status_code=400, detail="Missing required fields")
    return user


async def validate_user_data(session: Session, email: str, user: str):
    email = session.exec(select(User).where(User.email == email)).first()
    if email:
        raise HTTPException(status_code=400, detail="Email already exists, please try again with a different email")
    user = session.exec(select(User).where(User.name == user)).first()
    if user:
        raise HTTPException(status_code=400, detail="User already exists, please try again with a different user")
    return True


#### get user list
@app.get("/users")
async def get_user_list(*, session: Session = Depends(get_session)):
    users = session.exec(select(User)).all()
    serialized_users = [user.model_dump(exclude={"password"}) for user in users]
    return serialized_users