FROM python:3.13-slim
WORKDIR /app

COPY api/requirements.txt api/
RUN pip install --no-cache-dir -r api/requirements.txt

COPY api/main.py api/
COPY model/window_pca.py model/window_ae.py model/window_pca.npz model/window_ae.npz model/

CMD ["uvicorn", "main:create_app", "--factory", "--app-dir", "api", "--host", "0.0.0.0", "--port", "8000"]
