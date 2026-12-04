
from pydantic import BaseModel
from typing import Any, Optional


class PropertyInput(BaseModel):
    property_reference: Optional[str] = None
    source_filename: Optional[str] = None
    ocr_data: Any


class GovernmentDataInput(BaseModel):
    government_data: Any


class AgencyCreate(BaseModel):
    agency_name: str
    report_format: str = "PDF"
