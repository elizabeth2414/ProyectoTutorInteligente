from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    nombre: str
    apellido: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    nombre: str
    apellido: str
    activo: bool
    access_token: str
    token_type: str

    class Config:
        from_attributes = True
