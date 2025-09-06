from flask import Blueprint, make_response, request, jsonify
from app.core.auth.auth_schema import User
from app.modules.google_services.firestore.service import firestore_service
from app.core.auth import auth_service
from flask_jwt_extended import jwt_required

auth_route = Blueprint('auth_route', __name__, template_folder='templates')

@auth_route.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    request_data = User(**data)

    res = auth_service.signup(request_data)
    print(res)
    return jsonify(res)

@auth_route.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    res = auth_service.login(data)
    print(res)
    return jsonify(res)
