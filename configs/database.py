from sqlmodel import create_engine , Session
from configs.settings import settings

# ISSUE: criar forma dinamica de realizar o calculo de pool de conexões futuramente

engine = create_engine(
    str(settings.DATABASE_URL),
    pool_pre_ping=True,
    pool_recycle=300,  
    pool_size=5,      
    max_overflow=10 
)


def get_session():
    with Session(engine) as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()