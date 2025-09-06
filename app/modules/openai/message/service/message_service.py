from openai import OpenAI
import os

from app.modules.openai.message.schema.message_schema import Message, MessageListResponse, MessageResponse

client = OpenAI()

openai_api_key = os.getenv('OPENAI_API_KEY')

def create_message(request_data: Message) -> MessageResponse:
    message = client.beta.threads.messages.create(
            request_data.thread_id,
            role = 'user',
            content = request_data.content,
            extra_headers = {'OpenAI-Beta': f"assistants=v2"}
        )

    return message

def get_messages(thread_id: str) -> MessageListResponse:
    thread_messages = client.beta.threads.messages.list(
        thread_id,
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    messages = []
    for message in thread_messages.data:
        messages.append(
            {
                'id': message.id,
                'object': message.object,
                'created_at': message.created_at,
                'thread_id': message.created_at,
                'assistant_id': message.assistant_id,
                'run_id': message.run_id,
                'role': message.role,
                'content': {
                    'type': message.content[0].type,
                    'value': message.content[0].text.value
                }
            }
        )

    return(messages)

def get_message(thread_id: str, message_id: str) -> Message:
    message = client.beta.threads.messages.retrieve(
        thread_id = thread_id,
        message_id = message_id,
        extra_headers = {'OpenAI-Beta': f"assistants=v2"}
    )

    return message