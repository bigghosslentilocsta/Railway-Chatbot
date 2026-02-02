import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


def _normalize(text: str) -> str:
    return " ".join(text.lower().strip().split())


def fetch_pdf_links(source_url: str):
    import logging
    logger = logging.getLogger(__name__)
    
    resp = requests.get(
        source_url,
        timeout=30,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        },
    )
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    tables = soup.find_all("table")
    if not tables:
        return []

    logger.info(f"Found {len(tables)} tables on page")
    def _table_score(candidate):
        headers = [
            _normalize(th.get_text(" ", strip=True))
            for th in candidate.find_all("th")
        ]
        header_text = " ".join(headers)
        header_hint = any(
            key in header_text
            for key in ["file", "subject", "date", "file no", "फाइल", "विषय", "तिथि"]
        )
        score = 3 if header_hint else 0
        for row in candidate.find_all("tr"):
            cells = row.find_all("td")
            if len(cells) >= 3:
                score += 1
            link = row.find("a")
            href = (link.get("href") if link else "") or ""
            if ".pdf" in href.lower():
                score += 3
        return score

    scored = [(candidate, _table_score(candidate)) for candidate in tables]
    scored.sort(key=lambda x: x[1], reverse=True)
    table = scored[0][0]
    logger.info(f"Selected table score: {scored[0][1]}")

    items = []
    for row in table.find_all("tr"):
        cells = row.find_all("td")
        if not cells:
            continue

        link_cell_index = None
        for idx, cell in enumerate(cells):
            link = cell.find("a")
            href = (link.get("href") if link else "") or ""
            if ".pdf" in href.lower() or "upload" in href.lower():
                link_cell_index = idx
                break

        if link_cell_index is None:
            continue

        file_cell = cells[link_cell_index]
        subject_cell = cells[link_cell_index + 1] if len(cells) > link_cell_index + 1 else None
        date_cell = cells[link_cell_index + 2] if len(cells) > link_cell_index + 2 else None

        link = file_cell.find("a")
        pdf_url = link.get("href") if link else ""
        if pdf_url:
            pdf_url = urljoin(source_url, pdf_url)

        file_case_number = file_cell.get_text(" ", strip=True)
        subject = subject_cell.get_text(" ", strip=True) if subject_cell else ""
        date = date_cell.get_text(" ", strip=True) if date_cell else ""

        if pdf_url:
            items.append(
                {
                    "subject": subject,
                    "date": date,
                    "file_case_number": file_case_number,
                    "pdf_url": pdf_url,
                }
            )

    logger.info(f"Extracted {len(items)} items from table")
    if not items:
        logger.warning("No items from table, using fallback PDF link scraper")
        for link in soup.find_all("a"):
            href = link.get("href") or ""
            if ".pdf" in href.lower():
                items.append(
                    {
                        "subject": "",
                        "date": "",
                        "file_case_number": link.get_text(" ", strip=True),
                        "pdf_url": urljoin(source_url, href),
                    }
                )

    return items
