from openai import OpenAI
import os

from app.modules.openai.thread.schema.thread_schema import ThreadResponse

client = OpenAI()

openai_api_key = os.getenv('OPENAI_API_KEY')

def create_thread() -> ThreadResponse:
    thread = client.beta.threads.create(extra_headers = {'OpenAI-Beta': f"assistants=v2"})
    
    return thread

def get_thread(thread_id: str) -> ThreadResponse:
    thread = client.beta.threads.retrieve(thread_id, extra_headers = {'OpenAI-Beta': f"assistants=v2"})

    return(thread)

def delete_thread(thread_id: str) -> ThreadResponse:
    thread = client.beta.threads.delete(thread_id, extra_headers = {'OpenAI-Beta': f"assistants=v2"})

    return(thread)