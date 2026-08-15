from __future__ import annotations
 
from datetime import date
from typing import List, Optional, Dict
 
from pydantic import BaseModel, Field
 

class ExchangeRateResponse(BaseModel):
    amount: float
    base: str
    date: date
    rates: Dict[str, float]
 