import pytest

from api.organization.tests.factories import get_institution_data
from api.organization.models import Institution

from api.core.tests.utils import ModelFactory


@pytest.fixture(name="institution_data")
def institution_data_fixture(faker , request):
    quantity =  getattr(request,"param",1)
    institution_data = get_institution_data(faker,quantity) 
    
    if quantity == 1:
        return institution_data[0]
    
    return institution_data
    

@pytest.fixture(name="institution_model")
def institution_model_fixture(
    session,
    faker,
    request
):
    quantity =  getattr(request,"param",1)
    factory = ModelFactory(Institution , session)
    institution_data = get_institution_data(faker,quantity) 
    result = factory.create(institution_data)
    
    if quantity == 1:
        return result[0]
    
    return result
