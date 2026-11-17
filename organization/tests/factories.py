from faker import Faker

from core.constants import MEDIUM_CHAR_SIZE , SHORT_CHAR_SIZE


def get_institution_data(faker : Faker ,  quantity : int):
    
    return [{
        "name" : faker.text(
            max_nb_chars=MEDIUM_CHAR_SIZE
        ),
        "acronym" : faker.text(
            max_nb_chars=SHORT_CHAR_SIZE
        )
    } for _ in range(quantity)]