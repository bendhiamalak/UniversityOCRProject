FROM python:3.10-slim

# Install system dependencies for EasyOCR and image processing
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgthread-2.0-0 \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download spaCy English model
RUN python -m spacy download en_core_web_sm

# Copy application code
COPY api_hybride.py .
COPY inference.py .
COPY testOCR.py .
COPY app.py .

# Copy trained spaCy model and config
COPY output/ ./output/
COPY config.cfg .

# Create directories for model files if needed
RUN mkdir -p ./output/model-last

# Expose port for FastAPI
EXPOSE 8000

# Expose port for Streamlit (optional)
EXPOSE 8501

# Default command: run the FastAPI server
CMD ["uvicorn", "api_hybride:app", "--host", "0.0.0.0", "--port", "8000"]

