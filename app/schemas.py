from datetime import datetime
from pydantic import BaseModel


class DocumentOut(BaseModel):
    id: int
    rubrics: list[str]
    text: str
    created_date: datetime

    model_config = {"from_attributes": True}
