
import re
import unicodedata
from typing import Any


# Canonical property fields and verified English aliases.
# Tamil aliases will be added after checking actual OCR output.

FIELD_ALIASES = {
    "property_address": [
        "property address",
        "address",
        "property location",
    ],
    "survey_number": [
        "survey number",
        "survey no",
        "s no",
        "s no",
        "survey",
    ],
    "subdivision_number": [
        "subdivision number",
        "sub division number",
        "sub division no",
        "subdivision no",
    ],
    "extent": [
        "extent",
        "land extent",
        "property extent",
    ],
    "village": [
        "village",
        "village name",
    ],
    "taluk": [
        "taluk",
        "taluk name",
    ],
    "district": [
        "district",
        "district name",
    ],
    "document_number": [
        "document number",
        "document no",
        "registration number",
    ],
    "registration_year": [
        "registration year",
        "year of registration",
    ],
    "sro": [
        "sro",
        "sub registrar office",
        "sub-registrar office",
    ],
    "registration_date": [
        "registration date",
        "date of registration",
    ],
    "executant": [
        "executant",
        "vendor",
        "seller",
        "settlor",
        "donor",
    ],
    "claimant": [
        "claimant",
        "purchaser",
        "buyer",
        "settlee",
        "donee",
    ],
    "consideration_amount": [
        "consideration amount",
        "sale consideration",
        "consideration value",
    ],
    "guideline_value": [
        "guideline value",
        "guideline amount",
    ],
    "stamp_duty_paid": [
        "stamp duty paid",
        "stamp duty",
    ],
    "registration_fee_paid": [
        "registration fee paid",
        "registration fee",
    ],
}


def normalize_key(value: Any) -> str:
    """Normalize a field name for matching without changing its value."""

    text = unicodedata.normalize("NFKC", str(value))
    text = text.strip().casefold()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip()

    return text


# Build alias lookup.
ALIAS_LOOKUP = {}

for canonical_name, aliases in FIELD_ALIASES.items():
    ALIAS_LOOKUP[normalize_key(canonical_name)] = canonical_name

    for alias in aliases:
        ALIAS_LOOKUP[normalize_key(alias)] = canonical_name


def normalize_record(record: dict) -> dict:
    """
    Return original data, normalized fields, unmapped fields,
    and duplicate-field warnings.

    Original values are never modified.
    """

    if not isinstance(record, dict):
        raise ValueError("Each record must be a JSON object")

    normalized_fields = {}
    unmapped_fields = {}
    field_sources = {}
    duplicate_fields = []

    for original_key, original_value in record.items():

        if not isinstance(original_key, str):
            raise ValueError("All record field names must be strings")

        normalized_key = normalize_key(original_key)

        canonical_name = ALIAS_LOOKUP.get(normalized_key)

        if canonical_name is None:
            unmapped_fields[original_key] = original_value
            continue

        if canonical_name in normalized_fields:
            duplicate_fields.append({
                "canonical_field": canonical_name,
                "original_field": original_key,
                "existing_value": normalized_fields[canonical_name],
                "additional_value": original_value,
            })
            continue

        normalized_fields[canonical_name] = original_value
        field_sources[canonical_name] = original_key

    return {
        "original_data": record.copy(),
        "normalized_fields": normalized_fields,
        "unmapped_fields": unmapped_fields,
        "field_sources": field_sources,
        "duplicate_fields": duplicate_fields,
    }


def normalize_data(data: Any) -> list[dict]:
    """
    Accept one JSON object or a list of JSON records.

    Return normalized results without modifying the input.
    """

    if isinstance(data, dict):
        return [normalize_record(data)]

    if isinstance(data, list):
        return [
            normalize_record(record)
            for record in data
        ]

    raise ValueError(
        "Data must be a JSON object or a list of records"
    )
