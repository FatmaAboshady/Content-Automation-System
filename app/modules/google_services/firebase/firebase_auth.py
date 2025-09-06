import os
from firebase_admin import credentials, initialize_app

firebase_initialized = False

def initialize_firebase():
    global firebase_initialized

    if not firebase_initialized:
        try:
            cred_file = os.path.abspath(CRED_FILE)
            print(f'Absolute path to ai.json: {cred_file}')
            print(f'File exists: {os.path.exists(cred_file)}')

            cred = credentials.Certificate(cred_file)
            initialize_app(cred, {
                'storageBucket': 'iqra-ai.appspot.com'
            })
            print("Firebase initialized successfully.")
            firebase_initialized = True
        except Exception as e:
            print(f"Error initializing Firebase: {e}")