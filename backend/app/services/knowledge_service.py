import re
from sqlalchemy import select, text, func, delete
from sqlalchemy.orm import Session
from app.models.knowledge import KnowledgeDocument, KnowledgeChunk
from app.models.agent_run import AgentRun
from app.schemas.knowledge import KnowledgeChunkCitation

TAMIL_UNICODE_RE = re.compile(r"[\u0B80-\u0BFF]")

# Reviewed Tamil-to-English root translations (Section 02, Page 3)
TAMIL_SEARCH_TRANSLATIONS = {
    "காணாமல்": "lost missing misplaced",
    "காணவில்லை": "lost missing misplaced",
    "தொலை": "lost missing misplaced",
    "மதிப்பெண்": "marksheet degree academic",
    "கல்வி": "academic marksheet degree",
    "பாஸ்போர்ட்": "passport psk visa reissue",
    "கடவுச்சீட்டு": "passport psk visa reissue",
    "அடையாள": "identity card aadhaar",
    "ஓட்டுநர்": "driving license dl",
    "உரிமம்": "driving license dl",
    "வாகன": "vehicle rc book",
    "ஆர்சி": "rc book vehicle",
    "வாடகை": "tenant landlord rental",
    "வீடு": "tenant landlord rental",
    "நடத்தை": "character conduct noc",
    "வேலை": "employment job noc",
    "தடையில்லா": "noc objection",
    "நகல்": "certified copy",
    "சான்றிதழ்": "marksheet certificate",
    "ஒலிபெருக்கி": "loudspeaker speaker amplifier decibel",
    "மைக்": "loudspeaker mic amplifier decibel",
    "ஒலி": "loudspeaker decibel noise",
    "ஊர்வலம்": "procession rally marathon walkathon route",
    "பேரணி": "procession rally route marshals",
    "கூட்டம்": "meeting gathering welfare crowd",
    "நிகழ்ச்சி": "cultural event festival venue",
    "திருவிழா": "festival temple cultural",
    "கோவில்": "temple festival cultural",
    "பந்தல்": "pandal stage temporary structure",
    "மேடை": "stage pandal",
    "படப்பிடிப்பு": "shooting film photography drone",
    "சினிமா": "film shooting photography",
    "விசாரணை": "helpdesk status turnaround",
    "நேரம்": "visiting hours timing helpdesk",
    "உதவி": "helpdesk visiting hours",
    "நிலை": "status tracking turnaround",
    "முகவரி": "jurisdiction boundary referral",
    "எல்லை": "jurisdiction boundary referral",
}

# Boilerplate administrative words that appear across multiple SOPs and must NEVER
# cause cross-topic false positives (e.g., matching Tenant or NOC SOPs on a Lost Document request).
STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this", "have", "has", "was",
    "were", "are", "need", "want", "please", "request", "requesting", "application",
    "regarding", "about", "into", "near", "apply", "station", "police", "sir", "madam",
    "how", "can", "administrative", "acknowledgement", "acknowledgment", "original",
    "duplicate", "issuance", "issue", "issued", "reference", "number", "ref", "within",
    "limits", "limit", "coordinator", "approval", "approved", "staff", "applicant",
    "urgent", "urgently", "somewhere", "give", "soon", "possible", "standard", "prior",
    "valid", "provide", "submitting", "submit", "verification", "certificate", "document",
    "documents", "anna", "nagar", "tower", "park", "road", "street", "main", "central",
    "market", "chennai", "madurai", "போன", "எனது", "செய்ய", "வேண்டும்", "குறித்து", "மற்றும்",
    "அருகில்", "வேண்டுகிறேன்", "தேவை", "தரவும்", "அன்று", "நேற்று"
}

DEFAULT_SOP_DOCUMENTS = [
    {
        "document_code": "SOP-DOC-001",
        "title": "Lost Document & Missing Property Administrative Acknowledgement SOP",
        "version": "1.2",
        "service_type": "document_request",
        "language": "en",
        "chunks": [
            {
                "section_ref": "Section 1.1 — Scope & Eligibility (Marksheets, ID Cards, DL, RC Book)",
                "keywords": "lost missing misplaced marksheet degree academic university college identity card id driving license dl rc book vehicle property",
                "content": (
                    "Station staff may record administrative requests for lost non-negotiable documents "
                    "(academic marksheets, degree certificates, identity cards, driving licenses, vehicle RC books, or property papers) "
                    "lost within station limits. This is an administrative acknowledgement, not an FIR."
                ),
            },
            {
                "section_ref": "Section 1.2 — Mandatory Intake Fields for Lost Documents",
                "keywords": "lost missing misplaced mandatory fields date time loss locality serial marksheet degree driving license dl rc book identity card",
                "content": (
                    "Every lost-document request must specify: (1) approximate date and time of loss, "
                    "(2) specific street/locality within station jurisdiction, (3) document type and issuing authority, "
                    "and (4) document serial/reference number or government ID proof reference."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-DOC-002",
        "title": "Lost Passport & Travel Document Reporting Procedure",
        "version": "1.1",
        "service_type": "document_request",
        "language": "en",
        "chunks": [
            {
                "section_ref": "Section 2.1 — Passport Loss Verification (PSK Re-issue)",
                "keywords": "passport travel visa embassy psk seva kendra reissue foreign indian",
                "content": (
                    "For lost Indian or foreign passports, staff must verify the passport number, date of issue, "
                    "place of loss, and applicant government ID. Coordinator review is mandatory before issuing "
                    "the administrative acknowledgement for Passport Seva Kendra (PSK) re-issue."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-DOC-003",
        "title": "Tenant & Domestic Help Administrative Verification Guidelines",
        "version": "1.0",
        "service_type": "document_request",
        "language": "en",
        "chunks": [
            {
                "section_ref": "Section 3.1 — Tenant Verification Intake",
                "keywords": "tenant landlord rental house flat owner domestic help lease",
                "content": (
                    "House owners submitting tenant verification requests must provide property address within "
                    "station jurisdiction, tenant permanent address, and valid photo ID reference. "
                    "Processing turnaround is 5 working days subject to coordinator approval."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-DOC-004",
        "title": "Certified Administrative Copy & Character/NOC Request Procedure",
        "version": "1.3",
        "service_type": "document_request",
        "language": "en",
        "chunks": [
            {
                "section_ref": "Section 4.1 — Employment & Educational NOC / Certified Copies",
                "keywords": "noc objection character conduct employment job certified copy sponsoring institution",
                "content": (
                    "Applicants seeking administrative No Objection Certificates (NOC) or certified copies "
                    "of prior station acknowledgements must cite their original reference number or attach "
                    "an official sponsoring institution letter and residence proof."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-PRM-001",
        "title": "Public Event, Cultural Festival & Pandal Permission Guidelines",
        "version": "2.0",
        "service_type": "permission_request",
        "language": "en",
        "chunks": [
            {
                "section_ref": "Section 1.1 — Event & Pandal Application Requirements",
                "keywords": "event festival temple cultural welfare meeting gathering pandal stage venue crowd attendees",
                "content": (
                    "Applications for local cultural events, welfare meetings, or temporary pandals must be "
                    "submitted at least 72 hours in advance with exact venue address, date, start/end timings, "
                    "expected crowd size, and organizer contact details."
                ),
            },
            {
                "section_ref": "Section 1.2 — Safety & Traffic Conditions for Structures",
                "keywords": "pandal stage structure safety fire electrical obstruction cultural festival event",
                "content": (
                    "Temporary structures must not obstruct emergency vehicle access, hospitals, or school zones. "
                    "Coordinator approval requires verification of crowd estimate and local traffic impact."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-PRM-002",
        "title": "Loudspeaker & Sound Amplifier Permit Rules (Noise Regulation)",
        "version": "1.4",
        "service_type": "permission_request",
        "language": "en",
        "chunks": [
            {
                "section_ref": "Section 2.1 — Permitted Hours & Decibel Limits",
                "keywords": "loudspeaker speaker mic microphone sound amplifier decibel noise night 10pm 6am silence",
                "content": (
                    "Loudspeaker permits are restricted to 06:00 AM – 10:00 PM under Noise Pollution Rules. "
                    "Box speakers only; cone speakers are prohibited. Silence zones (100m around hospitals, "
                    "courts, and educational institutions) are strictly exempt from sound permits."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-PRM-003",
        "title": "Procession, Marathon & Community Walk Route Clearance SOP",
        "version": "1.1",
        "service_type": "permission_request",
        "language": "en",
        "chunks": [
            {
                "section_ref": "Section 3.1 — Route Map & Volunteer Marshals",
                "keywords": "procession rally marathon walkathon walk route traffic marshals participants",
                "content": (
                    "Procession or community walk requests require start point, end point, street-by-street route, "
                    "date, time window, expected participant count, and designated volunteer marshals."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-PRM-004",
        "title": "Film Shooting & Commercial Photography Station Intimation SOP",
        "version": "1.0",
        "service_type": "permission_request",
        "language": "en",
        "chunks": [
            {
                "section_ref": "Section 4.1 — Outdoor Location Clearance",
                "keywords": "shooting film movie cinema photography commercial drone outdoor crew parking",
                "content": (
                    "Outdoor filming in public streets requires municipal permission copy, exact location, "
                    "crew count, vehicle parking plan, and date/time schedule for station traffic coordination."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-ENQ-001",
        "title": "Public Helpdesk Visiting Hours, Escalation & Status Enquiry SOP",
        "version": "1.2",
        "service_type": "general_enquiry",
        "language": "en",
        "chunks": [
            {
                "section_ref": "Section 1.1 — Station Helpdesk Timings & Status Tracking",
                "keywords": "enquiry status visiting hours timing schedule helpdesk turnaround working days saturday",
                "content": (
                    "Administrative helpdesk hours are 09:00 AM to 06:00 PM daily. Citizens enquiring about "
                    "prior administrative requests should provide their SR reference number. Standard "
                    "administrative requests are reviewed within 3 to 5 working days."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-ENQ-002",
        "title": "Station Jurisdiction & Online Citizen Portal Guidance",
        "version": "1.0",
        "service_type": "general_enquiry",
        "language": "en",
        "chunks": [
            {
                "section_ref": "Section 2.1 — Jurisdiction & Referral Protocol",
                "keywords": "jurisdiction territorial boundary address online portal referral",
                "content": (
                    "Requests must pertain to incidents or venues located within the station's territorial "
                    "jurisdiction. If an enquiry relates to another station limit, staff must guide the "
                    "citizen to the appropriate station code without accessing cross-station records."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-TAM-001",
        "title": "ஆவணக் கோரிக்கை மற்றும் காணாமல் போன சான்றிதழ் நடைமுறை (Tamil Document SOP)",
        "version": "1.2",
        "service_type": "document_request",
        "language": "ta",
        "chunks": [
            {
                "section_ref": "பிரிவு 1.1 — காணாமல் போன சான்றிதழ், பாஸ்போர்ட் மற்றும் உரிமம் (Lost Documents in Tamil)",
                "keywords": "காணாமல் காணவில்லை தொலைந்து தொலைந்த சான்றிதழ் மதிப்பெண் கல்வி பாஸ்போர்ட் கடவுச்சீட்டு அடையாள அட்டை ஓட்டுநர் உரிமம் வாகனம் ஆர்சி ஆவணம்",
                "content": (
                    "காணாமல் போன கல்விச் சான்றிதழ், பாஸ்போர்ட் (Passport), ஓட்டுநர் உரிமம் (Driving License), வாகன ஆர்சி புத்தகம் "
                    "அல்லது அடையாள அட்டை குறித்த விண்ணப்பங்களில் தொலைந்த தேதி, இடம் (காவல் நிலைய எல்லைக்குள்), மற்றும் ஆவண எண் "
                    "கட்டாயம் குறிப்பிடப்பட வேண்டும். தமிழ் வரைவுகளை ஒருங்கிணைப்பாளர் (Coordinator) சரிபார்க்க வேண்டும்."
                ),
            },
            {
                "section_ref": "பிரிவு 1.2 — வாடகைதாரர் சரிபார்ப்பு மற்றும் நடத்தை / தடையில்லா சான்று (Tenant & NOC in Tamil)",
                "keywords": "வாடகை வாடகைதாரர் வீடு சரிபார்ப்பு நடத்தை வேலை தடையில்லா சான்று நகல்",
                "content": (
                    "வாடகைதாரர் சரிபார்ப்பு (Tenant Verification) மற்றும் வேலைவாய்ப்பு தடையில்லாச் சான்று (NOC / Certified Copy) "
                    "கோரும் விண்ணப்பங்களில் வீட்டு முகவரி, அடையாளச் சான்று எண் மற்றும் முந்தைய விண்ணப்ப குறிப்பு எண் இணைக்கப்பட வேண்டும்."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-TAM-002",
        "title": "ஒலிபெருக்கி, ஊர்வலம் மற்றும் நிகழ்ச்சி அனுமதி விதிமுறைகள் (Tamil Permission SOP)",
        "version": "1.2",
        "service_type": "permission_request",
        "language": "ta",
        "chunks": [
            {
                "section_ref": "பிரிவு 2.1 — ஒலிபெருக்கி மற்றும் மைக் அனுமதி (Loudspeaker & Sound Permit in Tamil)",
                "keywords": "ஒலிபெருக்கி மைக் ஒலி சத்தம் அனுமதி இரவு டெசிபல்",
                "content": (
                    "ஒலிபெருக்கி (Loudspeaker / Mic) அனுமதி காலை 6:00 மணி முதல் இரவு 10:00 மணி வரை மட்டுமே வழங்கப்படும். "
                    "மருத்துவமனை, பள்ளி மற்றும் நீதிமன்றம் அருகில் உள்ள அமைதி மண்டலங்களில் (100 மீட்டர்) ஒலிபெருக்கி பயன்படுத்த தடை உள்ளது."
                ),
            },
            {
                "section_ref": "பிரிவு 2.2 — பொது நிகழ்ச்சி, திருவிழா, பந்தல் மற்றும் ஊர்வலம் (Event, Pandal & Procession in Tamil)",
                "keywords": "நிகழ்ச்சி திருவிழா கோவில் கூட்டம் பந்தல் மேடை ஊர்வலம் பேரணி படப்பிடிப்பு சினிமா அனுமதி",
                "content": (
                    "பொது நிகழ்ச்சி, கோவில் திருவிழா, பந்தல் அமைத்தல் அல்லது ஊர்வலம் (Procession) அனுமதி கோரும் விண்ணப்பங்கள் "
                    "குறைந்தது 72 மணி நேரத்திற்கு முன்பாக தேதி, நேரம், துல்லியமான முகவரி/வழித்தடம் மற்றும் பங்கேற்பாளர்கள் எண்ணிக்கையுடன் சமர்ப்பிக்கப்பட வேண்டும்."
                ),
            },
        ],
    },
    {
        "document_code": "SOP-TAM-003",
        "title": "காவல் நிலைய பொது விசாரணை, உதவி மைய நேரம் மற்றும் எல்லை வழிகாட்டி (Tamil General Enquiry SOP)",
        "version": "1.0",
        "service_type": "general_enquiry",
        "language": "ta",
        "chunks": [
            {
                "section_ref": "பிரிவு 3.1 — உதவி மைய நேரம், விண்ணப்ப நிலை மற்றும் காவல் எல்லை (Helpdesk & Status in Tamil)",
                "keywords": "விசாரணை நேரம் உதவி மையம் நிலை புகார் தகவல் முகவரி எல்லை காவல் நிலையம்",
                "content": (
                    "காவல் நிலைய நிர்வாக உதவி மையம் தினமும் காலை 09:00 மணி முதல் மாலை 06:00 மணி வரை செயல்படும். "
                    "முந்தைய விண்ணப்பத்தின் நிலையை (Status) அறிய விண்ணப்ப குறிப்பு எண்ணை (SR Reference Number) குறிப்பிடவும். "
                    "வழக்கமான கோரிக்கைகள் 3 முதல் 5 வேலை நாட்களில் பரிசீலிக்கப்படும்."
                ),
            },
        ],
    },
]

_SEED_SYNCED = False


def ensure_knowledge_seeded(db: Session, force: bool = False) -> None:
    """
    Ensures all coordinator-approved SOP documents (English + Tamil) and their updated
    chunks/keywords are synced in the database.
    """
    global _SEED_SYNCED
    try:
        count = db.scalar(select(func.count(KnowledgeDocument.id))) or 0
        if not force and _SEED_SYNCED and count >= len(DEFAULT_SOP_DOCUMENTS):
            return
        for doc_data in DEFAULT_SOP_DOCUMENTS:
            doc = db.scalar(
                select(KnowledgeDocument).where(
                    KnowledgeDocument.document_code == doc_data["document_code"]
                )
            )
            if doc is None:
                doc = KnowledgeDocument(
                    document_code=doc_data["document_code"],
                    title=doc_data["title"],
                    version=doc_data["version"],
                    service_type=doc_data["service_type"],
                    language=doc_data["language"],
                    approved_by="PRAVEEN A (Project Coordinator)",
                    is_active=True,
                )
                db.add(doc)
                db.flush()
            else:
                doc.title = doc_data["title"]
                doc.version = doc_data["version"]
                doc.service_type = doc_data["service_type"]
                doc.language = doc_data["language"]
                doc.is_active = True
                db.flush()

            existing_chunks = db.scalars(
                select(KnowledgeChunk)
                .where(KnowledgeChunk.document_id == doc.id)
                .order_by(KnowledgeChunk.chunk_index.asc())
            ).all()

            for idx, ch_data in enumerate(doc_data["chunks"], start=1):
                if idx <= len(existing_chunks):
                    ch_obj = existing_chunks[idx - 1]
                    ch_obj.section_ref = ch_data["section_ref"]
                    ch_obj.content = ch_data["content"]
                    ch_obj.keywords = ch_data["keywords"]
                else:
                    db.add(
                        KnowledgeChunk(
                            document_id=doc.id,
                            chunk_index=idx,
                            section_ref=ch_data["section_ref"],
                            content=ch_data["content"],
                            keywords=ch_data["keywords"],
                        )
                    )
            if len(existing_chunks) > len(doc_data["chunks"]):
                for extra_ch in existing_chunks[len(doc_data["chunks"]):]:
                    db.delete(extra_ch)

        # Clean up any pre-update REVIEW_REQUIRED drafts that mixed multiple document SOPs
        stale_runs = db.scalars(
            select(AgentRun).where(
                AgentRun.state == "REVIEW_REQUIRED",
                AgentRun.answer_draft.like("%SOP-DOC-001%"),
                AgentRun.answer_draft.like("%SOP-DOC-004%"),
            )
        ).all()
        for sr_run in stale_runs:
            db.delete(sr_run)

        db.commit()
        _SEED_SYNCED = True
    except Exception:
        db.rollback()


def is_tamil_text(query: str) -> bool:
    return bool(TAMIL_UNICODE_RE.search(query or ""))


def expand_tamil_query(query: str) -> str:
    expanded = [query]
    for tamil_root, eng_terms in TAMIL_SEARCH_TRANSLATIONS.items():
        if tamil_root in query:
            expanded.append(eng_terms)
    return " ".join(expanded)


def extract_search_tokens(query: str) -> tuple[list[str], list[str]]:
    expanded = expand_tamil_query(query.lower())
    eng_words = re.findall(r"[a-z0-9]{2,}", expanded)
    eng_tokens = [w for w in eng_words if w not in STOPWORDS and not w.isdigit()]
    seen_en = set()
    eng_tokens = [w for w in eng_tokens if not (w in seen_en or seen_en.add(w))][:25]

    raw_tamil_words = [
        w for w in re.findall(r"[\u0B80-\u0BFF]{2,}", query)
        if w not in STOPWORDS
    ]
    tamil_tokens = list(raw_tamil_words)
    for tamil_root in TAMIL_SEARCH_TRANSLATIONS:
        if tamil_root in query and tamil_root not in tamil_tokens:
            tamil_tokens.append(tamil_root)

    return eng_tokens, tamil_tokens


def _detect_allowed_doc_codes(eng_tokens: list[str], tamil_tokens: list[str]) -> set[str] | None:
    """
    Maps specific request sub-topics to their exact SOP document codes so that
    a Lost Document request NEVER pulls in Tenant Verification (SOP-DOC-003) or
    Employment NOC (SOP-DOC-004) chunks, and vice versa.
    """
    token_set = set(eng_tokens) | set(tamil_tokens)
    allowed: set[str] = set()

    # 1. Document Request Sub-Topics
    is_passport = bool(token_set & {"passport", "psk", "visa", "embassy", "பாஸ்போர்ட்", "கடவுச்சீட்டு"})
    is_tenant = bool(token_set & {"tenant", "landlord", "rental", "flat", "lease", "domestic", "caretaker", "வாடகை", "வாடகைதாரர்", "வீடு"})
    is_strict_noc_or_prior_copy = bool(
        token_set & {"noc", "objection", "character", "conduct", "employment", "sponsoring", "certified", "நடத்தை", "வேலை", "தடையில்லா"}
    )
    is_noc_copy = is_strict_noc_or_prior_copy or bool(token_set & {"job", "certified", "copy", "நகல்"})
    is_lost_doc = bool(token_set & {
        "lost", "missing", "misplaced", "marksheet", "degree", "academic", "university",
        "college", "driving", "license", "dl", "rc", "book", "vehicle", "identity", "card",
        "காணாமல்", "காணவில்லை", "தொலை", "மதிப்பெண்", "கல்வி", "உரிமம்", "வாகன", "ஆர்சி", "அடையாள"
    })

    if is_tenant and not (token_set & {"lost", "missing", "misplaced", "காணாமல்", "தொலை"}):
        allowed.update({"SOP-DOC-003", "SOP-TAM-001"})
    elif is_strict_noc_or_prior_copy or (is_noc_copy and not (token_set & {"lost", "missing", "misplaced", "காணாமல்", "தொலை"})):
        allowed.update({"SOP-DOC-004", "SOP-TAM-001"})
    elif is_passport:
        allowed.update({"SOP-DOC-002", "SOP-TAM-001"})
    elif is_lost_doc:
        allowed.update({"SOP-DOC-001", "SOP-TAM-001"})

    # 2. Permission Request Sub-Topics
    is_loudspeaker = bool(token_set & {"loudspeaker", "speaker", "mic", "microphone", "sound", "amplifier", "decibel", "noise", "ஒலிபெருக்கி", "மைக்", "ஒலி"})
    is_procession = bool(token_set & {"procession", "rally", "marathon", "walkathon", "walk", "route", "marshals", "ஊர்வலம்", "பேரணி"})
    is_shooting = bool(token_set & {"shooting", "film", "movie", "cinema", "photography", "drone", "படப்பிடிப்பு", "சினிமா"})
    is_event_pandal = bool(token_set & {"event", "festival", "temple", "cultural", "welfare", "meeting", "gathering", "pandal", "stage", "venue", "crowd", "attendees", "நிகழ்ச்சி", "திருவிழா", "கோவில்", "கூட்டம்", "பந்தல்", "மேடை"})

    if is_loudspeaker:
        allowed.update({"SOP-PRM-002", "SOP-TAM-002"})
    if is_procession:
        allowed.update({"SOP-PRM-003", "SOP-TAM-002"})
    if is_shooting:
        allowed.update({"SOP-PRM-004", "SOP-TAM-002"})
    if is_event_pandal:
        allowed.update({"SOP-PRM-001", "SOP-TAM-002"})

    # 3. General Enquiry Sub-Topics
    is_hours_status = bool(token_set & {"hours", "visiting", "timing", "schedule", "helpdesk", "status", "turnaround", "saturday", "விசாரணை", "நேரம்", "உதவி", "நிலை"})
    is_jurisdiction = bool(token_set & {"jurisdiction", "territorial", "boundary", "portal", "referral", "முகவரி", "எல்லை"})

    if is_hours_status:
        allowed.update({"SOP-ENQ-001", "SOP-TAM-003"})
    if is_jurisdiction:
        allowed.update({"SOP-ENQ-002", "SOP-TAM-003"})

    return allowed if allowed else None


def search_approved_knowledge(
    db: Session,
    query: str,
    service_type: str | None = None,
    limit: int = 4
) -> list[KnowledgeChunkCitation]:
    """
    Search coordinator-approved knowledge chunks only.
    - Strictly filters by `service_type` when provided.
    - Uses topic-scoped document filtering (_detect_allowed_doc_codes) and a relative
      relevance cutoff so irrelevant SOPs (like Tenant Verification or NOC on a Lost Document
      request) are never mixed into the retrieved chunks.
    """
    ensure_knowledge_seeded(db)
    query_clean = (query or "").strip()
    if not query_clean:
        return []

    query_is_tamil = is_tamil_text(query_clean)
    eng_tokens, tamil_tokens = extract_search_tokens(query_clean)
    allowed_doc_codes = _detect_allowed_doc_codes(eng_tokens, tamil_tokens)
    dialect = db.bind.dialect.name if db.bind is not None else "sqlite"

    fts_matched_ids: list[int] = []

    if dialect == "postgresql" and eng_tokens:
        ts_query_str = " | ".join(eng_tokens)
        svc_param = service_type or ""
        sql = text(
            """
            SELECT kc.id
            FROM knowledge_chunks kc
            JOIN knowledge_documents kd ON kd.id = kc.document_id
            WHERE kd.is_active = TRUE
              AND (:svc_param = '' OR kd.service_type = :svc_param)
              AND to_tsvector('english', coalesce(kc.content, '') || ' ' || coalesce(kc.keywords, '') || ' ' || coalesce(kd.title, ''))
                  @@ to_tsquery('english', :ts_query)
            ORDER BY ts_rank(
                to_tsvector('english', coalesce(kc.content, '') || ' ' || coalesce(kc.keywords, '') || ' ' || coalesce(kd.title, '')),
                to_tsquery('english', :ts_query)
            ) DESC
            LIMIT :limit
            """
        )
        try:
            rows = db.execute(
                sql,
                {"svc_param": svc_param, "ts_query": ts_query_str, "limit": limit * 2}
            ).fetchall()
            fts_matched_ids = [r[0] for r in rows]
        except Exception:
            db.rollback()
            fts_matched_ids = []

    stmt = (
        select(KnowledgeChunk, KnowledgeDocument)
        .join(KnowledgeDocument, KnowledgeDocument.id == KnowledgeChunk.document_id)
        .where(KnowledgeDocument.is_active.is_(True))
    )
    if service_type:
        stmt = stmt.where(KnowledgeDocument.service_type == service_type)
    if not query_is_tamil and "tamil" not in query_clean.lower():
        stmt = stmt.where(KnowledgeDocument.language == "en")
    if allowed_doc_codes:
        stmt = stmt.where(KnowledgeDocument.document_code.in_(allowed_doc_codes))

    candidate_rows = db.execute(stmt).all()

    scored: list[tuple[float, float, KnowledgeChunk, KnowledgeDocument]] = []
    for chunk, doc in candidate_rows:
        raw_score = 0.0
        sec_lower = chunk.section_ref.lower()
        content_lower = chunk.content.lower()
        kw_lower = (chunk.keywords or "").lower()
        chunk_haystack = f"{sec_lower} {content_lower} {kw_lower}"

        # 1. Score direct Tamil token matches against this specific chunk
        for tw in tamil_tokens:
            if tw in chunk_haystack:
                raw_score += 20.0
            elif len(tw) >= 4 and tw[:4] in chunk_haystack:
                raw_score += 12.0

        # 2. Score whole-word English token matches against this specific chunk
        for ew in eng_tokens:
            if re.search(rf"\b{re.escape(ew)}\b", kw_lower):
                raw_score += 8.0
            elif re.search(rf"\b{re.escape(ew)}\b", sec_lower):
                raw_score += 6.0
            elif re.search(rf"\b{re.escape(ew)}\b", content_lower):
                raw_score += 4.0

        # 3. Boost from PostgreSQL FTS rank
        if chunk.id in fts_matched_ids:
            raw_score += 4.0

        if raw_score > 0:
            final_score = raw_score
            if query_is_tamil and doc.language == "ta":
                final_score += 50.0
            scored.append((final_score, raw_score, chunk, doc))

    # Filter out weak/incidental matches using raw_score BEFORE language bonus
    if scored:
        max_raw = max(item[1] for item in scored)
        scored = [item for item in scored if item[1] >= max_raw * 0.45]

    scored.sort(key=lambda item: (-item[0], -item[1], item[2].id))

    results: list[KnowledgeChunkCitation] = []
    for _, _, chunk, doc in scored[:limit]:
        results.append(
            KnowledgeChunkCitation(
                chunk_id=chunk.id,
                document_code=doc.document_code,
                document_title=doc.title,
                version=doc.version,
                section_ref=chunk.section_ref,
                content=chunk.content,
                service_type=doc.service_type,
                language=doc.language,
            )
        )

    return results


def get_citations_by_chunk_ids(db: Session, chunk_ids: list[int]) -> list[KnowledgeChunkCitation]:
    if not chunk_ids:
        return []

    stmt = (
        select(KnowledgeChunk, KnowledgeDocument)
        .join(KnowledgeDocument, KnowledgeDocument.id == KnowledgeChunk.document_id)
        .where(
            KnowledgeDocument.is_active.is_(True),
            KnowledgeChunk.id.in_(chunk_ids)
        )
    )
    rows = db.execute(stmt).all()
    by_id = {
        chunk.id: KnowledgeChunkCitation(
            chunk_id=chunk.id,
            document_code=doc.document_code,
            document_title=doc.title,
            version=doc.version,
            section_ref=chunk.section_ref,
            content=chunk.content,
            service_type=doc.service_type,
            language=doc.language,
        )
        for chunk, doc in rows
    }
    return [by_id[cid] for cid in chunk_ids if cid in by_id]


def list_approved_documents(db: Session) -> list[dict]:
    ensure_knowledge_seeded(db)
    stmt = (
        select(
            KnowledgeDocument,
            func.count(KnowledgeChunk.id).label("chunk_count")
        )
        .outerjoin(KnowledgeChunk, KnowledgeChunk.document_id == KnowledgeDocument.id)
        .where(KnowledgeDocument.is_active.is_(True))
        .group_by(KnowledgeDocument.id)
        .order_by(KnowledgeDocument.document_code.asc())
    )
    rows = db.execute(stmt).all()
    return [
        {
            "id": doc.id,
            "document_code": doc.document_code,
            "title": doc.title,
            "version": doc.version,
            "service_type": doc.service_type,
            "language": doc.language,
            "approved_by": doc.approved_by,
            "approved_at": doc.approved_at,
            "chunk_count": chunk_count,
        }
        for doc, chunk_count in rows
    ]
