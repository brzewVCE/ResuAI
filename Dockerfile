# Etap 1: build SPA. Node nie trafia do obrazu końcowego.
FROM node:22-alpine AS console-build

WORKDIR /build

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

# Etap 2: runtime. Playwright jest w obrazie bazowym, bo render PDF to jedyne miejsce, gdzie potrzebna jest przeglądarka.
FROM mcr.microsoft.com/playwright/python:v1.49.0-noble

ARG UID=1000
ARG GID=1000

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

WORKDIR /app

# Obraz bazowy ma własnego użytkownika o UID 1000; tworzymy tylko wtedy, gdy go brakuje.
RUN if ! getent group "${GID}" >/dev/null; then groupadd --gid "${GID}" resuai; fi \
 && if ! getent passwd "${UID}" >/dev/null; then useradd --uid "${UID}" --create-home resuai; fi

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Build SPA ląduje tam, gdzie szuka go spa.py.
COPY --from=console-build /build/dist ./static/app

# Punkty montowania wolumenów tworzymy w obrazie, żeby nazwane wolumeny dziedziczyły UID.
RUN mkdir -p /data/pdf /personal/uploads && chown -R "${UID}:${GID}" /data /personal

USER ${UID}:${GID}

CMD ["python", "mcp_server.py"]
