import pytest
from faker import Faker
from fakeredis import FakeAsyncRedis
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from api.account.groups import SystemGroups
from api.account.tests.factories import GroupFactory, UserFactory
from api.core.tests.utils import login_client
from api.organization.tests.factories import CampusFactory, InstitutionFactory
from configs.database import get_session
from configs.redis import RedisClient, get_redis_client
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
    
@pytest.fixture(autouse=True)
def set_session(session):
  for factory in [
      InstitutionFactory,
      CampusFactory,
      UserFactory,
      GroupFactory,
  ]:
    factory._meta.sqlalchemy_session = session

@pytest.fixture(name="redis_client")
def redis_client_fixture():
    client = RedisClient("teste")
    client._client = FakeAsyncRedis()
    return client

@pytest.fixture(name="client")
def client_fixture(session: Session , redis_client : RedisClient):
    def get_session_override():
        return session
    
    def get_redis_override():
        return redis_client

    app.dependency_overrides[get_session] = get_session_override
    app.dependency_overrides[get_redis_client] = get_redis_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()
    
@pytest.fixture(name="faker")
def faker_fixture():
    return Faker(
        
    )

@pytest.fixture
def institution_coordinator(client):
    group = GroupFactory(name=SystemGroups.INSTITUTION_COORDINATOR.value)
    user = UserFactory(groups=[group])

    login_client(client, user.email)

    return user