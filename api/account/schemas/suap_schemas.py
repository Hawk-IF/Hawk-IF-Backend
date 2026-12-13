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
    
class CampusSuap(BaseModel):
    nome: str
    sigla: str
    endereco: None | str
    cep: None | str
    telefone: None | str
    fax : None | str