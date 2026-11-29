from faker import Faker
from uuid import UUID

from api.core.constants import MEDIUM_CHAR_SIZE , SHORT_CHAR_SIZE


def get_institution_data(faker : Faker ,  quantity : int):
    
    return [{
        "name" : faker.text(
            max_nb_chars=MEDIUM_CHAR_SIZE
        ),
        "acronym" : faker.text(
            max_nb_chars=SHORT_CHAR_SIZE
        )
    } for _ in range(quantity)]


def get_campus_data(faker : Faker , institution_id : UUID , quantity : int = 1):
    return [{
        "name" : faker.text(
            max_nb_chars=MEDIUM_CHAR_SIZE
        ),
        "acronym" : faker.text(
            max_nb_chars=SHORT_CHAR_SIZE
        ),
        "institution_id" : institution_id
    } for _ in range(quantity)]
    

def get_section_data(faker : Faker , campus_id : UUID , quantity : int = 1):
    return [{
        "name" : faker.text(
            max_nb_chars=MEDIUM_CHAR_SIZE
        ),
        "campus_id" : campus_id
    } for _ in range(quantity)]
    