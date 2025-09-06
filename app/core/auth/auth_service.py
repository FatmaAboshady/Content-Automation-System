from flask import current_app
from flask_jwt_extended import create_access_token, create_refresh_token
import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, make_response
from app.core.auth.auth_model import UserModel
from app.core.auth.auth_schema import User
from app.modules.google_services.firestore.service import firestore_service
from flask_bcrypt import Bcrypt
from flask_bcrypt import check_password_hash

bcrypt = Bcrypt()

def decode_token(token):
    try:
        payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload['user_id']
    except jwt.ExpiredSignatureError:
        return 'Token expired. Please log in again.'
    except jwt.InvalidTokenError:
        return 'Invalid token. Please log in again.'

def token_required(func):

    @wraps(func)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')

        if not token:
            return jsonify({'message': 'Token is missing!'}), 401

        try:
            user_id = decode_token(token)
            if isinstance(user_id, str):
                return jsonify({'message': user_id}), 401

            kwargs['user_id'] = user_id
        except:
            return jsonify({'message': 'Token is invalid!'}), 401

        return func(*args, **kwargs)

    return decorated

def signup(request_data: User):
    print('request_data', request_data)
    user = firestore_service.get_documents_by_query('users', [
        {
            "field": "email",
            "operator": "EQUAL",
            "value": request_data.email
        }
    ])
    print('user', user)

    if not user:
        id = create_user_in_database(UserModel(**{
            'name': request_data.name,
            'email': request_data.email,
            'password': bcrypt.generate_password_hash(request_data.password).decode('utf-8'),
        }))
        print(id)
  
        return ('Successfully registered.')
    else:
        return ('User already exists. Please Log in.')

def generate_tokens(user_id):
    access_token = create_access_token(identity=user_id, expires_delta=timedelta(days=1825))
    # access_token = create_access_token(identity=user_id, expires_delta=None)

    refresh_token = create_refresh_token(identity=user_id)
    return access_token, refresh_token

def login(request_data):
    user = firestore_service.get_documents_by_query('users', [
        {
            "field": "email",
            "operator": "EQUAL",
            "value": request_data['email']
        }
    ])

    if user:
        stored_password = user[0].get('password')
        if check_password_hash(stored_password, request_data['password']):
            user_id = user[0]['id']
            access_token, refresh_token = generate_tokens(user_id)
            print({'access_token': access_token, 'refresh_token': refresh_token})
            return {
                'access_token': access_token,
                'refresh_token': refresh_token
            }
        else:
            return {
                'Error': 'Invalid email or password'
            }
    else:
        return {
            'Error': 'User not found'
        }
    
def create_user_in_database(user: UserModel):
    user_id = firestore_service.create_document_auto_id('users', {
        'name': user.name,
        'email': user.email,
        'password': user.password
    })

    return user_id