#@title The "generate.py" (Do Not Run This Cell)

# Importing the io library for handling input and output operations, such as reading and writing files in memory
# Documentation: https://docs.python.org/3/library/io.html
import io

# Importing the os module to interact with the operating system, including file and directory operations
# Documentation: https://docs.python.org/3/library/os.html
import os

# Importing the random module to generate random numbers and perform random operations like shuffling
# Documentation: https://docs.python.org/3/library/random.html
import random

# Importing the time module to work with time-related functions, such as delays and timestamps
# Documentation: https://docs.python.org/3/library/time.html
import time

# Importing the sys module to interact with the Python interpreter, accessing command-line arguments and system-specific parameters
# Documentation: https://docs.python.org/3/library/sys.html
import sys

# Importing the uuid module to generate universally unique identifiers, useful for creating unique session IDs
# Documentation: https://docs.python.org/3/library/uuid.html
import uuid

# Importing the shutil module for high-level file operations like copying and removing files
# Documentation: https://docs.python.org/3/library/shutil.html
import shutil

# Importing the argparse module to parse command-line arguments, making scripts flexible and user-friendly
# Documentation: https://docs.python.org/3/library/argparse.html
import argparse

# Importing the json module to work with JSON data, enabling parsing and serialization
# Documentation: https://docs.python.org/3/library/json.html
import json

# Importing the requests library to make HTTP requests, useful for interacting with web APIs
# Documentation: https://docs.python-requests.org/en/latest/
import requests

# Importing the base64 module for encoding and decoding data in base64, commonly used for handling binary data in text formats
# Documentation: https://docs.python.org/3/library/base64.html
import base64

# Importing the vertexai library to interact with Google Cloud's Vertex AI for machine learning tasks
# Documentation: https://cloud.google.com/vertex-ai/docs
import vertexai

# Importing specific classes from vertexai.generative_models for working with generative AI models and safety settings
from vertexai.generative_models import GenerativeModel, Part, SafetySetting

# Importing the Pexels API client to search and retrieve stock photos from Pexels
# Documentation: https://github.com/pexels/pexels-api-client
from pexelsapi.pexels import Pexels

# Importing RequestException to handle exceptions that may occur during HTTP requests
from requests.exceptions import RequestException

# Importing PIL (Python Imaging Library) modules for image processing, such as creating and editing images
# Documentation: https://pillow.readthedocs.io/
from PIL import Image, ImageDraw, ImageFont

# Importing the Google Cloud Text-to-Speech client to convert text into spoken audio
# Documentation: https://cloud.google.com/text-to-speech/docs/reference/libraries
from google.cloud import texttospeech

# Importing AudioSegment from pydub for audio manipulation, such as combining audio clips and adding effects
# Documentation: https://github.com/jiaaro/pydub
from pydub import AudioSegment

# Importing the Sine generator from pydub to create sine wave audio tones
from pydub.generators import Sine

# Importing the Google Cloud Storage client to interact with Google Cloud Storage buckets for file storage
# Documentation: https://cloud.google.com/storage/docs/reference/libraries
from google.cloud import storage


# Defining a function to upload files to Google Cloud Storage (GCS)
def upload_to_gcs(bucket_name, source_file_name, destination_blob_name):
    # Initialize the Google Cloud Storage client
    storage_client = storage.Client()

    # Access the specific GCS bucket by its name
    bucket = storage_client.bucket(bucket_name)

    # Create a blob object in the bucket representing the destination file
    blob = bucket.blob(destination_blob_name)

    # Upload the local file to the specified blob in GCS
    # This transfers the file from the local filesystem to the cloud storage bucket
    blob.upload_from_filename(source_file_name)

    # Set cache-control metadata to prevent caching of the uploaded file by browsers
    # This ensures that the latest version is always fetched
    blob.cache_control = 'no-store, no-cache, must-revalidate, max-age=0'

    # Apply the updated metadata to the blob in GCS
    blob.patch()


# Defining a function to generate text using Vertex AI's generative models
# The decorator @response_certainty(3) is commented out but can be used to modify function behavior if defined
#@response_certainty(3)
def generate_text(prompt,
                  project_id,
                  temperature=1,
                  top_p=0.95,
                  model_name="gemini-3.5-flash", # modified
                  location="global",
                  stream=True):
    # Configuration dictionary for text generation parameters
    generation_config = {
        "max_output_tokens": 8192,  # Maximum number of tokens to generate
        "temperature": temperature,  # Controls randomness in generation; higher values mean more random
        "top_p": top_p,  # Nucleus sampling parameter to limit the pool of tokens considered
        "response_mime_type": "application/json",  # Specifies the MIME type of the response
    }

    # List of safety settings to control the content generated by the AI model
    # These settings help prevent the generation of harmful or inappropriate content
    safety_settings = [
        SafetySetting(
            category=SafetySetting.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
            threshold=SafetySetting.HarmBlockThreshold.OFF
        ),
        SafetySetting(
            category=SafetySetting.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
            threshold=SafetySetting.HarmBlockThreshold.OFF
        ),
        SafetySetting(
            category=SafetySetting.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
            threshold=SafetySetting.HarmBlockThreshold.OFF
        ),
        SafetySetting(
            category=SafetySetting.HarmCategory.HARM_CATEGORY_HARASSMENT,
            threshold=SafetySetting.HarmBlockThreshold.OFF
        ),
    ]

    # Initialize Vertex AI with the specified Google Cloud project and location
    vertexai.init(project=project_id, location=location)

    # Load the specified generative model by name
    model = GenerativeModel(model_name)

    # Generate content by providing the prompt and configuration settings to the model
    responses = model.generate_content(
        [prompt],  # List of prompts to generate content for
        generation_config=generation_config,  # Pass the generation configuration
        safety_settings=safety_settings,  # Apply safety settings
        stream=stream,  # Whether to stream the responses
    )

    # Combine all streamed responses into a single JSON object and parse it
    return json.loads(''.join([response.text for response in responses]))


# Defining a function to search for photos on Pexels API for a specific page
def search_pexel_one_page(query: str, page_number: int, pexel):
    try:
        # Validate that the page number is a positive integer
        if page_number < 1:
            raise ValueError("Page number must be a positive integer.")

        # Perform the API call to search for photos with the given query and page number
        response = pexel.search_photos(query=query,
                                       orientation='',
                                       size='',
                                       color='',
                                       locale='',
                                       page=page_number,
                                       per_page=80)

        # Check if the response contains the 'photos' key, indicating successful retrieval
        if 'photos' not in response:
            raise KeyError("The response does not contain 'photos' key.")

        # Return the response containing photo data
        return response

    # Handle network-related exceptions that may occur during the API call
    except RequestException as e:
        print(f"Network error occurred while fetching photos for query '{query}' on page {page_number}: {e}")
        return None  # Return None if a network error occurs

    # Handle value-related exceptions, such as invalid page numbers
    except ValueError as e:
        print(f"Invalid value error: {e}")
        return None  # Return None if a value error occurs

    # Handle key-related exceptions, such as missing 'photos' in the response
    except KeyError as e:
        print(f"Unexpected response structure: {e}")
        return None  # Return None if the response structure is unexpected

    # Handle any other unforeseen exceptions
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None  # Return None for any other unforeseen errors


# Defining a function to search for multiple photos on Pexels across multiple pages
def search_pexel_photos(keyword: str, pexel, total_pages: int = 3, total_images: int = 1):
    try:
        # Validate that the total number of pages is a positive integer
        if total_pages < 1:
            raise ValueError("Total pages must be a positive integer.")

        # Perform searches across the specified number of pages
        search_results = [search_pexel_one_page(keyword, page_number, pexel)
                          for page_number in range(1, total_pages + 1)]
        urls = []  # Initialize a list to store image URLs

        # Process each search result page obtained from the Pexels API
        for search_result in search_results:
            if search_result is None:  # Skip processing if the page search failed
                continue

            # Loop over each photo in the 'photos' key of the search result
            for photo in search_result.get('photos', []):
                # Extract the 'src' dictionary, which contains URLs of the image in various resolutions
                src = photo.get('src')
                if src:
                    # Get the list of resolution keys and choose the second highest available resolution
                    keys = list(src.keys())
                    if keys:
                        url = src.get(keys[-2])  # Access the second highest-resolution URL
                        if url:
                            urls.append(url)  # Append the URL to the list if it exists

        # If URLs were found, shuffle them and return the specified number of random URLs
        if urls:
            random.shuffle(urls)  # Introduce randomness by shuffling the URLs
            if len(urls) < total_images:
                total_images = len(urls)
            return urls[:total_images]  # Return the first 'total_images' URLs after shuffling

        # If no URLs are found after processing all pages, print a message
        print("No URLs found for the given keyword.")
        return None

    # Handle value-related exceptions, such as invalid parameters
    except ValueError as e:
        print(f"Invalid value error: {e}")
        return None  # Return None for invalid parameter errors

    # Handle any other unforeseen exceptions during the multi-page search
    except Exception as e:
        print(f"An unexpected error occurred during search: {e}")
        return None  # Return None for any other unforeseen errors

def pixabay_search_image(keyword, api_key, timeout=10):
    params = {
        "key": api_key,
        "q": keyword,
        "image_type": "photo",
        "orientation": "horizontal",
        "safesearch": "true",
        "per_page": 3,  # Pixabay accepts 3-200
    }
    resp = requests.get("https://pixabay.com/api/", params=params, timeout=timeout)
    resp.raise_for_status()
    hits = resp.json().get("hits", [])
    return hits[0]["webformatURL"] if hits else None

# Defining a function to convert text to speech and save it as an MP3 file with added silence
def text2speech(text, filename, silence_duration_ms=500):  # 500ms of silence
    """
    Generates speech from text with silence added at the beginning and end, and saves it as an MP3 file.

    Args:
        text (str): The text to convert to speech.
        filename (str): The name of the output MP3 file.
        silence_duration_ms (int): Duration of silence in milliseconds to add before and after the speech.
    """
    # Initialize the Google Cloud Text-to-Speech client
    client = texttospeech.TextToSpeechClient()

    # Create a synthesis input object with the provided text
    input_text = texttospeech.SynthesisInput(text=text)

    # Define the voice parameters, selecting language and specific voice
    voice = texttospeech.VoiceSelectionParams(
        language_code="en-US",  # Language of the voice
        name="en-US-Chirp3-HD-Kore",  # Specific voice name
    )

    # Define the audio configuration, including encoding and speaking rate
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3,  # Output format
        speaking_rate=1  # Normal speaking rate
    )

    # Perform the text-to-speech request with the specified input, voice, and audio configuration
    response = client.synthesize_speech(
        request={"input": input_text, "voice": voice, "audio_config": audio_config}
    )

    # Load the MP3 audio content from the response into an AudioSegment object for manipulation
    speech_audio = AudioSegment.from_file(io.BytesIO(response.audio_content), format="mp3")

    # Generate silence using AudioSegment.silent() with the specified duration
    silence = AudioSegment.silent(duration=silence_duration_ms)

    # Concatenate silence before and after the speech audio to create the final audio segment
    final_audio = silence + speech_audio + silence

    # Export the final audio segment as an MP3 file with the specified filename
    final_audio.export(filename, format="mp3")


# Defining a function to generate content by combining text, image, and audio based on a keyword
def generate_content(keyword, project_id, session_id, bucket_name, session_path, pexel):
    # Create a prompt for generating introductory content relevant to the keyword
    prompt = f"Provide five paragraphs of introductory content relevant to '{keyword}.' \
               Your response is in JSON with the paragraph number as key and the content as value."

    # Step 1: Generate text content using the generate_text function
    df_paragraphs = generate_text(prompt, project_id)
    # Combine all paragraphs into a single string separated by two newlines
    content = '\n\n'.join(list(df_paragraphs.values()))
    # Define the path to save the generated content locally
    content_path = os.path.join(session_path, "content.txt")
    # Write the generated content to the content.txt file
    with open(content_path, 'w') as f:
        f.write(content)

    # Step 2: Fetch an image from Pixabay (optional - a failure here must not break text/audio)
    image_path = None
    try:
        with open(os.environ["GOOGLE_APPLICATION_CREDENTIALS"]) as f:
            pixabay_key = json.load(f).get("PixabayAPI")
        if not pixabay_key:
            raise RuntimeError("PIXABAY_API_KEY is not set")
        image_url = pixabay_search_image(keyword, pixabay_key)
        if image_url is None:
            print(f"No Pixabay image found for '{keyword}'")
        else:
            response = requests.get(image_url, timeout=20)
            response.raise_for_status()
            image_path = os.path.join(session_path, "image.jpg")
            with open(image_path, "wb") as file:
                file.write(response.content)
    except Exception as e:
        print(f"Image step skipped: {e}")
        image_path = None


    # Step 3: Convert the generated text content to speech and save as an MP3 file
    audio_path = os.path.join(session_path, "audio.mp3")
    # Add silence before and after the content and generate the audio file
    text2speech("    " + content + "    ", audio_path)

    # Step 4: Define the final paths for content, image, and audio to be uploaded to GCS
    content_path_final = os.path.join(f"{session_id}", "content.txt")
    image_path_final = os.path.join(f"{session_id}", "image.jpg")
    audio_path_final = os.path.join(f"{session_id}", "audio.mp3")

    # Upload the content.txt file to GCS
    upload_to_gcs(bucket_name, content_path, content_path_final)
    # Upload the image.jpg file to GCS
    upload_to_gcs(bucket_name, image_path, image_path_final)
    # Upload the audio.mp3 file to GCS
    upload_to_gcs(bucket_name, audio_path, audio_path_final)

    # Pause the script for 5 seconds to ensure all uploads are completed
    time.sleep(5)


# Defining a function to parse command-line arguments using argparse
def get_args():
    # Help information to display when the user requests help
    arg_help = '''
               Some Help Information Here
               '''
    # Initialize the ArgumentParser with program name, epilog, and description
    parser = argparse.ArgumentParser(prog        = 'Generator',
                                     epilog      = '** Version 20241122 **',
                                     description = arg_help)

    # Add argument for session_id with short and long flags, default value, type, and help description
    parser.add_argument('-session_id',
                        '--session_id',
                        default = None,
                        type    = str,
                        help    = 'a random string representing session id')

    # Add argument for project_id with short and long flags, default value, type, and help description
    parser.add_argument('-project_id',
                        '--project_id',
                        default = None,
                        type    = str,
                        help    = 'project id from google cloud')

    # Add argument for json_path with short and long flags, default value, type, and help description
    parser.add_argument('-json_path',
                        '--json_path',
                        default = None,
                        type    = str,
                        help    = 'google cloud json_path')

    # Add argument for keyword with short and long flags, default value, type, and help description
    parser.add_argument('-keyword',
                        '--keyword',
                        default = None,
                        type    = str,
                        help    = 'keyword')

    # Add argument for session_path with short and long flags, default value, type, and help description
    parser.add_argument('-session_path',
                        '--session_path',
                        default = None,
                        type    = str,
                        help    = 'session_path')

    # Add argument for bucket_name with short and long flags, default value, type, and help description
    parser.add_argument('-bucket_name',
                        '--bucket_name',
                        default = None,
                        type    = str,
                        help    = 'bucket_name')

    # Parse and return the arguments provided by the user
    return parser.parse_args()


# Defining the main function to execute the script's primary functionality
def main():
    # Parse command-line arguments and store them in 'args'
    args = get_args()

    # Set the environment variable for Google Cloud credentials using the provided JSON path
    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = args.json_path

    # Define the Pexels API key (replace 'DEFINE IT HERE' with your actual API key)
    #pexel_api_key = 'DEFINE IT HERE'  # no pexels available at this time
    # Initialize the Pexels API client with the provided API key
    #pexel = Pexels(pexel_api_key)

    # Call the generate_content function with the parsed arguments and Pexels client
    generate_content(args.keyword,
                     args.project_id,
                     args.session_id,
                     args.bucket_name,
                     args.session_path,
                     None)


# Entry point of the script
# This ensures that the main function runs only when the script is executed directly, not when imported as a module
if __name__ == '__main__':
    # Execute the main function
    main()