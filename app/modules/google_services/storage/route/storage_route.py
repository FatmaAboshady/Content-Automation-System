from flask import Blueprint, request, jsonify
from app.modules.google_services.storage.service import storage_service

storage_route = Blueprint('storage_route', __name__, template_folder='templates')

@storage_route.route('/upload', methods=['POST'])
def upload_file_route():
    file = request.json.get('file')
    destination_path = request.json.get('destination_path')

    if file and destination_path:
        if storage_service.upload_file(file, destination_path):
            return jsonify({'message': 'File uploaded successfully'})
        else:
            return jsonify({'error': 'Failed to upload file'}), 500
    else:
        return jsonify({'error': 'File or destination path missing in request'}), 400

@storage_route.route('/download', methods=['GET'])
def download_file_route():
    destination_path = request.json.get('destination_path')
    file_path = request.json.get('file_path')

    if destination_path and file_path:
        if storage_service.download_file(destination_path, file_path):
            return jsonify({'message': 'File downloaded successfully'})
        else:
            return jsonify({'error': 'Failed to download file'}), 500
    else:
        return jsonify({'error': 'Destination path or file path missing in request'}), 400
    
@storage_route.route('/get_image_url', methods=['POST'])
def get_image_url():
    file_path = request.json.get('file_path')

    image_url = storage_service.get_image_url(file_path)

    if image_url:
        return jsonify({'image_url': image_url})
    return jsonify({'Error': 'Error in getting url'})

@storage_route.route('/stream_image', methods=['POST'])
def stream_image():
    file_path = request.json.get('file_path')

    image_url = storage_service.generate_image_signed_url(file_path)

    if image_url:
        return jsonify({'image_url': image_url})
    return jsonify({'Error': 'Error in getting url'})

@storage_route.route('/delete', methods=['DELETE'])
def delete_file_route():
    file_path = request.json.get('file_path')

    if file_path:
        if storage_service.delete_file(file_path):
            return jsonify({'message': 'File deleted successfully'})
        else:
            return jsonify({'error': 'Failed to delete file'}), 500
    else:
        return jsonify({'error': 'File path missing in request'}), 400