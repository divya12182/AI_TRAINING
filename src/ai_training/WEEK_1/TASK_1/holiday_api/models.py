
 
from datetime import date
from typing import List, Optional, Dict
 
from pydantic import BaseModel, Field
 
class Holiday(BaseModel):
    date: date
    local_name: str = Field(alias="localName")
    name: str
    country_code: str = Field(alias="countryCode")
    fixed: bool
    global_: bool = Field(alias="global")
    counties: Optional[List[str]] = None
    launch_year: Optional[int] = Field(default=None, alias="launchYear")
    types: List[str] = Field(default_factory=list)

    class Config:
        populate_by_name = True
    