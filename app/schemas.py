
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

from typing import Literal
from pydantic import Field


class VerificationInput(BaseModel):
    verification_status: Literal[
        "CONFIRMED_MATCH",
        "CONFIRMED_MISMATCH",
        "UNRESOLVED"
    ]

    reviewer_name: str = Field(
        min_length=1,
        max_length=255
    )

    decision: Optional[str] = None

    comments: Optional[str] = None