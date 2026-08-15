
 
from datetime import date
from typing import List, Optional, Dict
 
from pydantic import BaseModel, Field
 
 
# ---------- Weather (Open-Meteo) — current_weather=true style ----------
 
class CurrentWeather(BaseModel):
    temperature: float
    windspeed: float
    winddirection: float
    weathercode: int
    time: str
 
 
class WeatherResponse(BaseModel):
    latitude: float
    longitude: float
    timezone: str
    current_weather: CurrentWeather
 
 
# ---------- Weather (Open-Meteo) — current=temperature_2m style ----------
# Different response shape than above: requesting `current=...` returns
# `current` / `current_units` objects, not `current_weather`.
 
class CurrentBlock(BaseModel):
    time: str
    interval: int
    temperature_2m: float
 
 
class CurrentUnitsBlock(BaseModel):
    time: str
    interval: str
    temperature_2m: str
 
 
class CurrentWeatherResponse(BaseModel):
    latitude: float
    longitude: float
    timezone: str
    current: CurrentBlock
    current_units: CurrentUnitsBlock
 