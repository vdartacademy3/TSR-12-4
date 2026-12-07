
import csv
import io

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import PropertyRecord
from app.schemas import GovernmentDataInput

router = APIRouter(
    prefix="/government",
    tags=["Government Data"]
)


@router.post("/receive/{property_id}")
def receive_government_json(
    property_id: int,
    data: GovernmentDataInput,
    db: Session = Depends(get_db)
):
    property_record = db.query(PropertyRecord).filter(
        PropertyRecord.id == property_id
    ).first()

    if not property_record:
        raise HTTPException(status_code=404, detail="Property not found")

    try:
        property_record.government_data = data.government_data
        db.commit()
        db.refresh(property_record)

        return {
            "message": "Government JSON data saved successfully",
            "property_id": property_record.id
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save government data"
        )


@router.post("/receive-csv/{property_id}")
async def receive_government_csv(
    property_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    property_record = db.query(PropertyRecord).filter(
        PropertyRecord.id == property_id
    ).first()

    if not property_record:
        raise HTTPException(status_code=404, detail="Property not found")

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a CSV file")

    try:
        content = await file.read()
        text_data = content.decode("utf-8-sig")

        reader = csv.DictReader(io.StringIO(text_data))

        if not reader.fieldnames:
            raise HTTPException(status_code=400, detail="CSV has no headers")

        records = list(reader)

        if not records:
            raise HTTPException(status_code=400, detail="CSV contains no records")

        property_record.government_data = records

        db.commit()
        db.refresh(property_record)

        return {
            "message": "Government CSV data saved successfully",
            "property_id": property_record.id,
            "records_received": len(records)
        }

    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="CSV must use UTF-8 encoding")

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to process government CSV data"
        )
