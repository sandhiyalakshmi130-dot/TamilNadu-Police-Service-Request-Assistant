import re
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import ServiceRequest
from app.services.knowledge_service import search_approved_knowledge
from app.agents.pii_redactor import redact_pii

ALLOWLISTED_TOOLS = (
    "get_request_minimized",
    "analyze_intake_fields",
    "search_knowledge",
)


def get_request_minimized(db: Session, request_id: int, station_id: int) -> dict | None:
    """
    Tool 1 (Look up): Server verifies station scope before returning a PII-minimized record.
    Names and contact numbers are excluded from model context by default (Page 4 & Page 5).
    """
    req = db.scalar(
        select(ServiceRequest).where(
            ServiceRequest.id == request_id,
            ServiceRequest.station_id == station_id
        )
    )
    if req is None:
        return None

    redacted_desc = redact_pii(req.description, req.applicant_name)
    return {
        "id": req.id,
        "reference_number": req.reference_number,
        "station_id": req.station_id,
        "service_type": req.service_type.value,
        "language": getattr(req, "language", "en") or "en",
        "status": req.status.value,
        "version": req.version,
        "redacted_description": redacted_desc,
        "has_contact_on_file": bool(req.applicant_contact and req.applicant_contact.strip()),
    }


def analyze_intake_fields(
    redacted_description: str,
    current_service_type: str,
    language: str,
    has_contact_on_file: bool = True
) -> dict:
    """
    Tool 2 (Understand): Deterministically checks for missing required administrative details
    and suggests the appropriate service_type based on English/Tamil request content.
    """
    text_lower = redacted_description.lower()

    # Infer suggested_service_type
    suggested_type = current_service_type
    doc_keywords = [
        "lost", "missing", "certificate", "passport", "license", "rc book",
        "marksheet", "document", "copy", "verification", "noc", "tenant",
        "காணாமல்", "தொலைந்து", "சான்றிதழ்", "பாஸ்போர்ட்", "அடையாள", "நகல்", "வாடகைதாரர்"
    ]
    perm_keywords = [
        "permission", "loudspeaker", "speaker", "mic", "procession", "rally",
        "event", "festival", "meeting", "stage", "pandal", "sound",
        "அனுமதி", "ஒலிபெருக்கி", "மைக்", "ஊர்வலம்", "கூட்டம்", "நிகழ்ச்சி", "பந்தல்"
    ]
    enq_keywords = [
        "enquiry", "status", "timing", "hours", "jurisdiction", "procedure", "how to",
        "விசாரணை", "நேரம்", "முகவரி", "எப்படி"
    ]

    if any(k in text_lower for k in perm_keywords):
        suggested_type = "permission_request"
    elif any(k in text_lower for k in doc_keywords):
        suggested_type = "document_request"
    elif any(k in text_lower for k in enq_keywords):
        suggested_type = "general_enquiry"

    missing_fields: list[str] = []

    if not has_contact_on_file:
        missing_fields.append("Applicant contact number (for station acknowledgement SMS/call)")

    has_date = bool(
        re.search(
            r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2}|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|"
            r"yesterday|today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
            r"நேற்று|இன்று|நாளை|தேதி|\d{1,2}\s*(am|pm|மணி))\b",
            text_lower
        )
    )
    has_location = bool(
        re.search(
            r"\b(near|street|road|nagar|salai|bus stand|market|temple|hall|ground|area|junction|ward|chennai|madurai|"
            r"தெரு|சாலை|நகர்|அருகில்|பேருந்து|கோவில்|மண்டபம்|பகுதி)\b",
            text_lower
        )
    )

    if suggested_type == "document_request":
        if not has_date:
            missing_fields.append("Date/approximate time when the document was lost or required")
        if not has_location:
            missing_fields.append("Specific location/locality within station jurisdiction")
        if not re.search(r"\b(number|id|no\.|ref|copy|proof|எண்|சான்று)\b", text_lower) and len(redacted_description.split()) < 14:
            missing_fields.append("Document reference/serial number or Government ID proof reference")

    elif suggested_type == "permission_request":
        if not has_date:
            missing_fields.append("Event date and start/end timings")
        if not has_location:
            missing_fields.append("Exact venue/route address within station limits")
        if not re.search(r"\b(\d+\s*(people|persons|attendees|participants|crowd|பேர்|நபர்கள்)|capacity|expected)\b", text_lower):
            missing_fields.append("Expected number of participants/crowd estimate")

    elif suggested_type == "general_enquiry":
        if len(redacted_description.strip()) < 25:
            missing_fields.append("Specific administrative query details or prior reference number")

    return {
        "suggested_service_type": suggested_type,
        "missing_fields": missing_fields,
        "category_mismatch": suggested_type != current_service_type,
    }


def search_knowledge_tool(
    db: Session,
    query: str,
    service_type: str | None = None,
    limit: int = 4
) -> list[dict]:
    """
    Tool 3 (Retrieve): Queries coordinator-approved knowledge chunks only.
    Returns chunk_id, document_code, document_title, version, section_ref, and content.
    """
    citations = search_approved_knowledge(db, query=query, service_type=service_type, limit=limit)
    return [c.model_dump() for c in citations]
