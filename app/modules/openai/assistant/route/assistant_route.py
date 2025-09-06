from flask import Blueprint, request, jsonify
from app.modules.openai.assistant.service import assistant_service
from app.core.utils.helpers import object_to_dict
from openai import OpenAI

from app.modules.openai.assistant.schema.assistant_schema import Assistant

client = OpenAI()
assistant_route = Blueprint('assistant_route', __name__, template_folder='templates')

@assistant_route.route('', methods=['POST'])
def create_assistant():
    data = request.get_json()
    request_data = Assistant(**data)

    assistant = assistant_service.create_assistant(request_data)
    if assistant:
        return jsonify({'Message': 'Assistant created successfully', 'Assistant': assistant.model_dump()})
    return jsonify({'Error': 'Error in creating assistant'})

@assistant_route.route('', methods=['GET'])
def get_assistants():
    assistants = assistant_service.get_assistants()

    assistants_list = [assistant.model_dump() for assistant in assistants]

    print(assistants)
    return jsonify({
        'object': assistants.object,
        'data': assistants_list,
        'first_id': assistants.first_id,
        'last_id': assistants.last_id,
        'has_more': assistants.has_more
    })

@assistant_route.route('/<assistant_id>', methods=['GET'])
def get_assistant(assistant_id):
    assistant = assistant_service.get_assistant(assistant_id)

    if assistant is None:
        return jsonify({'Error': 'Assistant not found'}), 404

    return jsonify(assistant.model_dump())

@assistant_route.route('/<assistant_id>', methods=['POST'])
def update_assistant(assistant_id):
    name = request.json.get('name')
    instructions = request.json.get('instructions')
    headers = request.json.get('header')

    assistant = assistant_service.update_assistant(assistant_id, name, instructions, headers)

    if assistant is None:
        return jsonify({'Error': 'Assistant not found'}), 404

    return jsonify(assistant.model_dump())

@assistant_route.route('/<assistant_id>', methods=['DELETE'])
def delete_assistant(assistant_id):
    assistant = assistant_service.delete_assistant(assistant_id)

    if assistant is None:
        return jsonify({'Error': 'Assistant not found'}), 404

    return jsonify({'Message': 'Assistant deleted successfully', 'Assistant': assistant.model_dump()})
