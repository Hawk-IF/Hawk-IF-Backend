from typing import Annotated

from pydantic import AfterValidator

from api.core.constants import REGISTRATION_CHAR_SIZE


def validate_registration(value: str) -> str:
    value_not_blank = value.strip()
    if len(value_not_blank) > REGISTRATION_CHAR_SIZE:
        raise ValueError(f"registration len must be less then {REGISTRATION_CHAR_SIZE}")
    
    if not value_not_blank.isnumeric():
        raise ValueError("registration can't have letters")
    return value_not_blank

RegistrationStr = Annotated[str, AfterValidator(validate_registration)]
