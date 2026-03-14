FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY facebook_watcher.py .

# Create necessary directories
RUN mkdir -p /app/logs /app/AI_Employee_Vault/Inbox /app/AI_Employee_Vault/Needs_Action

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Run the watcher
CMD ["python", "facebook_watcher.py"]
