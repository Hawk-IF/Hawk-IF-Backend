from abc import ABC, abstractmethod
from typing import Generic, TypeVar
from uuid import UUID

from api.core.repository import BaseRepository

model = TypeVar("M")

class IFilterField(
    ABC
):
    def __init__(self , field):
        self.field = field
    
    @abstractmethod
    def get_statement(self, value):
        pass
    
    @abstractmethod
    def valid_data(self , data):
        pass
    
class ILikeFilter(IFilterField):
    def get_statement(self, value):
        return self.field.ilike(f"%{value}%")
    
    def valid_data(self, data : str):
        return data is not None and len(data.strip())
    
class EqualIdFilter(IFilterField):
    def get_statement(self, value):
        return self.field == value
    
    def valid_data(self, data):
        return data is not None and isinstance(data,UUID)

class EqualFilter(IFilterField):
    def get_statement(self, value):
        return self.field == value

    def valid_data(self, data):
        return data is not None        
    
class InListFilter(IFilterField):
    def get_statement(self, value):
        return self.field.in_(value)
    
    def valid_data(self, data):
        return data is not None and isinstance(data,list)
    

class BaseFilter(
    Generic[model]
):
    
    fields : dict[str , IFilterField] = []
    
    def __init__(self ,  repository : BaseRepository ):
        self.repository = repository
        self.session = repository.session
        
    def get_where_clauses(self , query : list, **kwargs):
        for filed , filter_filed in self.fields.items():
            field_value = kwargs.get(filed)
            if filter_filed.valid_data(field_value):
                query.append(filter_filed.get_statement(field_value))
        
    def filter(
        self,
        limit : int = 10,
        offset : int = 0,
        **kwargs
    ):
        clauses = []
        self.get_where_clauses(clauses , **kwargs)
        query = self.repository.base_select().where(*clauses).limit(limit).offset(offset)
        data = self.session.exec(query).all()
        total = self.session.exec(self.repository.base_count().where(*clauses)).first()
        
        return {
            "total" : total,
            "data" : data
        }
    
