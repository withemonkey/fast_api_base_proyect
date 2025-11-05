from sqlmodel import Field, SQLModel, create_engine, Session
import datetime


#conexion de la base de datos
DATABASE_URL = "postgresql://postgres:1234@localhost:5432/fast_api" # Replace with your details
engine = create_engine(DATABASE_URL)

class User(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    email: str = Field(unique=True, index=True)
    password: str = Field(nullable=False)
    created_at: datetime.datetime = Field(default=datetime.datetime.now())
    updated_at: datetime.datetime = Field(default=datetime.datetime.now())

#create tables
def create_tables():
    SQLModel.metadata.create_all(engine)


# funcion de dependencia para la sesión
def get_session():
    with Session(engine) as session:
        yield session