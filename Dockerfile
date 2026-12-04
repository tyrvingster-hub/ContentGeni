# Use the official Python 3.12 slim image (includes Python 3.12 and pip pre-installed)
FROM python:3.12-slim

# Set the working directory inside the container
WORKDIR /app

# Install only the runtime system packages you actually need (FFmpeg and fonts)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    fonts-dejavu-core \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip
RUN python -m pip install --upgrade pip

# Copy requirements first to leverage Docker layer caching
COPY requirements.txt /app/
RUN python -m pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . /app

# Create necessary directories for static files and session storage
RUN mkdir -p /app/static /app/sessions

# Expose port 8080 for Cloud Run
EXPOSE 8080

# Start the application using Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "app:app"]
