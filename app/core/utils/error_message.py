from flask import jsonify
from pydantic import ValidationError
from werkzeug.exceptions import HTTPException
from werkzeug.exceptions import Unauthorized
from jwt.exceptions import DecodeError
from jwt.exceptions import ExpiredSignatureError

def handle_validation_error(e):
    errors = [{'field': error['loc'][0], 'message': error['msg']} for error in e.errors()]
    return jsonify({'error': 'Validation error in request data', 'details': errors}), 400

def handle_jwt_decode_error(e):
    return jsonify({"error": "Invalid token format"}), 400

def handle_missing_auth_header_error(e):
    return jsonify({"error": "Authorization header is missing"}), 401

def handle_expired_signature_error(e):
    return jsonify({'error': 'Token has expired'}), 401

def handle_http_exception(e):
    return jsonify({"error": e.description}), e.code

def handle_unexpected_error(e):
    error_message = str(e)

    if isinstance(e, Exception) and hasattr(e, 'response') and e.response is not None:
        error_data = e.response.json()
        error_message = error_data.get('error', {}).get('message', error_message)

    return jsonify({'error': f'Unexpected error: {error_message}'})

def register_error_handlers(app):
    app.register_error_handler(ValidationError, handle_validation_error)
    app.register_error_handler(DecodeError, handle_jwt_decode_error)
    app.register_error_handler(HTTPException, handle_http_exception)
    app.register_error_handler(Exception, handle_unexpected_error)
    app.register_error_handler(ExpiredSignatureError, handle_expired_signature_error)
    app.register_error_handler(401, handle_missing_auth_header_error)
