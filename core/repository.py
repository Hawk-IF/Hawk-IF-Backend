from typing import Generic, Type, TypeVar, Optional, Tuple, Any
from uuid import UUID
from sqlmodel import SQLModel, Session, select, update
from sqlalchemy import or_ 
from fastapi import HTTPException, status

ModelType = TypeVar("ModelType", bound=SQLModel)

class ReadRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], session: Session):
        self.model = model
        self.session = session     
            
    def _raise_not_found(self):
        raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"{self.model.__name__} not found"
                )
        
    def __select_or_filter(self , **filters):
        clauses = [
            getattr(self.model, field) == value
            for field, value in filters.items()
            if value is not None
        ]
        return select(self.model).where(or_(*clauses))

    def get_first(self , **filters)->ModelType:
        query = select(self.model).filter_by(**filters)
        return self.session.exec(query).first()

    def get_by_id(self, id: UUID) -> ModelType:
        result = self.get_first(id = id)
        
        if not result:
            self._raise_not_found()
            
        return result
    
    def get_all(self ,limit : int = 10 , skip : int = 0 , **filters) -> list[ModelType]:
        query = self.__select_or_filter(**filters).offset(skip).limit(limit)
        return self.session.exec(query).all()
    
    def exists_by(self , **filters)->bool:
        query = self.__select_or_filter(**filters)
        return self.session.exec(query).first() is not None
    
class DataRepository(Generic[ModelType]):
    
    def __init__(self, model: Type[ModelType], session: Session):
        self.model = model
        self.session = session
    
    def create(self, model_in: ModelType) -> ModelType:
        self.session.add(model_in)
        self.session.flush()
        self.session.refresh(model_in)
        return model_in
    
    def update_by_id(self, id: UUID, model_in: ModelType) -> ModelType:
        stmt = (
            update(self.model)
            .where(self.model.id == id)
            .values(**model_in.model_dump())
            .execution_options(synchronize_session="fetch")
        )
        
        self.session.exec(stmt)
        self.session.refresh(model_in)
        
        return model_in

    def delete_by_id(self, id: UUID) -> None:
        db_obj = self.get_by_id(id)
        self.session.delete(db_obj)
    
    

class BaseRepository(
        ReadRepository[ModelType],
        DataRepository[ModelType]
    ):
    
    #ISSUE: refatorar esse method 
    
    def get_or_create(self, defaults: Optional[dict] = None, **kwargs) -> Tuple[ModelType, bool]:

        statement = select(self.model)
        for key, value in kwargs.items():
            statement = statement.where(getattr(self.model, key) == value)
        
        db_obj = self.session.exec(statement).first()
        
        if db_obj:
            return db_obj, False

        params = dict(kwargs)
        if defaults:
            params.update(defaults)
            
        db_obj = self.model(**params)
        self.session.add(db_obj)
        self.session.flush()
        self.session.refresh(db_obj)
        
        return db_obj, True