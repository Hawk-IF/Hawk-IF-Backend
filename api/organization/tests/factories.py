from faker import Faker
from uuid import uuid4
from factory.alchemy import SQLAlchemyModelFactory
from factory import SubFactory
import factory

from api.core.constants import MEDIUM_CHAR_SIZE , SHORT_CHAR_SIZE

from api.organization.models import Institution , Campus

faker = Faker()

class InstitutionFactory(SQLAlchemyModelFactory):
    
    name = factory.LazyFunction(
        lambda: faker.text(max_nb_chars=MEDIUM_CHAR_SIZE)
    )
    acronym = factory.LazyFunction(
        lambda: faker.text(max_nb_chars=SHORT_CHAR_SIZE)
    )
    
    class Meta:
        model = Institution
        sqlalchemy_session_persistence = "commit"
        
class CampusFactory(SQLAlchemyModelFactory):
    name = factory.LazyFunction(faker.city)
    acronym = factory.LazyFunction(
        lambda: faker.pystr(
            min_chars=1,
            max_chars=SHORT_CHAR_SIZE,
        )
    )
    institution = SubFactory(InstitutionFactory)

    class Meta:
        model = Campus
        sqlalchemy_session_persistence = "commit"