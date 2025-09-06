from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
from flask_jwt_extended import jwt_required

from app.modules.wordpress.service import wordpress_service

wordpress_route = Blueprint('wordpress_route', __name__, template_folder='templates')

@wordpress_route.route('/blog_post', methods=['POST'])
@cross_origin()
@jwt_required()

def create_post():
    post_id = request.json.get('post_id')

    response = wordpress_service.create_post(post_id)

    if response:
        return jsonify({'Message': 'Post send to wordpress successfully'})
    return jsonify({'Error': 'Error in response'})

@wordpress_route.route('/stream_image', methods=['POST'])
@cross_origin()
@jwt_required()

def stream_image():
    image_path = request.json.get('image_path')
    alt = request.json.get('alt')
    description = request.json.get('description')
    caption = request.json.get('caption')

    response = wordpress_service.stream_image_to_wordpress(image_path, alt, description, caption)

    if response:
        return jsonify({'Message': 'Post send to wordpress successfully'})
    return jsonify({'Error': 'Error in response'})

@wordpress_route.route('/generate_token', methods=['POST'])
def generate_token():

    response = wordpress_service.generate_token()
    if response:
        return jsonify(response)
    return jsonify({'Error': 'Error in response'})

@wordpress_route.route('/verify_token', methods=['POST'])
def verify_token_route():
    authorization_token = request.json.get('token')
    if not authorization_token:
        return jsonify({'error': 'Token missing'}), 401
    
    print(authorization_token)

    response = wordpress_service.verify_token(authorization_token)
    return jsonify(response)

@wordpress_route.route('/delete_token', methods=['DELETE'])
def delete_token_route():
    authorization_token = request.json.get('token')
    if not authorization_token:
        return jsonify({'error': 'Token missing'}), 401

    response = wordpress_service.delete_token(authorization_token)
    return jsonify(response)