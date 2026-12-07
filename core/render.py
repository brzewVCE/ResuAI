"""HTML → PDF. Rendering dzieje się w konsoli, bo potrzebuje kompozycji z personal.db."""

import re
from datetime import UTC, datetime
from pathlib import Path

from core.application import save_composition, save_render
from core.db import qualification_home
from core.errors import RenderError
from core.merge import compose_application
from core.preview import cv_preview_url, internal_preview_url

PDF_DIR_NAME = "pdf"
PREVIEW_PDF_FILE_NAME = "cv-preview.pdf"
READY_SELECTOR = "[data-cv-ready]"
READY_TIMEOUT_MS = 20000


def pdf_file_name(company_name: str, date_text: str) -> str:
    """Nazwa pliku: data i firma, małymi literami, bez znaków spoza ASCII."""
    slug = re.sub(r"[^a-z0-9]+", "-", company_name.lower()).strip("-")
    return f"{date_text}-{slug}.pdf"


def _print_page(page_url: str, pdf_path: Path) -> None:
    """Otwiera trasę podglądu w przeglądarce kontenera i drukuje PDF do wolumenu."""
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page()
            page.goto(page_url, wait_until="networkidle")
            page.wait_for_selector(READY_SELECTOR, timeout=READY_TIMEOUT_MS)
            # Zdjęcie profilowe dociąga się po kompozycji: bez tego czekania PDF wychodzi bez niego.
            page.wait_for_load_state("networkidle")
            page.pdf(path=str(pdf_path), prefer_css_page_size=True, print_background=True)
            browser.close()
    except PlaywrightError as exc:
        raise RenderError(str(exc)) from exc


def render_pdf(application_id: str) -> str:
    """PDF zapisanej aplikacji: kompozycja z bazy, render przez trasę podglądu."""
    # Kompozycja przed przeglądarką: brak danych i brak aplikacji mają padać bez startu Chromium.
    composition = compose_application(application_id)
    company_name = (
        composition["experience_list"][0]["company_name"] if composition["experience_list"] else application_id
    )
    date_text = datetime.now(UTC).date().isoformat()

    pdf_dir = qualification_home() / PDF_DIR_NAME
    pdf_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = pdf_dir / pdf_file_name(company_name, date_text)

    _print_page(internal_preview_url(application_id), pdf_path)

    save_composition(composition["cv_version_id"], composition)
    save_render(composition["cv_version_id"], str(pdf_path))
    return str(pdf_path)


def render_preview_pdf() -> str:
    """PDF podglądu: dane osobowe i atrapa treści agenta. Nic nie trafia do bazy."""
    pdf_dir = qualification_home() / PDF_DIR_NAME
    pdf_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = pdf_dir / PREVIEW_PDF_FILE_NAME

    _print_page(cv_preview_url(), pdf_path)
    return str(pdf_path)
