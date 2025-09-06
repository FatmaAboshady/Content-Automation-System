import requests
import base64
import os
from app.modules.google_services.firestore.service import firestore_service
from app.modules.google_services.storage.service import storage_service
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

WORKER_BASE_URL = os.getenv('WORKER_BASE_URL')
WORKER_AUTHORIZATION_TOKEN = os.getenv('WORKER_AUTHORIZATION_TOKEN')
WORKER_SECRET_KEY = os.getenv('WORKER_SECRET_KEY')

def get_auth_headers():
    wp_username = os.getenv('WP_USERNAME')
    wp_password = os.getenv('WP_PASSWORD')
    credentials = f"{wp_username}:{wp_password}"
    token = base64.b64encode(credentials.encode())
    return {'Authorization': 'Basic ' + token.decode('utf-8')}

def stream_image_to_wordpress(image_path, alt, description, caption):
    image_data = storage_service.stream_image_from_firebase(image_path)
    if image_data is None:
        raise Exception("Failed to stream image from Firebase Storage.")

    wp_url = os.getenv('WP_URL')
    media_url = f"{wp_url}/wp-json/wp/v2/media"
    
    headers = get_auth_headers()
    headers['Content-Disposition'] = f'attachment; filename="{image_path.split("/")[-1]}"'
    
    files = {'file': ('image.jpg', image_data, 'image/jpeg')}

    print('files===========', files)
    response = requests.post(media_url, headers=headers, files=files)

    if response.status_code == 201:
        media_data = response.json()
        media_id = media_data['id']

        update_url = f"{media_url}/{media_id}"
        update_data = {
            'alt_text': alt,
            'description': description,
            'caption': caption,
        }
        response = requests.post(update_url, headers=headers, json=update_data)

        if response.status_code == 200:
            return media_id
        else:
            raise Exception(f"Failed to update image metadata: {response.text}")
    else:
        raise Exception(f"Failed to upload image: {response.text}")

def decrypt_token(encrypted_token):
    try:
        encrypted_token_bytes = base64.b64decode(encrypted_token)

        iv = encrypted_token_bytes[:12]
        ciphertext = encrypted_token_bytes[12:-16]
        tag = encrypted_token_bytes[-16:]

        decryptor = Cipher(
            algorithms.AES(WORKER_SECRET_KEY.encode('utf-8')),
            modes.GCM(iv, tag),
            backend=default_backend()
        ).decryptor()

        decrypted_token = decryptor.update(ciphertext) + decryptor.finalize()

        return decrypted_token.decode('utf-8')
    except Exception as e:
        return {'error': f'Failed to decrypt token: {str(e)}'}

def generate_token():
    url = f"{WORKER_BASE_URL}/generate-token"
    headers = {'Authorization': WORKER_AUTHORIZATION_TOKEN}

    try:
        response = requests.post(url, headers=headers)
        response.raise_for_status()

        response_data = response.json()

        encrypted_token = response_data.get('token')
        if not encrypted_token:
            return {'error': 'No token returned from the Worker'}

        decrypted_token = decrypt_token(encrypted_token)

        return {
            'token': decrypted_token,
        }

    except requests.RequestException as e:
        return {'error': str(e)}

def verify_token(authorization_token):
    url = f"{WORKER_BASE_URL}/verify-token"
    headers = {'Authorization': authorization_token}
    
    try:
        response = requests.post(url, headers=headers)
        print(response, 'response.json()', response.json())
        print(response.json(), '--------------')
        return response.json()
    except requests.RequestException as e:
        return {'error': str(e)}

def delete_token(authorization_token):
    url = f"{WORKER_BASE_URL}/delete-token"
    headers = {'Authorization': authorization_token}

    try:
        response = requests.delete(url, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {'error': str(e)}

def upload_image(data):
    url = f"{WORKER_BASE_URL}/upload_image"
    try:
        response = requests.post(url, json=data)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {'error': str(e)}

def upload_image_to_wordpress(user_name, token, image_url, alt_text, description, caption):
    
    url = f"{WORKER_BASE_URL}/upload_image"
    headers = {'Authorization': token}
    payload = {
        'wpUsername': user_name,
        'alt': alt_text,
        'description': description,
        'caption': caption,
        'imageFile': image_url
    }

    print(payload)
    print(token)
    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()

        response_data = response.json()
        return response_data

    except Exception as e:
        return {'error': e}

def create_post(post_id: str):
    generated_token = generate_token()

    print(generated_token['token'])
    print(post_id)

    blog_post = firestore_service.get_document('blog_post', post_id)
    keyword = firestore_service.get_document('keyword', blog_post['_keyword'])

    image_overlay = blog_post['banner_image']

    thumbnail_image_path = f'blog_post/{post_id}/thumbnail-{image_overlay}.webp'
    banner_image_path = f'blog_post/{post_id}/banner-{image_overlay}.webp'

    thumbnail_image_url = storage_service.get_image_url(thumbnail_image_path)
    banner_image_url = storage_service.get_image_url(banner_image_path)

    user_name = blog_post['created_by'].strip().replace(" ", "").lower()

    print(user_name)

    print('blog_post', blog_post)
    print('keyword', keyword)
    print('image_url', thumbnail_image_url)

    thumbnail_media_id = upload_image_to_wordpress(user_name, generated_token['token'], thumbnail_image_url, blog_post['alt'], blog_post['description'], blog_post['caption'])

    print(thumbnail_media_id)
    banner_media_id = upload_image_to_wordpress(user_name, generated_token['token'], banner_image_url, blog_post['alt'], blog_post['description'], blog_post['caption'])
    print('media_id', thumbnail_media_id['id'])

    post_url = f"{WORKER_BASE_URL}/blog_post"
    headers = {'Authorization': generated_token['token']}
    post_data = {
        'wpUsername': user_name,
        "title": blog_post['title'],
        "content": blog_post['edited_post'],
        "status": "draft",
        "media_id": thumbnail_media_id['id'],
        'slug': blog_post['slug'],
        'excerpt': blog_post['excerpt'],
        "acf": {
            "banner_image": banner_media_id['id'],
            },
        "meta": {
            "_yoast_wpseo_title": blog_post['seo_title'],
            "_yoast_wpseo_metadesc": blog_post['meta_description'],
        },
    }

    print('banner_media_id', banner_media_id['id'])
    response = requests.post(post_url, headers=headers, json=post_data)

    if response.status_code == 201:
        # print(response.json())
        return response.json()
    else:
        # print(response.text)
        raise Exception(f"Failed to create post: {response.text}")