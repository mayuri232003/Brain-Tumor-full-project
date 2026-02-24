# Use official Python runtime
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Copy backend files
COPY . /app

# Install system dependencies (needed for PIL, torch sometimes)
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Expose HF required port
EXPOSE 7860

# Start FastAPI app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
