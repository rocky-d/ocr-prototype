FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    git \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgcc-s1 \
    && rm -rf /var/lib/apt/lists/*

COPY . /app/

RUN pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir -r requirements.txt

RUN echo '#!/bin/bash\n\
echo "Starting OCR Prototype..."\n\
echo "Starting backend (FastAPI) on port 8000..."\n\
cd /app && python -m uvicorn backend.backend:app --host 0.0.0.0 --port 8000 &\n\
echo "Waiting for backend to start..."\n\
sleep 5\n\
echo "Starting frontend (Streamlit) on port 8501..."\n\
cd /app && streamlit run frontend/frontend.py --server.port 8501 --server.address 0.0.0.0\n\
' > /app/start.sh && chmod +x /app/start.sh

EXPOSE 8000 8501

ENV PYTHONPATH=/app
ENV STREAMLIT_SERVER_PORT=8501
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0

CMD ["/app/start.sh"]
