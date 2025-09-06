from openai import OpenAI
import os

from app.modules.openai.run.schema.run_schema import Run, RunResponse, RunStep, RunStepResponse, RunWithThread, RunsResponse

client = OpenAI()

openai_api_key = os.getenv('OPENAI_API_KEY')

def create_run(request_data: Run) -> RunResponse:
    run = client.beta.threads.runs.create(
        thread_id = request_data.thread_id,
        assistant_id = request_data.assistant_id,
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return run

def create_thread_with_run(request_data: RunWithThread) -> RunResponse:
    run = client.beta.threads.create_and_run(
        assistant_id = request_data.assistant_id,
        thread = {
            'messages': [
            {'role': 'user', 'content': request_data.content}
            ]
        },
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )
    # print(run)
    return run

def get_runs(thread_id: str) -> RunsResponse:
    runs = client.beta.threads.runs.list(
        thread_id = thread_id,
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return(runs)

def get_run_steps(request_data: RunStep) -> RunsResponse:
    run_steps = client.beta.threads.runs.steps.list(
        thread_id = request_data.thread_id,
        run_id = request_data.run_id,
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return(run_steps)

def get_run(thread_id: str, run_id: str) -> RunResponse:
    run = client.beta.threads.runs.retrieve(
        thread_id = thread_id,
        run_id = run_id,
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return(run)

def get_run_step(thread_id: str, run_id: str, step_id: str) -> RunStepResponse:
    run = client.beta.threads.runs.steps.retrieve(
        thread_id = thread_id,
        run_id = run_id,
        step_id = step_id,
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return(run)

def cancel_run(thread_id: str, run_id: str) -> RunResponse:
    run = client.beta.threads.runs.cancel(
        thread_id = thread_id,
        run_id = run_id,
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return(run)