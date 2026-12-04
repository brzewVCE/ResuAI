"""HTML → PDF. Rendering dzieje się w konsoli, bo potrzebuje kompozycji z personal.db."""

import re
from datetime import UTC, datetime
from pathlib import Path

from core.application import save_composition, save_render
from core.db import qualification_home
from core.errors import RenderError
from core.merge import compose_application
from core.preview import internal_preview_url

PDF_DIR_NAME = "pdf"
READY_SELECTOR = "[data-cv-ready]"
READY_TIMEOUT_MS = 20000


def pdf_file_name(company_name: str, date_text: str) -> str:
    """Nazwa pliku: data i firma, małymi literami, bez znaków spoza ASCII."""
    slug = re.sub(r"[^a-z0-9]+", "-", company_name.lower()).strip("-")
    return f"{date_text}-{slug}.pdf"


def render_pdf(application_id: str) -> str:
    """Otwiera trasę podglądu w przeglądarce kontenera i drukuje PDF do wolumenu."""
    # Kompozycja przed przeglądarką: brak danych i brak aplikacji mają padać bez startu Chromium.
    composition = compose_application(application_id)
    company_name = (
        composition["experience_list"][0]["company_name"] if composition["experience_list"] else application_id
    )
    date_text = datetime.now(UTC).date().isoformat()

    pdf_dir = qualification_home() / PDF_DIR_NAME
    pdf_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = pdf_dir / pdf_file_name(company_name, date_text)

    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page()
            page.goto(internal_preview_url(application_id), wait_until="networkidle")
            page.wait_for_selector(READY_SELECTOR, timeout=READY_TIMEOUT_MS)
            page.pdf(path=str(pdf_path), format="A4", print_background=True)
            browser.close()
    except PlaywrightError as exc:
        raise RenderError(str(exc)) from exc

    save_composition(composition["cv_version_id"], composition)
    save_render(composition["cv_version_id"], str(pdf_path))
    return str(pdf_path)
