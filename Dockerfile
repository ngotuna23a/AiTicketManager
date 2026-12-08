FROM node:24-bookworm-slim AS frontend
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/index.html frontend/tsconfig*.json frontend/vite.config.ts ./
COPY frontend/src ./src
RUN npm run build

FROM python:3.13-slim-bookworm AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY backend/requirements*.txt ./backend/
RUN python -m pip install -r backend/requirements-v2.lock.txt
COPY backend/app ./backend/app
COPY backend/migrations ./backend/migrations
COPY docs/v2/openapi.yaml ./docs/v2/openapi.yaml
COPY --from=frontend /frontend/dist ./frontend/dist
WORKDIR /app/backend
EXPOSE 8080
CMD ["python", "-m", "app.railway_runtime"]
