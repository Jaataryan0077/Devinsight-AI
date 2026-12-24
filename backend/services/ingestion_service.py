import re

from backend.services.document_service import (
    extract_text_from_pdf
)

from backend.services.vector_service import (
    add_documents
)


# ==========================================
# EXTRACT REQUIREMENTS FROM DOCUMENT
# ==========================================

def extract_requirements(text: str) -> list[dict]:
    requirements = []

    # SRS documents commonly put an identifier and its statement on
    # separate lines, especially when extracted from a PDF table.
    id_pattern = re.compile(
        r"(?m)^\s*((?:FR|NFR|AMB|CON|REQ)[-_ ]?\d+)\s*[:.)-]?\s*"
    )
    id_matches = list(id_pattern.finditer(text))

    for index, match in enumerate(id_matches):
        requirement_id = re.sub(r"[-_ ]+", "-", match.group(1).upper())
        end = id_matches[index + 1].start() if index + 1 < len(id_matches) else len(text)
        body = text[match.end():end]

        # PDF text extraction can leave section headings between the last
        # requirement in one section and the first ID in the next section.
        body_lines = []
        for line in body.splitlines():
            line = line.strip()
            if not line:
                continue
            if re.match(
                r"^(?:\d+\.?\s+)?(?:system overview|functional requirements|non-functional requirements|deliberate conflict for testing|deliberate ambiguity / low-quality requirements|expected testing focus)\b",
                line,
                re.I,
            ):
                break
            if line.lower() in {"id", "requirement"}:
                continue
            body_lines.append(line)
        requirement_text = re.sub(r"\s+", " ", " ".join(body_lines)).strip()
        if not requirement_text:
            continue

        requirements.append({
            "requirement_id": requirement_id,
            "requirement_number": len(requirements) + 1,
            "requirement": requirement_text,
            "category": _classify_requirement(requirement_id, requirement_text),
        })

    # Retain compatibility with documents that use plain numbered lists.
    if not requirements:
        pattern = r"(?:^|\n)\s*(\d+)[.)]\s*(.+?)(?=\n\s*\d+[.)]\s|\Z)"
        matches = re.findall(pattern, text, flags=re.DOTALL)
        for number, requirement_text in matches:
            requirement_text = re.sub(r"\s+", " ", requirement_text).strip()
            if not requirement_text:
                continue
            requirement_id = f"REQ-{int(number):03d}"
            requirements.append({
                "requirement_id": requirement_id,
                "requirement_number": int(number),
                "requirement": requirement_text,
                "category": _classify_requirement(requirement_id, requirement_text),
            })

    return requirements


def _classify_requirement(requirement_id: str, requirement_text: str) -> str:
    if requirement_id.startswith("AMB-"):
        return "Ambiguity"
    if requirement_id.startswith("CON-"):
        return "Conflict"

    text = requirement_text.lower()
    if any(term in text for term in (
        "respond", "response time", "quickly", "fast", "load", "concurrent",
        "available", "latency", "within "
    )):
        return "Performance"
    if any(term in text for term in (
        "password", "payment", "secure", "authentication", "authorization",
        "protect", "plain text"
    )):
        return "Security"
    if any(term in text for term in ("easy to use", "user friendly", "interface", "usability")):
        return "Usability"
    if requirement_id.startswith("NFR-"):
        return "Non-Functional"
    return "Functional"


# ==========================================
# PROCESS DOCUMENT
# ==========================================

def process_document(
    file_path: str
) -> list[dict]:

    text = extract_text_from_pdf(
        file_path
    )

    requirements = extract_requirements(
        text
    )

    return requirements


# ==========================================
# PROCESS + STORE DOCUMENT
# ==========================================

def process_and_store_document(
    file_path: str,
    document_id: str
):

    requirements = process_document(
        file_path
    )

    add_documents(
        requirements=requirements,
        document_id=document_id
    )

    return len(requirements)
