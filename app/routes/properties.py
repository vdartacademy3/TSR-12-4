
import csv
import io

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import PropertyRecord
from app.schemas import PropertyInput

router = APIRouter(
    prefix="/properties",
    tags=["Properties"]
)


# OCR data in JSON format
@router.post("/receive")
def receive_property_json(
    data: PropertyInput,
    db: Session = Depends(get_db)
):
    try:
        property_record = PropertyRecord(
            property_reference=data.property_reference,
            source_filename=data.source_filename,
            ocr_data=data.ocr_data
        )

        db.add(property_record)
        db.commit()
        db.refresh(property_record)

        return {
            "message": "OCR JSON data received successfully",
            "property_id": property_record.id,
            "source_filename": property_record.source_filename
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save OCR data"
        )


# OCR data in CSV format
@router.post("/receive-csv")
async def receive_property_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file"
        )

    try:
        content = await file.read()
        text_data = content.decode("utf-8-sig")

        reader = csv.DictReader(io.StringIO(text_data))

        if not reader.fieldnames:
            raise HTTPException(
                status_code=400,
                detail="CSV file has no headers"
            )

        records = list(reader)

        if not records:
            raise HTTPException(
                status_code=400,
                detail="CSV contains no records"
            )

        property_record = PropertyRecord(
            source_filename=file.filename,
            ocr_data=records
        )

        db.add(property_record)
        db.commit()
        db.refresh(property_record)

        return {
            "message": "OCR CSV data received successfully",
            "property_id": property_record.id,
            "source_filename": file.filename,
            "records_received": len(records)
        }

    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="CSV must use UTF-8 encoding"
        )

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to process OCR CSV data"
        )
