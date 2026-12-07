
from typing import Any, Optional

from rapidfuzz import fuzz


# Fuzzy matching is permitted only for descriptive text fields.
FUZZY_FIELDS = {
    "property_address",
    "village",
    "taluk",
    "district",
    "sro",
    "executant",
    "claimant",
}

FUZZY_MATCH_THRESHOLD = 85.0


def compare_values(
    ocr_value: Any,
    government_value: Any,
    field_name: Optional[str] = None,
) -> dict:
    """Compare values without modifying the original data."""

    if ocr_value is None or government_value is None:
        return {
            "match_status": "UNAVAILABLE",
            "similarity_score": None,
            "explanation": "One or both values are unavailable.",
        }

    ocr_text = str(ocr_value).strip()
    government_text = str(government_value).strip()

    if not ocr_text or not government_text:
        return {
            "match_status": "UNAVAILABLE",
            "similarity_score": None,
            "explanation": "One or both values are empty.",
        }

    if ocr_text == government_text:
        return {
            "match_status": "EXACT_MATCH",
            "similarity_score": 100.0,
            "explanation": "Both values are exactly identical.",
        }

    if field_name in FUZZY_FIELDS:
        score = round(
            fuzz.ratio(
                ocr_text.casefold(),
                government_text.casefold(),
            ),
            2,
        )

        if score >= FUZZY_MATCH_THRESHOLD:
            return {
                "match_status": "SIMILAR_MATCH",
                "similarity_score": score,
                "explanation": (
                    "Values are similar, but manual verification "
                    "is required."
                ),
            }

        return {
            "match_status": "MISMATCH",
            "similarity_score": score,
            "explanation": (
                "Values differ significantly and require review."
            ),
        }

    return {
        "match_status": "MISMATCH",
        "similarity_score": 0.0,
        "explanation": (
            "Exact values differ. Fuzzy matching is not permitted "
            "for this field."
        ),
    }


def has_duplicate_field(data: dict, field_name: str) -> bool:
    """Check whether duplicate aliases contain conflicting values."""

    duplicates = data.get("duplicate_fields", [])

    for item in duplicates:
        if item.get("canonical_field") != field_name:
            continue

        existing_value = item.get("existing_value")
        additional_value = item.get("additional_value")

        if existing_value != additional_value:
            return True

    return False


def compare_records(
    ocr_data: dict,
    government_data: dict,
) -> list[dict]:
    """Compare normalized OCR and government property fields."""

    if not isinstance(ocr_data, dict):
        raise ValueError("OCR data must be a dictionary.")

    if not isinstance(government_data, dict):
        raise ValueError("Government data must be a dictionary.")

    ocr_fields = ocr_data.get("normalized_fields")
    government_fields = government_data.get("normalized_fields")

    if not isinstance(ocr_fields, dict):
        raise ValueError(
            "OCR data must contain normalized_fields."
        )

    if not isinstance(government_fields, dict):
        raise ValueError(
            "Government data must contain normalized_fields."
        )

    comparison_results = []

    all_fields = sorted(
        set(ocr_fields.keys()) | set(government_fields.keys())
    )

    for field_name in all_fields:

        ocr_duplicate = has_duplicate_field(ocr_data, field_name)
        government_duplicate = has_duplicate_field(
            government_data, field_name
        )

        if ocr_duplicate and government_duplicate:
            result = {
                "match_status": "AMBIGUOUS_BOTH",
                "similarity_score": None,
                "explanation": (
                    "Conflicting duplicate values were detected "
                    "in both datasets. Manual verification is required."
                ),
            }

        elif ocr_duplicate:
            result = {
                "match_status": "AMBIGUOUS_OCR",
                "similarity_score": None,
                "explanation": (
                    "Conflicting duplicate values were detected "
                    "in OCR data. Manual verification is required."
                ),
            }

        elif government_duplicate:
            result = {
                "match_status": "AMBIGUOUS_GOVERNMENT",
                "similarity_score": None,
                "explanation": (
                    "Conflicting duplicate values were detected "
                    "in government data. Manual verification is required."
                ),
            }

        elif field_name not in ocr_fields:
            result = {
                "match_status": "MISSING_IN_OCR",
                "similarity_score": None,
                "explanation": (
                    "This field is present in government data "
                    "but missing from OCR data."
                ),
            }

        elif field_name not in government_fields:
            result = {
                "match_status": "MISSING_IN_GOVERNMENT",
                "similarity_score": None,
                "explanation": (
                    "This field is present in OCR data "
                    "but missing from government data."
                ),
            }

        else:
            result = compare_values(
                ocr_fields[field_name],
                government_fields[field_name],
                field_name,
            )

        comparison_results.append({
            "field_name": field_name,
            "ocr_value": ocr_fields.get(field_name),
            "government_value": government_fields.get(field_name),
            "match_status": result["match_status"],
            "similarity_score": result["similarity_score"],
            "explanation": result["explanation"],
        })

    return comparison_results
