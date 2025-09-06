import datetime
from firebase_admin import storage, credentials, initialize_app
from app.modules.google_services.firebase.firebase_auth import firebase_initialized
from google.cloud import storage as gcs
import io

def initialize_storage():
    try:
        cred_file = CRED_FILE
        cred = credentials.Certificate(cred_file)
        print("Firebase Storage initialized successfully.")

    except Exception as e:
        print(f"Error initializing Firebase Storage: {e}")

def upload_file(file_path, destination_path):
    try:
        bucket = storage.bucket()
        blob = bucket.blob(destination_path)
        blob.upload_from_filename(file_path)

        expiration_time = datetime.datetime.now() + datetime.timedelta(3600)
        download_url = blob.generate_signed_url(expiration=expiration_time)
        return download_url

    except Exception as e:
        print(f"Error uploading file to Firebase Storage: {e}")
        return False

# Stream image from Firebase Storage (used to upload directly to WordPress)
def stream_image_from_firebase(image_path):
    try:
        bucket = storage.bucket()
        blob = bucket.blob(image_path)

        # Stream image data into memory as BytesIO object
        image_data = io.BytesIO()
        blob.download_to_file(image_data)
        image_data.seek(0)  # Reset the pointer to the start of the file

        print(image_data)
        return image_data
    except Exception as e:
        print(f"Error streaming image from Firebase Storage: {e}")
        return None

def download_file(destination_path, file_path):
    try:
        bucket = storage.bucket()
        blob = bucket.blob(file_path)
        blob.download_to_filename(destination_path)
        print('download')
        return True

    except Exception as e:
        print(f"Error downloading file from Firebase Storage: {e}")
        return False
    
def get_image_url(image_path):
    try:
        bucket = storage.bucket()
        blob = bucket.blob(image_path)

        expiration_time = datetime.datetime.now() + datetime.timedelta(3600)
        signed_url = blob.generate_signed_url(expiration=expiration_time)


        print('+++++++++++++++++++++++++++++++++++++++++++++++++++++++++', signed_url)

        return signed_url

    except Exception as e:
        print(f"Error getting image url from Firebase Storage: {e}")
        return False

def delete_file(file_path):
    try:
        bucket = storage.bucket()
        blob = bucket.blob(file_path)
        blob.delete()
        return True

    except Exception as e:
        print(f"Error deleting file from Firebase Storage: {e}")
        return False