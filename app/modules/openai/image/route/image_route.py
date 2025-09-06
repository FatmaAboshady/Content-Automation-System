from flask import Blueprint, request, jsonify
from app.modules.openai.image.service import image_service
from app.core.utils.helpers import object_to_dict
from openai import OpenAI

client = OpenAI()
image_route = Blueprint('image_route', __name__, template_folder='templates')

@image_route.route('', methods=['POST'])
def create_image():
    image_idea = request.json.get('image_idea')
    size = request.json.get('size')

    image = image_service.create_image(image_idea, size)

    if image:
        return jsonify({"Message": "Image created successfully", "image": image.model_dump()})

    return jsonify({"Error": "Error in creating image"})
