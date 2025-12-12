from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any, Union

class BaseChart(BaseModel):
    name: str = Field(..., example="Roman")
    date: str = Field(..., example="1990-05-10")
    time: str = Field(..., example="14:30")
    lat: float = Field(..., example=55.7558)
    lng: float = Field(..., example=37.6173)
    tz_str: Optional[Union[str, float]] = Field(None, example="Europe/Rome")  # timezone string or offset hours

    @validator('date')
    def date_must_be_iso(cls, v):
        # Minimal validation; production code should be stricter
        if len(v.split("-")) != 3:
            raise ValueError('date must be in YYYY-MM-DD')
        return v

class NatalRequest(BaseChart):
    house_system: Optional[str] = Field('placidus', example='placidus')

class TransitRequest(BaseChart):
    natal: Dict[str, Any] = Field(..., description='Natal chart payload or params for comparison')

class SynastryRequest(BaseModel):
    chart1: BaseChart
    chart2: BaseChart

class GenericResponse(BaseModel):
    ok: bool
    payload: Optional[Dict[str, Any]]
    error: Optional[str]

#--------------------------------------------
class TransitRequest2(BaseModel):
    subject: Dict[str, Any] = Field(..., description='Subject payload for calc')
    transit: Dict[str, Any] = Field(..., description='Transit payload for calc')
    

