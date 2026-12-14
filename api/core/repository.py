from typing import Any, Generic, Optional, Tuple, Type, TypeVar
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import or_
from sqlmodel import Session, SQLModel, col, delete, func, select, update

ModelType = TypeVar("ModelType", bound=SQLModel)

class ReadRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], session: Session , extra_models = []):
        self.model = model
        self.session = session   
        self.extra_models = extra_models
            
    def _raise_not_found(self):
        raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"{self.model.__name__} not found"
                )

    def base_select(self):
        return select(self.model)
    
    def base_count(self):
        return select(func.count(col(self.model.id)))
    
    def _get_filters(self ,**filters):
        clauses = []
        
        for field , value in filters.items():
            if self.extra_models:
                for model in self.extra_models:
                    if hasattr(model , field):
                        clauses.append(getattr(model , field) == value)
            else:
                clauses.append(getattr(self.model , field) == value)
                
        
        return clauses
        
    def _select_or_filter(self , **filters):
        clauses = self._get_filters(**filters)
        return self.base_select().where(or_(*clauses))

    def get_first(self , **filters)->ModelType:
        query = select(self.model).filter_by(**filters)
        return self.session.exec(query).first()

    def get_or_404(self , **filters)->ModelType:
        result = self.get_first(**filters)
        
        if not result:
            self._raise_not_found()
            
        return result

    def get_by_id(self, id: UUID , *args, **kwargs) -> ModelType:
        return self.get_or_404(id=id)
    
    def get_all(self ,limit : int = 10 , offset : int = 0 , **filters) -> list[ModelType]:
        query = self._select_or_filter(**filters).offset(offset).limit(limit)
        return self.session.exec(query).all()
    
    def exists_by(self , **filters)->bool:
        query = self._select_or_filter(**filters)
        return self.session.exec(query).first() is not None
    
    def count(self , **filters)->int:
        clauses = clauses = self._get_filters(**filters)
        query = self.base_count().where(or_(*clauses))
        return self.session.exec(query).one()
    
    def get_paginate(self ,limit : int = 10 , offset : int = 0 , **filters):
        data = self.get_all(limit,offset,**filters)
        total = self.count(**filters)
        return {
            "total" : total,
            "data" : data
        }
    
class DataRepository(Generic[ModelType]):
    
    def __init__(self, model: Type[ModelType], session: Session):
        self.model = model
        self.session = session
    
    def create(self, model_in: ModelType) -> ModelType:
        self.session.add(model_in)
        self.session.flush()
        self.session.refresh(model_in)
        return model_in
    
    def update_by_id(self, id: UUID, data : dict) -> ModelType:
        stmt = (
            update(self.model)
            .where(self.model.id == id)
            .values(**data)
            .returning(self.model)
        )
        
        result = self.session.exec(stmt)
        updated_model = result.scalars().first()
        
        return updated_model

    def delete_by_id(self, id: UUID) -> None:
        stmt = delete(
            self.model,
        ).where(self.model.id == id)
        self.session.exec(stmt)

class BaseRepository(
        ReadRepository[ModelType],
        DataRepository[ModelType]
    ):
    
    def __init__(self, model, session, extra_models=[] , get_create_keys = []):
        super().__init__(model, session, extra_models)
        self.get_create_keys = get_create_keys

    #ISSUE: refatorar esse method 
    
    def get_or_create(self,**kwargs) -> Tuple[ModelType, bool]:
        
        filters = {}
        for key in self.get_create_keys:
            filters[key] = kwargs.get(key)
        db_obj = self.get_first(
            **filters
        )
        
        
        if db_obj:
            return db_obj, False

        params = dict(kwargs)
            
        db_obj = self.model(**params)
        self.session.add(db_obj)
        self.session.flush()
        self.session.refresh(db_obj)
        
        return db_obj, True