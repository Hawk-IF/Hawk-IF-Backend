import pytest
from faker import Faker
from typing import Any, Dict, Generic, List, Sequence, Type, TypeVar
from sqlmodel import SQLModel, Session

ModelType = TypeVar("ModelType", bound=SQLModel)

def get_loc(response):
    data = response.json()
    detail = data["detail"][0]
    return detail["loc"]

class CreateDataUtil:
    
    def __init__(self , faker : Faker):
        self.faker = faker
    
    def get_text(self , min_length : int = 10 , max_length : int = 20)->str:
        text = self.faker.text(max_nb_chars=max_length)
        while len(text) < min_length:
            text += ' ' + self.faker.text(max_nb_chars=max_length - len(text))
            
        return text


class ModelFactory(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], session: Session):
        self.model = model
        self.session = session

    def create(self, data_list: Sequence[Dict[str, Any] | ModelType]) -> List[ModelType]:
        created_items: List[ModelType] = []

        for item in data_list:
            instance = self.model(**item)
            self.session.add(instance)
            created_items.append(instance)

        self.session.commit()

        for instance in created_items:
            self.session.refresh(instance)

        return created_items