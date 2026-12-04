"""Konsola ResuAI: SPA, profil osobowy, edytor kwalifikacji, podgląd i PDF.

Drugie wejście obrazu (`mcp_server.py`) obsługuje agenta. Ten plik nie zna żadnego klienta LLM
ani klucza API — warstwa generowania przez model została usunięta.
"""

import os

from flask import Flask, jsonify, request, send_file
from werkzeug.utils import secure_filename

import spa as spa_console

import core.preview as preview
from core.application import application_id_list_using_role, find_application_for_console_list
from core.catalog import (
    create_role,
    delete_role,
    load_qualification_catalog,
    save_qualification_catalog,
)
from core.db import connect_personal, init_schema, personal_home
from core.errors import InvalidPayloadError, ResuaiError, RoleInUseError
from core.guidelines import load_guidelines_for_console, save_writing_guidelines
from core.merge import compose_application
from core.personal import (
    create_role_private,
    delete_role_private,
    load_personal_profile,
    save_personal_profile,
)
from core.render import render_pdf

app = Flask(__name__)

ALLOWED_PHOTO_EXTENSION_SET = {"png", "jpg", "jpeg", "webp"}

PROBLEM_TITLE_BY_STATUS = {
    400: "Bad Request",
    404: "Not Found",
    409: "Conflict",
    500: "Server Error",
}


def uploads_folder() -> str:
    """Zdjęcia leżą w wolumenie profilu, nie w kodzie — /app jest tylko do odczytu."""
    return str(personal_home() / "uploads")


def is_allowed_photo_name(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_PHOTO_EXTENSION_SET


def _send_console_file(frontend_path: str):
    """Wysyła plik builda SPA albo index.html dla trasy klienta."""
    spa_dir = spa_console.find_spa_dir()
    if spa_dir is None:
        return jsonify({"detail": "Console build is missing"}), 503

    file_path = spa_console.spa_file_path(frontend_path, spa_dir)
    if file_path is None:
        return jsonify({"detail": "Not found"}), 404

    return send_file(file_path)


@app.route('/')
def index():
    return _send_console_file("")


@app.route('/<path:frontend_path>')
def serve_console(frontend_path: str):
    return _send_console_file(frontend_path)


@app.errorhandler(ResuaiError)
def handle_resuai_error(error: ResuaiError):
    """Jedno miejsce, w którym wyjątek domenowy staje się `application/problem+json`."""
    response = jsonify({
        "type": "about:blank",
        "title": PROBLEM_TITLE_BY_STATUS.get(error.status, "Error"),
        "status": error.status,
        "detail": PROBLEM_TITLE_BY_STATUS.get(error.status, "Error"),
        "errors": ", ".join(error.error_list()),
    })
    response.status_code = error.status
    response.content_type = "application/problem+json"
    return response


@app.route('/api/health')
def api_health():
    return jsonify({"status": "ok"})


@app.route('/api/personal')
def api_personal():
    return jsonify(load_personal_profile())


@app.route('/api/personal/save', methods=['POST'])
def api_personal_save():
    save_personal_profile(request.get_json(silent=True) or {})
    return jsonify(load_personal_profile())


@app.route('/api/guidelines')
def api_guidelines():
    return jsonify(load_guidelines_for_console())


@app.route('/api/guidelines/save', methods=['POST'])
def api_guidelines_save():
    payload = request.get_json(silent=True) or {}
    save_writing_guidelines(payload.get("style_text", ""), payload.get("context_text", ""))
    return jsonify(load_guidelines_for_console())


@app.route('/api/qualification')
def api_qualification():
    """To samo, co czyta agent — dzięki temu edytor nie ma drugiego modelu danych."""
    return jsonify(load_qualification_catalog())


@app.route('/api/qualification/save', methods=['POST'])
def api_qualification_save():
    save_qualification_catalog(request.get_json(silent=True) or {})
    return jsonify(load_qualification_catalog())


@app.route('/api/role/create', methods=['POST'])
def api_role_create():
    """Nowa firma: rola w katalogu (UUID, szczebel z tytułu) plus wiersz prywatny w profilu."""
    payload = request.get_json(silent=True) or {}
    for field_name in ("title_official", "company_name", "period_start"):
        value = payload.get(field_name)
        if not isinstance(value, str) or not value.strip():
            raise InvalidPayloadError(field_name)

    role_id = create_role(payload["title_official"].strip())
    create_role_private(
        role_id,
        payload["company_name"].strip(),
        payload["period_start"].strip(),
        payload.get("period_end"),
        payload.get("location"),
    )
    return jsonify(load_personal_profile())


@app.route('/api/role/delete', methods=['POST'])
def api_role_delete():
    """Kasuje rolę dwustronnie: firma z profilu, fakty z katalogu. Użyta w aplikacji — odmowa."""
    payload = request.get_json(silent=True) or {}
    role_id = payload.get("role_id")
    if not isinstance(role_id, str) or not role_id.strip():
        raise InvalidPayloadError("role_id")

    application_id_list = application_id_list_using_role(role_id)
    if application_id_list:
        raise RoleInUseError(role_id, application_id_list)

    delete_role(role_id)
    delete_role_private(role_id)
    return jsonify(load_personal_profile())


@app.route('/api/cv-token')
def api_cv_token():
    """Token podglądu dla SPA — bez niego lista aplikacji nie zbuduje linku do CV."""
    return jsonify({"token": preview.preview_token()})


@app.route('/api/application')
def api_application():
    return jsonify({"application_list": find_application_for_console_list()})


@app.route('/api/photo/upload', methods=['POST'])
def api_photo_upload():
    photo_file = request.files.get("photo")
    if photo_file is None or not is_allowed_photo_name(photo_file.filename or ""):
        return jsonify({
            "type": "about:blank",
            "title": "Bad Request",
            "status": 400,
            "detail": "Photo must be png, jpg or webp",
        }), 400

    extension = os.path.splitext(secure_filename(photo_file.filename))[1].lower()
    folder = uploads_folder()
    os.makedirs(folder, exist_ok=True)
    stored_path = os.path.join(folder, f"profile_image{extension}")
    photo_file.save(stored_path)

    with connect_personal() as connection, connection:
        connection.execute("UPDATE profile SET profile_picture_path = ?", (stored_path,))

    return jsonify({"status": "ok", "profile_picture_path": stored_path})


@app.route('/api/photo')
def api_photo():
    """Podgląd zdjęcia profilowego. Token ten sam co podglądu CV — plik leży w wolumenie profilu."""
    if not preview.is_valid_preview_token(request.args.get('t', '')):
        return jsonify({
            "type": "about:blank",
            "title": "Not Found",
            "status": 404,
            "detail": "Preview token is invalid",
        }), 404

    picture_path = load_personal_profile()["profile_picture_path"]
    if not picture_path or not os.path.isfile(picture_path):
        return jsonify({
            "type": "about:blank",
            "title": "Not Found",
            "status": 404,
            "detail": "Profile picture is missing",
        }), 404

    return send_file(picture_path)


@app.route('/api/pdf/<application_id>', methods=['POST'])
def api_pdf(application_id: str):
    try:
        pdf_path = render_pdf(application_id)
    except ResuaiError as exc:
        return jsonify({
            "type": "about:blank",
            "title": "Render failed",
            "status": exc.status,
            "detail": "PDF could not be rendered",
            "errors": ", ".join(exc.error_list()),
        }), exc.status

    return send_file(pdf_path, mimetype="application/pdf", as_attachment=True)


@app.route('/api/cv/<application_id>')
def api_cv(application_id: str):
    if not preview.is_valid_preview_token(request.args.get('t', '')):
        return jsonify({
            "type": "about:blank",
            "title": "Not Found",
            "status": 404,
            "detail": "Preview token is invalid",
        }), 404

    try:
        return jsonify(compose_application(application_id))
    except ResuaiError as exc:
        return jsonify({
            "type": "about:blank",
            "title": "Conflict" if exc.status == 409 else "Not Found",
            "status": exc.status,
            "detail": "Composition failed",
            "errors": ", ".join(exc.error_list()),
        }), exc.status


if __name__ == '__main__':
    init_schema()
    os.makedirs(uploads_folder(), exist_ok=True)

    # W kontenerze nasłuch na wszystkich interfejsach; na świat wystawia go binding compose (127.0.0.1).
    app.run(host="0.0.0.0", port=int(os.environ.get("RESUAI_PORT", "5000")), debug=False)
