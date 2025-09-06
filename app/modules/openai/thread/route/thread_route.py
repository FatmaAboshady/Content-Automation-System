from flask import Flask, Blueprint, request, jsonify
from app.modules.openai.thread.service import thread_service
from openai import OpenAI

thread_route = Blueprint('thread_route', __name__, template_folder='templates')

@thread_route.route('', methods=['POST'])
def create_thread():
   thread = thread_service.create_thread()
   if thread:
      return jsonify({'Message': 'Thread created successfully', 'Thread_id': thread.id})
   
   return jsonify({'Error': 'Error in creating thread'})

@thread_route.route('/<thread_id>', methods=['GET'])
def get_thread(thread_id):
   thread = thread_service.get_thread(thread_id)
   if thread is None:
      return jsonify({'Error': 'Thread not found'}), 404
    
   return jsonify(thread.model_dump())

@thread_route.route('/<thread_id>', methods=['DELETE'])
def delete_thread(thread_id):
   thread = thread_service.delete_thread(thread_id)
   if thread is None:
      return jsonify({'Error': 'Thread not found'}), 404
   
   return jsonify({'Message': 'Thread deleted successfully', 'Thread': thread.model_dump()})