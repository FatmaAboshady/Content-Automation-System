from flask import Blueprint, jsonify, request
from app.core.shared import shared_service
shared_route = Blueprint('shared_route', __name__, template_folder='templates')

@shared_route.route('/create_secret_key', methods=['POST'])
def create_post():
    secret_key = shared_service.create_secret_key()

    return jsonify({
        'secret_key': secret_key
    })