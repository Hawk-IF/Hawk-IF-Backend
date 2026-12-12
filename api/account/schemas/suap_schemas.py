from pydantic import BaseModel, ConfigDict, EmailStr


class SuapUser(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    identificacao: str
    nome: str
    email_academico: EmailStr
    campus: str
    foto: str
    tipo_usuario: str
    campus : str