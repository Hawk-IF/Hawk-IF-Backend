import factory
from faker import Faker
from uuid import uuid4

from factory.alchemy import SQLAlchemyModelFactory
from factory import SubFactory , LazyAttribute


from api.account.models import User , Group
from api.account.groups import SystemGroups

from api.organization.tests.factories import CampusFactory


faker = Faker()

class GroupFactory(SQLAlchemyModelFactory):
    name = factory.LazyAttribute(
        lambda _: Faker().random_element([group.value for group in list(SystemGroups)])
    )
    
    class Meta:
        model = Group
        sqlalchemy_get_or_create = ("name",)
        sqlalchemy_session_persistence = "commit"

class UserFactory(SQLAlchemyModelFactory):
    id = LazyAttribute(lambda _ : uuid4())
    name = faker.name()
    email = factory.LazyFunction(faker.email)
    photo_url = faker.image_url()
    registration = None
    password = None
    is_staff = False
    campus = SubFactory(
        CampusFactory,

    )
    
    class Meta:
        model = User    
        sqlalchemy_session_persistence = "commit"
        
    @factory.post_generation
    def groups(self, create, extracted, **kwargs):
        if not create:
            return

        if extracted:
            for group in extracted:
                self.groups.append(group)
        else:
            default_group = GroupFactory()
            self.groups.append(default_group)