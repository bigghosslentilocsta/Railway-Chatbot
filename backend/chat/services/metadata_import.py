import re

DATE_PATTERN = re.compile(r"\b\d{2}\.\d{2}\.\d{2,4}\b")
FILE_PATTERN = re.compile(r"\b\d{2,4}/?M\(C\)/[^\n\r]+")


def parse_metadata_text(raw: str):
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    entries = []
    current = {"file_case_number": "", "subject": "", "date": ""}

    for line in lines:
        if DATE_PATTERN.search(line):
            current["date"] = DATE_PATTERN.search(line).group(0)
            if current["file_case_number"]:
                entries.append(current)
                current = {"file_case_number": "", "subject": "", "date": ""}
            continue

        if "M(C)" in line or FILE_PATTERN.search(line):
            if current["file_case_number"] and current["date"]:
                entries.append(current)
                current = {"file_case_number": "", "subject": "", "date": ""}
            current["file_case_number"] = line
            continue

        if not current.get("subject"):
            current["subject"] = line
        else:
            current["subject"] = f"{current['subject']} {line}".strip()

    if current["file_case_number"]:
        entries.append(current)

    return entries
