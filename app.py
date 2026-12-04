#@title The "app.py" (Do Not Run This Cell)

# Importing necessary components from Flask, a popular web framework for Python
# Flask documentation: https://flask.palletsprojects.com/
from flask import Flask, request, render_template, jsonify, abort, make_response

# Importing built-in Python libraries for various tasks
import os  # Provides functions for interacting with the operating system (e.g., creating directories)
import uuid  # Generates unique identifiers, useful for creating unique session IDs
import time  # Provides functions for handling time (e.g., timestamps)
import subprocess  # Enables execution of external commands or programs
import sys  # Provides access to system-specific parameters and functions

# Importing the Google Cloud Storage library to interact with cloud storage
# Documentation: https://cloud.google.com/python/docs/reference/storage
from google.cloud import storage

# Importing the requests library to perform HTTP requests
# Requests documentation: https://docs.python-requests.org/en/latest/
import requests

# Uncomment the following line if you have a custom module named 'generate' for specific functionalities
# from generate import *

# Specifying the path to the JSON key file for Google Cloud authentication
# Learn how to set up authentication: https://cloud.google.com/iam/docs/creating-managing-service-account-keys
json_path = './key.json'

# Replace "EFINE IT HERE" with your Google Cloud project ID (find it in the Cloud Console)
project_id = "contentgeni-515718"

# Construct the bucket name by appending '-bucket' to the project ID
bucket_name = project_id + '-bucket'

# Initializing a Flask application, which will serve as the backend of the web app
# static_folder specifies the folder for serving static files (e.g., CSS, JavaScript)
app = Flask(__name__, static_folder='static')


# Function to upload files to Google Cloud Storage (GCS)
def upload_to_gcs(bucket_name, source_file_name, destination_blob_name):
    """
    Uploads a file to a Google Cloud Storage bucket.

    Args:
        bucket_name: The name of your GCS bucket.
        source_file_name: Path to the local file you want to upload.
        destination_blob_name: The desired name/path for the file in the bucket.

    Example:
        upload_to_gcs('my-bucket', 'local_file.txt', 'folder/file_in_gcs.txt')

    Google Cloud Storage guide: https://cloud.google.com/storage/docs/uploading-objects
    """
    # Create a Google Cloud Storage client object to manage storage interactions
    storage_client = storage.Client()

    # Access the specific bucket in GCS using the provided bucket name
    bucket = storage_client.bucket(bucket_name)

    # Create a blob object (represents a file in GCS) for the target file
    blob = bucket.blob(destination_blob_name)

    # Upload the local file to the specified bucket and blob
    blob.upload_from_filename(source_file_name)


# Function to check if a file exists in a specific GCS bucket
def check_file_availability(bucket_name, session_id, file_name):
    """
    Checks whether a specific file exists in the Google Cloud Storage bucket.

    Args:
        bucket_name: The name of the bucket where the file should exist.
        session_id: A unique session ID used as a folder in the bucket.
        file_name: The name of the file to check for availability.

    Returns:
        True if the file exists, False otherwise.

    Example:
        check_file_availability('my-bucket', 'session123', 'image.jpg')
    """
    # Initialize a Google Cloud Storage client
    storage_client = storage.Client()

    # Get the GCS bucket object
    bucket = storage_client.bucket(bucket_name)

    # Construct the file's path in GCS (e.g., 'session123/image.jpg')
    blob = bucket.blob(f"{session_id}/{file_name}")

    # Check if the file exists in the bucket and return the result
    return blob.exists()


# Define the root (home) route of the web application
@app.route("/", methods=["GET", "POST"])
def home():
    """
    Displays the homepage and handles form submissions for generating content.

    HTTP Methods:
        - GET: Displays the homepage.
        - POST: Processes form input to start a session and triggers content generation.
    """
    # Handle form submission (POST request)
    if request.method == "POST":
        # Generate a unique session ID using UUID and a timestamp
        session_id = uuid.uuid4().hex + str(int(time.time() * 10e10))

        # Retrieve the text (keyword) input from the submitted form and remove extra spaces
        keyword = request.form.get("text").strip()

        # Define the local path for storing session-specific files
        session_path = os.path.join('./static', session_id)

        # Create the session directory if it doesn't already exist
        os.makedirs(session_path, exist_ok=True)

        # Construct a command to execute an external script (e.g., 'generate.py') with arguments
        command = [
            sys.executable,  # Path to the current Python interpreter
            'generate.py',  # Script to be executed
            '--keyword', keyword,  # Pass the keyword input as an argument
            '--json_path', json_path,  # Provide the path to the JSON key file
            '--project_id', project_id,  # Specify the Google Cloud project ID
            '--session_id', session_id,  # Pass the session ID for identification
            '--session_path', session_path,  # Specify the local path for session files
            '--bucket_name', bucket_name,  # Specify the GCS bucket name
        ]

        # Execute the external script as a separate process
        # subprocess.Popen(
        #     command,
        #     stdout=subprocess.PIPE,  # Capture standard output
        #     stderr=subprocess.PIPE,  # Capture standard error
        #     text=True  # Handle output as text (not bytes)
        # )
        log = open(os.path.join(session_path, "generate.log"), "w")
        subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, text=True)

        # Render the homepage with the session details after submission
        return render_template('index.html', session_id=session_id, keyword=keyword, bucket_name=bucket_name)
    else:
        # Handle GET requests by simply rendering the homepage
        return render_template('index.html')


# Define a route to fetch content for a specific session
@app.route('/content/<session_id>')
def content(session_id):
    """
    Dynamically retrieves content (image, audio, text) for a given session ID.

    Args:
        session_id: The unique identifier for the session.

    Returns:
        A JSON response with URLs or text content for available files.
    """
    # Construct URLs for potential files in the GCS bucket
    image_url = f"https://storage.googleapis.com/{bucket_name}/{session_id}/image.jpg"
    audio_url = f"https://storage.googleapis.com/{bucket_name}/{session_id}/audio.mp3"
    text_url = f"https://storage.googleapis.com/{bucket_name}/{session_id}/content.txt"

    # Check if the image file exists 
    #Comment out the false for images being used after pexelsgrep -n "image" templates/index.html
    image_available = check_file_availability(bucket_name, session_id, "image.jpg")

    # Check if the audio file exists
    audio_available = check_file_availability(bucket_name, session_id, "audio.mp3")

    # Initialize text content to None
    text_content = None

    # Check if the text file exists and fetch its content if available
    if check_file_availability(bucket_name, session_id, "content.txt"):
        response = requests.get(text_url)  # Perform an HTTP GET request to fetch the file
        if response.status_code == 200:  # Ensure the request was successful
            text_content = response.text.strip()  # Extract and clean up the text content

    # Return a JSON response with the available content
    return jsonify({
        'image_url': image_url if image_available else None,  # Provide image URL if it exists
        'audio_url': audio_url if audio_available else None,  # Provide audio URL if it exists
        'text_content': text_content  # Provide text content if available
    })


# Run the Flask development server when the script is executed directly
if __name__ == "__main__":
    # Start the server on host 0.0.0.0 (accessible externally) and port 8080
    app.run(host="0.0.0.0", port=8080)