from typing import Optional
from pydantic import BaseModel, Field


class ExtractedRequest(BaseModel):
    """
    What we're extracting from unstructured customer messages.
    `urgency` is a required int on purpose — it's the field most likely
    to trip up a weaker open-weight model (string instead of int, missing
    entirely, out of range), which is exactly the kind of validation
    failure this task needs to survive.
    """
    name: str
    email: Optional[str] = None
    requested_date: Optional[str] = None
    urgency: int = Field(ge=1, le=5)