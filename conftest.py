import pytest
from faker import Faker
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from api.core.tests.utils import CreateDataUtil
from configs.database import get_session
from main import app

sqlite_url = "sqlite:///:memory:"

test_engine = create_engine(
    sqlite_url,
    poolclass=StaticPool,
    connect_args={"check_same_thread": False},
)


@pytest.fixture(name="session", autouse=False)
def session_fixture():
    SQLModel.metadata.create_all(test_engine)
    with Session(test_engine) as session:
        yield session
        
    SQLModel.metadata.drop_all(test_engine)


@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()
    
@pytest.fixture(name="faker")
def faker_fixture():
    return Faker(
        
    )
    
@pytest.fixture(name="create_data")
def create_data_fixture(faker : Faker):
    return CreateDataUtil(faker)