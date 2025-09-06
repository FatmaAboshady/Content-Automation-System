from flask import Flask, Blueprint, request, jsonify
from app.modules.openai.message.service import message_service
from openai import OpenAI

from app.modules.openai.message.schema.message_schema import Message, MessageResponse

client = OpenAI()

message_route = Blueprint('message_route', __name__, template_folder='templates')

@message_route.route('', methods=['POST'])
def create_message():
    data = request.get_json()
    request_data = Message(**data)

    message = message_service.create_message(request_data)
    if message:
        return jsonify({'Message': 'Message created successfully', 'Message': message.model_dump()})

    return jsonify({'Error': 'Error in creating message'})

@message_route.route('', methods=['PUT'])
def get_messages():
    thread_id = request.json.get('thread_id')

    messages = message_service.get_messages(thread_id)
    if messages:
        return jsonify(messages)
    else:
        return jsonify({'Error': 'Message not found'}), 404

@message_route.route('<message_id>', methods=['GET'])
def get_message(message_id):
    thread_id = request.json.get('thread id')

    message = message_service.get_message(thread_id, message_id)
    if message is None:
      return jsonify({'Error': 'Message not found'}), 404

    return jsonify(message.model_dump())