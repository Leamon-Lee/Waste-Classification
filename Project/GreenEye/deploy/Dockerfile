FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 OMP_NUM_THREADS=4
RUN pip install --no-cache-dir uv==0.13.15 --timeout 120 --disable-pip-version-check
RUN --mount=type=cache,target=/root/.cache/uv uv pip install --system torch==2.6.0+cpu torchvision==0.21.0+cpu --index https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
COPY backend/requirements.txt backend/requirements.txt
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/uv echo 'setuptools==75.8.0' > /tmp/build.txt && uv pip install --system --build-constraint /tmp/build.txt setuptools==75.8.0 -r requirements.txt && uv pip uninstall --system opencv-python && uv pip install --system --reinstall opencv-python-headless
COPY server.py ./
COPY data/*.json data/
COPY backend/__init__.py backend/__init__.py
COPY backend/src backend/src
COPY backend/migrations backend/migrations
COPY frontend/web frontend/web/
CMD ["uvicorn","server:app","--host","0.0.0.0","--port","8765"]

