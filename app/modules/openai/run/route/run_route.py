from flask import Flask, Blueprint, request, jsonify
from app.modules.openai.run.service import run_service
from app.core.utils.helpers import object_to_dict
from openai import OpenAI

from app.modules.openai.run.schema.run_schema import Run, RunStep, RunWithThread

client = OpenAI()

run_route = Blueprint('run_route', __name__, template_folder='templates')

@run_route.route('', methods=['POST'])
def create_run():
    data = request.get_json()
    request_data = Run(**data)

    run = run_service.create_run(request_data)
    if run:
        return jsonify({'Message': 'Run created successfully', 'Run': run.model_dump()})
  
    return jsonify({'Error': 'Error in creating run'})

@run_route.route('/threads', methods=['POST'])
def create_thread_with_run():
    data = request.get_json()
    request_data = RunWithThread(**data)

    run = run_service.create_thread_with_run(request_data)
    if run:
        return jsonify({'Message': 'Run created successfully', 'Run': run.model_dump()})
  
    return jsonify({'Error': 'Error in creating run'})

@run_route.route('', methods=['GET'])
def get_runs():
    thread_id = request.json.get('thread_id')

    runs = run_service.get_runs(thread_id)
    runs_list = [run.model_dump() for run in runs]

    return jsonify(runs_list)

@run_route.route('/steps', methods=['GET'])
def get_run_steps():
    data = request.get_json()
    request_data = RunStep(**data)

    run_steps = run_service.get_run_steps(request_data)
    run_steps_list = [run_step.model_dump() for run_step in run_steps]

    return jsonify(run_steps_list)

@run_route.route('/<run_id>', methods=['GET'])
def get_run(run_id):
    thread_id = request.json.get('thread_id')
    if not isinstance(thread_id, str):
        return jsonify({'error': 'Thread ID must be a string'}), 400

    run = run_service.get_run(thread_id, run_id)

    if run is None:
        return jsonify({'Error': 'run not found'}), 404

    return jsonify(run.model_dump())

@run_route.route('/<run_id>/steps/<step_id>', methods=['GET'])
def get_run_step(run_id):
    thread_id = request.json.get('thread_id')
    step_id = request.json.get('step_id')

    if not all(isinstance(param, str) for param in [thread_id, step_id, run_id]):
        return jsonify({'error': 'All parameters must be strings'}), 400
   
    run = run_service.get_run_step(thread_id, run_id, step_id)

    if run is None:
        return jsonify({'Error': 'run not found'}), 404

    return jsonify(run.model_dump())

@run_route.route('/<run_id>/cancel', methods=['POST'])
def cancel_run(run_id):
    thread_id = request.json.get('thread_id')

    if not isinstance(thread_id, str) or not isinstance(run_id, str):
        return jsonify({'error': 'Both thread_id and step_id must be strings'}), 400

    run = run_service.cancel_run(thread_id, run_id)

    if run is None:
        return jsonify({'Error': 'run not found'}), 404
    
    return jsonify({'Message': 'Run deleted successfully', 'Run': run.model_dump()})