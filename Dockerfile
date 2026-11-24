# Use a lightweight version of Debian (bullseye-slim) as the base image
# This minimizes the size of the resulting Docker image while retaining essential features.
FROM debian:bullseye-slim

# Set the working directory inside the container to /app
# All subsequent commands and file copies will operate relative to this directory.
WORKDIR /app

# Update the package lists and install required system packages
# These packages include tools for building Python, multimedia support (FFmpeg), and fonts.
# - `build-essential`: Essential build tools for compiling Python
# - `zlib1g-dev`, `libssl-dev`, etc.: Libraries required to build and run Python
# - `ffmpeg`: Multimedia framework for handling audio and video
# - `fonts-dejavu-core`, `fonts-liberation`: Common fonts for rendering purposes
RUN apt-get update && apt-get install -y \
    wget \
    build-essential \
    zlib1g-dev \
    libssl-dev \
    libncurses5-dev \
    libsqlite3-dev \
    libreadline-dev \
    libffi-dev \
    libbz2-dev \
    liblzma-dev \
    tk-dev \
    ffmpeg \
    fonts-dejavu-core \
    fonts-liberation \
    && apt-get clean  # Clean up package cache to reduce image size

# Download and compile Python 3.12.1 from source
# - Downloads the source code tarball from Python's official FTP server
# - Extracts the tarball and navigates into the extracted directory
# - Configures the build environment with optimizations enabled
# - Compiles Python using all available processor cores (`make -j$(nproc)`)
# - Installs Python into the system (`make altinstall` avoids overwriting default Python)
# - Cleans up by removing the source directory and tarball to reduce image size
# - Creates symbolic links for `python3.12` and `pip3.12` to standard names `python` and `pip`
RUN wget https://www.python.org/ftp/python/3.12.1/Python-3.12.1.tgz && \
    tar xvf Python-3.12.1.tgz && \
    cd Python-3.12.1 && \
    ./configure --enable-optimizations && \
    make -j$(nproc) && \
    make altinstall && \
    cd .. && \
    rm -rf Python-3.12.1 Python-3.12.1.tgz && \
    ln -s /usr/local/bin/python3.12 /usr/local/bin/python && \
    ln -s /usr/local/bin/pip3.12 /usr/local/bin/pip

# Upgrade pip to the latest version
# This ensures compatibility with the latest Python packages.
RUN python -m pip install --upgrade pip

# Copy the entire application code from the host machine to the /app directory in the container
# The `.` refers to the current directory of the Docker build context.
COPY . /app

# Install the Python dependencies listed in `requirements.txt`
# This prepares the application environment by installing all required packages.
RUN python -m pip install --upgrade -r requirements.txt

# Create necessary directories for static files and session storage
# - `/app/static`: Directory for serving static assets (e.g., CSS, JS, images)
# - `/app/sessions`: Directory for storing session data if required by the application
RUN mkdir -p /app/static /app/sessions

# Expose port 8080 to allow external traffic to reach the container
# This port is commonly used for hosting web applications.
EXPOSE 8080

# Define the command to start the application using Gunicorn
# - `gunicorn`: A WSGI server for running Python web applications
# - `--bind 0.0.0.0:8080`: Binds the application to all network interfaces on port 8080
# - `app:app`: Refers to the Python module (`app.py`) and the application instance (`app`)
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "app:app"]