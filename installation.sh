# !/bin/bash

# Update the package list to ensure you get the latest information about available packages
sudo apt update

# Install FFmpeg, a multimedia framework used for processing audio and video files
# FFmpeg is required for handling media operations in some Python libraries (e.g., pydub, moviepy)
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
    sudo apt install -y ffmpeg
fi

# Upgrade Python's package manager (pip) to the latest version using Python 3
# The "-m" flag runs pip as a module to ensure the correct Python version is used
python3 -m pip install --upgrade pip

# Install and upgrade all the dependencies listed in the "requirements.txt" file
# This file should contain a list of Python libraries and their required versions for the project
pip install --upgrade -r requirements.txt