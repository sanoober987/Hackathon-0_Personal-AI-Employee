# AI Employee FTE - Main Dockerfile
# Multi-stage build for production deployment

FROM python:3.13-slim as base

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    wget \
    gnupg \
    xvfb \
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxkbcommon0 \
    libxrandr2 \
    xdg-utils \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js for MCP servers
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY watchers/requirements.txt .
COPY orchestrator/requirements.txt orchestrator/requirements.txt 2>/dev/null || true

# Install Python dependencies
RUN pip install --no-cache-dir -r watchers/requirements.txt

# Install Playwright browsers
RUN playwright install chromium
RUN playwright install-deps chromium

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/logs /app/logs/audit /app/AI_Employee_Vault

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash ai-employee
RUN chown -R ai-employee:ai-employee /app
USER ai-employee

# Expose ports for monitoring
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import os; exit(0 if os.path.exists('/app/logs/watchdog.log') else 1)"

# Default command - runs watchdog which manages all processes
CMD ["python", "orchestrator/watchdog.py", "/app/AI_Employee_Vault", "--daemon"]
