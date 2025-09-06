from openai import OpenAI
import os

from app.modules.openai.assistant.schema.assistant_schema import Assistant, AssistantResponse, AssistantsResponse

client = OpenAI()

openai_api_key = os.getenv('OPENAI_API_KEY')

def create_assistant(request_data: Assistant) -> AssistantResponse:
    assistant = client.beta.assistants.create(
        name = request_data.name,
        instructions = request_data.instructions,
        model = request_data.model,
        tools = [{'type' : 'code_interpreter'}],
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return assistant

def get_assistants() -> AssistantsResponse:
    my_assistants = client.beta.assistants.list(
        order='desc',
        limit='20',
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return(my_assistants)

def get_assistant(assistant_id: str) -> AssistantResponse:
    my_assistant = client.beta.assistants.retrieve(
        assistant_id,
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return(my_assistant)

def update_assistant(assistant_id, assistant_name = None, instructions = None, model = None, headers = None) -> AssistantResponse:
    update_data = {k : v for k, v in {'name' : assistant_name, 'instructions' : instructions, 'model' : model, 'extra_headers': headers}.items() if v is not None}

    updated_assistant = client.beta.assistants.update(
        assistant_id = assistant_id,
        **update_data,
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return updated_assistant

def delete_assistant(assistant_id: str) -> AssistantResponse:
    my_assistant = client.beta.assistants.delete(
        assistant_id,
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return(my_assistant)