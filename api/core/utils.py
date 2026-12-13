from json import loads

from fastapi import HTTPException
from pydantic import BaseModel


def valid_updated_data(data : BaseModel):
    not_none_data = data.model_dump(exclude_unset=True)
    if not len(not_none_data.keys()):
        raise HTTPException(
            status_code=422,
            detail="data can't be blank"
        )
    return not_none_data

def get_event_data(message):
    if message and message.get("type") == "message":
        return loads(message.get("data"))
    