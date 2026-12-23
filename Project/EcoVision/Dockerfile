FROM python:3.12-slim
ENV UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
ENV UV_EXTRA_INDEX_URL=https://mirrors.tuna.tsinghua.edu.cn/pytorch-wheels/cpu
WORKDIR /app
ENV PYTHONUNBUFFERED=1 OMP_NUM_THREADS=4
RUN pip install --no-cache-dir uv==0.13.15 --timeout 120 --disable-pip-version-check
RUN --mount=type=cache,target=/root/.cache/uv uv pip install --system torch==2.6.0+cpu torchvision==0.21.0+cpu --index https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/uv echo 'setuptools==75.8.0' > /tmp/build.txt && uv pip install --system --build-constraint /tmp/build.txt setuptools==75.8.0 -r requirements.txt && uv pip uninstall --system opencv-python && uv pip install --system --reinstall opencv-python-headless
COPY *.py *.json ./
COPY static static/
CMD ["uvicorn","server:app","--host","0.0.0.0","--port","8765"]

