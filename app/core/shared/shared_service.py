import os
import secrets
import time

from flask_jwt_extended import get_jwt_identity
from app.modules.google_services.firestore.service import firestore_service
from app.modules.openai.message.schema.message_schema import Message
from app.modules.openai.message.service import message_service
from app.modules.openai.run.schema.run_schema import Run, RunWithThread
from app.modules.openai.run.service import run_service

blog_post_assistant_id = os.getenv('BLOG_POST_ASSISTANT_ID')

def create_secret_key():
    secret_key = secrets.token_urlsafe(32)
    print('secret_key', secret_key)

    return secret_key

def get_logged_in_user_name():
    current_user_id = get_jwt_identity()
    print('current_user', current_user_id)
    print(firestore_service.get_document('users', current_user_id))
    user = firestore_service.get_document('users', current_user_id)

    print('user_name', user['name'])

    return user['name']

def create_message_with_run(assistant_id: str, thread_id: str, content: str) -> Run:
    # print(assistant_id)

    message_service.create_message(Message(**{'thread_id': thread_id, 'content': content}))
    run = run_service.create_run(Run(**{'thread_id': thread_id, 'assistant_id': assistant_id}))
    # print(run, '====================')
    return run

def get_assistant_response(thread_id: str, run_id: str, sleep_time: int) -> Message:
    messages = []

    for _ in range(5):
        time.sleep(sleep_time)
        run = run_service.get_run(thread_id, run_id)

        if run.status == 'completed':
            print('Run is Completed')
            messages = message_service.get_messages(thread_id)
            break
        else:
            print('Run is in progress - Please Wait')
    return messages[0]

def create_message_get_response(assistant_id: str, thread_id: str, content: str, sleep: int):
    
    run = create_message_with_run(assistant_id, thread_id, content)
    message = get_assistant_response(thread_id, run.id, sleep)

    # print('thread id', thread_id)

    # print(message['content']['value'])
    return message['content']['value']

def create_thread_with_run(assistant_id: str, content):
    # print(content)
    created_run = run_service.create_thread_with_run(RunWithThread(**{'assistant_id': assistant_id, 'content': content}))

    # print(created_run)

    return created_run