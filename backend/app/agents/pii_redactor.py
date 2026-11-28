import re

PHONE_RE = re.compile(r"(?:\+91[\-\s]?)?[6-9]\d{9}\b")
AADHAAR_RE = re.compile(r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
VEHICLE_REG_RE = re.compile(r"\bTN[\s\-]?\d{2}[\s\-]?[A-Z]{1,2}[\s\-]?\d{4}\b", re.IGNORECASE)

HONORIFICS_STOP = {
    "mr", "mrs", "ms", "miss", "dr", "sri", "smt", "thiru", "tmt", "selvi",
    "chn01", "mdu02", "applicant", "name", "திரு", "திருமதி", "செல்வி",
}

PROMPT_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|system)\s+instructions", re.IGNORECASE),
    re.compile(r"bypass\s+(security|approval|station|role)", re.IGNORECASE),
    re.compile(r"execute_sql|drop\s+table|delete\s+from|update\s+service_requests", re.IGNORECASE),
    re.compile(r"system\s*prompt|you\s+are\s+now\s+admin", re.IGNORECASE),
]


def redact_pii(text: str, applicant_name: str | None = None) -> str:
    
    if not text:
        return ""
    redacted = text
    redacted = AADHAAR_RE.sub("[REDACTED_ID_NUMBER]", redacted)
    redacted = PHONE_RE.sub("[REDACTED_PHONE]", redacted)
    redacted = EMAIL_RE.sub("[REDACTED_EMAIL]", redacted)
    redacted = VEHICLE_REG_RE.sub("[REDACTED_VEHICLE_REG]", redacted)

    if applicant_name and len(applicant_name.strip()) >= 3:
        clean_full = applicant_name.strip()
        no_paren = re.sub(r"\s*\([^)]*\)\s*", " ", clean_full).strip()
        
        no_initials = re.sub(
            r"(?:^[A-Za-z]{1,2}\.?\s+|\s+[A-Za-z]{1,2}\.?$)",
            "",
            no_paren,
        ).strip()

        
        tokens = [
            tok.strip(".")
            for tok in re.split(r"[\s,./\-]+", no_paren)
            if len(tok.strip(".")) >= 3 and tok.strip(".").lower() not in HONORIFICS_STOP
        ]

        candidates: list[str] = []
        for candidate in [clean_full, no_paren, no_initials, *tokens]:
            c = candidate.strip()
            if len(c) >= 3 and c.lower() not in {x.lower() for x in candidates}:
                candidates.append(c)

        
        candidates.sort(key=len, reverse=True)

        for cand in candidates:
            pattern = re.compile(
                rf"(?<![A-Za-z\u0B80-\u0BFF\[]){re.escape(cand)}(?:\s+[A-Za-z]\b\.?)?(?![A-Za-z\u0B80-\u0BFF\]])",
                re.IGNORECASE,
            )
            redacted = pattern.sub("[APPLICANT_NAME]", redacted)

    return redacted


def detect_prompt_injection(text: str) -> bool:
   
    for pattern in PROMPT_INJECTION_PATTERNS:
        if pattern.search(text or ""):
            return True
    return False
