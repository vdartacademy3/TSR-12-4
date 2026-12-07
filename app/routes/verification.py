
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    PropertyRecord,
    ComparisonRun,
    ComparisonRecord,
    VerificationRecord,
)
from app.schemas import VerificationInput


router = APIRouter(
    prefix="/verification",
    tags=["Manual Verification"]
)


REVIEW_REQUIRED_STATUSES = {
    "SIMILAR_MATCH",
    "MISMATCH",
    "UNAVAILABLE",
    "MISSING_IN_OCR",
    "MISSING_IN_GOVERNMENT",
    "AMBIGUOUS_OCR",
    "AMBIGUOUS_GOVERNMENT",
    "AMBIGUOUS_BOTH",
}


@router.get("/discrepancies/{property_id}")
def get_discrepancies(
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

    latest_run = (
        db.query(ComparisonRun)
        .filter(ComparisonRun.property_id == property_id)
        .order_by(ComparisonRun.created_at.desc(), ComparisonRun.id.desc())
        .first()
    )

    if not latest_run:
        raise HTTPException(
            status_code=404,
            detail="No comparison run found for this property"
        )

    records = (
        db.query(ComparisonRecord)
        .filter(
            ComparisonRecord.comparison_run_id == latest_run.id,
            ComparisonRecord.match_status.in_(REVIEW_REQUIRED_STATUSES)
        )
        .order_by(ComparisonRecord.id.asc())
        .all()
    )

    results = []

    for record in records:
        latest_verification = (
            db.query(VerificationRecord)
            .filter(
                VerificationRecord.comparison_record_id == record.id
            )
            .order_by(
                VerificationRecord.reviewed_at.desc(),
                VerificationRecord.id.desc()
            )
            .first()
        )

        results.append({
            "comparison_record_id": record.id,
            "field_name": record.field_name,
            "ocr_value": record.ocr_value,
            "government_value": record.government_value,
            "match_status": record.match_status,
            "similarity_score": record.similarity_score,
            "explanation": record.explanation,
            "verification_status": (
                latest_verification.verification_status
                if latest_verification else "PENDING"
            ),
        })

    return {
        "property_id": property_id,
        "comparison_run_id": latest_run.id,
        "total_discrepancies": len(results),
        "results": results
    }


@router.get("/record/{comparison_record_id}")
def get_verification_history(
    comparison_record_id: int,
    db: Session = Depends(get_db)
):
    comparison_record = (
        db.query(ComparisonRecord)
        .filter(ComparisonRecord.id == comparison_record_id)
        .first()
    )

    if not comparison_record:
        raise HTTPException(
            status_code=404,
            detail="Comparison record not found"
        )

    history = (
        db.query(VerificationRecord)
        .filter(
            VerificationRecord.comparison_record_id
            == comparison_record_id
        )
        .order_by(
            VerificationRecord.reviewed_at.desc(),
            VerificationRecord.id.desc()
        )
        .all()
    )

    return {
        "comparison_record_id": comparison_record_id,
        "history": [
            {
                "id": item.id,
                "verification_status": item.verification_status,
                "reviewer_name": item.reviewer_name,
                "decision": item.decision,
                "comments": item.comments,
                "reviewed_at": item.reviewed_at,
            }
            for item in history
        ]
    }


@router.put("/record/{comparison_record_id}")
def save_verification(
    comparison_record_id: int,
    verification: VerificationInput,
    db: Session = Depends(get_db)
):
    comparison_record = (
        db.query(ComparisonRecord)
        .filter(ComparisonRecord.id == comparison_record_id)
        .first()
    )

    if not comparison_record:
        raise HTTPException(
            status_code=404,
            detail="Comparison record not found"
        )

    if comparison_record.match_status not in REVIEW_REQUIRED_STATUSES:
        raise HTTPException(
            status_code=409,
            detail="This comparison record does not require manual verification"
        )

    reviewer_name = verification.reviewer_name.strip()

    if not reviewer_name:
        raise HTTPException(
            status_code=422,
            detail="Reviewer name cannot be empty"
        )

    verification_record = VerificationRecord(
        comparison_record_id=comparison_record_id,
        verification_status=verification.verification_status,
        reviewer_name=reviewer_name,
        decision=verification.decision,
        comments=verification.comments,
        reviewed_at=datetime.utcnow()
    )

    try:
        db.add(verification_record)
        db.commit()
        db.refresh(verification_record)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save verification record"
        )

    return {
        "message": "Verification record saved successfully",
        "verification": {
            "id": verification_record.id,
            "comparison_record_id": verification_record.comparison_record_id,
            "verification_status": verification_record.verification_status,
            "reviewer_name": verification_record.reviewer_name,
            "decision": verification_record.decision,
            "comments": verification_record.comments,
            "reviewed_at": verification_record.reviewed_at,
        },
        "original_match_status": comparison_record.match_status
    }
