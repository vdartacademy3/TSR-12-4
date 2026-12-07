
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    PropertyRecord,
    ComparisonRun,
    ComparisonRecord,
)
from app.services.normalization import normalize_data
from app.services.comparison import compare_records


router = APIRouter(
    prefix="/comparison",
    tags=["Data Comparison"]
)


def convert_to_text(value):
    if value is None:
        return None

    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)

    return str(value)


@router.post("/run/{property_id}")
def run_comparison(
    property_id: int,
    db: Session = Depends(get_db)
):
    property_record = (
        db.query(PropertyRecord)
        .filter(PropertyRecord.id == property_id)
        .first()
    )

    if not property_record:
        raise HTTPException(
            status_code=404,
            detail="Property not found"
        )

    if property_record.government_data is None:
        raise HTTPException(
            status_code=409,
            detail="Government data has not been received for this property"
        )

    try:
        ocr_records = normalize_data(property_record.ocr_data)

        government_records = normalize_data(
            property_record.government_data
        )

        if len(ocr_records) != 1:
            raise HTTPException(
                status_code=422,
                detail="Comparison currently supports exactly one OCR record"
            )

        if len(government_records) != 1:
            raise HTTPException(
                status_code=422,
                detail="Comparison currently supports exactly one government record"
            )

        ocr_normalized = ocr_records[0]
        government_normalized = government_records[0]

        if (
            not ocr_normalized["normalized_fields"]
            and not government_normalized["normalized_fields"]
        ):
            raise HTTPException(
                status_code=422,
                detail="No recognized fields were found in either dataset"
            )

        results = compare_records(
            ocr_normalized,
            government_normalized
        )

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    try:
        comparison_run = ComparisonRun(
            property_id=property_id,
            status="COMPLETED"
        )

        db.add(comparison_run)
        db.flush()

        for result in results:
            comparison_record = ComparisonRecord(
                property_id=property_id,
                comparison_run_id=comparison_run.id,
                field_name=result["field_name"],
                ocr_value=convert_to_text(result["ocr_value"]),
                government_value=convert_to_text(
                    result["government_value"]
                ),
                match_status=result["match_status"],
                similarity_score=(
                    str(result["similarity_score"])
                    if result["similarity_score"] is not None
                    else None
                ),
                explanation=result["explanation"]
            )

            db.add(comparison_record)

        db.commit()
        db.refresh(comparison_run)

        return {
            "message": "Comparison completed successfully",
            "property_id": property_id,
            "comparison_run_id": comparison_run.id,
            "status": comparison_run.status,
            "total_fields_compared": len(results),
            "results": results
        }

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to save comparison results"
        )
