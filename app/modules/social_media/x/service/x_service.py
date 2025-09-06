from datetime import datetime, timezone
import threading
import time
import pytz
from dotenv import load_dotenv
import requests
import schedule
import tweepy
import os
from flask import Flask, jsonify, abort

from app.modules.social_media.x.schema.x_schema import PostId, UpdateScheduledXBlogPost, XPost

from app.core.shared import shared_service

from app.modules.google_services.storage.service import storage_service
from app.modules.google_services.firestore.service import firestore_service

from google.cloud import firestore

load_dotenv()

x_app_id = os.getenv('X_APP_ID')
x_access_token = os.getenv('X_ACCESS_TOKEN')
x_access_token_secret = os.getenv('X_ACCESS_TOKEN_SECRET')
x_consumer_key = os.getenv('X_CONSUMER_KEY')
x_consumer_secret = os.getenv('X_CONSUMER_SECRET')
x_bearer_token = os.getenv('X_BEARER_TOKEN')
blog_post_assistant_id = os.getenv('BLOG_POST_ASSISTANT_ID')

def authenticate():
    client = tweepy.Client(x_bearer_token, x_consumer_key, x_consumer_secret, x_access_token , x_access_token_secret)

    auth = tweepy.OAuth1UserHandler(x_consumer_key, x_consumer_secret, x_access_token, x_access_token_secret)
    api = tweepy.API(auth, wait_on_rate_limit=True)

    return client, api

def create_x_blog_post(request_data: XPost):
    try:
        blog_post = firestore_service.get_document('blog_post', request_data["blog_post_id"])
        print(blog_post)

        keyword = firestore_service.get_document('keyword', blog_post['_keyword'])

        caption = shared_service.create_message_get_response(blog_post_assistant_id, blog_post['thread_id'], f'Write attractive X (Twitter) post with {keyword["title"]} keyword to share this blog post on it with appropriate emojis and add this link {request_data["link"]} to it', 5)

        image_path = f'blog_post/{request_data["blog_post_id"]}/new.webp'

        image_url = storage_service.get_image_url(image_path)

        if not caption:
            abort(500, description='error in creating post text from ChatGPT')

        data = {
            'created_at': datetime.now(timezone.utc),
            'created_by': request_data['user_name'],
            'last_updated_at': datetime.now(timezone.utc),
            'last_updated_by': request_data['user_name'],
            'caption': caption,
            '_blog_post_id': request_data['blog_post_id'],
            '_keyword': blog_post['_keyword'],
            'image_url': image_url,
            'image_type': blog_post["thumbnail_image"]
            }

        x_post_id = firestore_service.create_document_auto_id('x_post', data)

        return {
            'caption': caption,
            'image': image_url,
            'keyword': keyword['title'],
            'x_post_id': x_post_id,
            'image_url': image_url,
            'image_type': blog_post["thumbnail_image"]
        }

    except Exception as e:
        print("Error:", e)
        abort(e.code, e.description)

def schedule_job(x_post_id, blog_post_id, post_text):
        print(x_post_id, blog_post_id, post_text)
        client, api = authenticate()

        destination_path = 'app/core/assets/images/x_post/post.webp'
        image_path = f'blog_post/{blog_post_id}/thumbnail.webp'

        downloaded = storage_service.download_file(destination_path, image_path)
        print(downloaded)

        media_id = api.media_upload(filename=destination_path).media_id_string
        print(media_id)

        post = client.create_post(text=post_text, media_ids=[media_id])
        print('post', post)

        post_id = post.data['id']
        print('post_id', post_id)

        os.remove('app/core/assets/images/x_post/post.webp')

        firestore_service.update_document('x_post', x_post_id, {'x_post_ids': firestore.ArrayUnion([post_id])})

def schedule_post(request_data):
    x_post = firestore_service.get_document('x_post', request_data['x_post_id'])

    if not x_post:
        raise ValueError(f'Post id {request_data["x_post_id"]} is not correct')

    start_schedule(request_data['schedule_dict'], request_data['x_post_id'], x_post['_blog_post_id'], x_post['post_text'])

def create_schedule(schedule_dict, x_post_id, blog_post_id, post_text):
    for date, time_str in schedule_dict.items():
        print('create schedule')
        schedule.every().day.at(time_str).do(lambda: schedule_job(x_post_id, blog_post_id, post_text)).tag(date)

def run_schedule():
    while True:
        schedule.run_pending()
        time.sleep(1)

def start_schedule(schedule_dict, x_post_id, blog_post_id, post_text):
    print('start schedule', datetime.now())
    create_schedule(schedule_dict, x_post_id, blog_post_id, post_text)
    schedule_thread = threading.Thread(target=run_schedule)
    schedule_thread.start()

def delete_post(request_data: PostId):
    try:
        client, api = authenticate()
        response = client.delete_post(request_data['x_post_id'])

        post = get_post(request_data)

        if not post and request_data['x_post_id'] not in post[0]['x_post_ids']:
            abort(404, description="Post not found")

        new_x_post_ids = [id for id in post[0]['x_post_ids'] if id != request_data['x_post_id']]

        firestore_service.update_document('x_post', post[0]['id'], {'x_post_ids': new_x_post_ids})

        return response.data['deleted']

    except requests.RequestException as e:
        print(f'Error deleting post: {str(e)}')
        return None
    
def stop_schedule():
    schedule.clear()
    return 'true'

def get_user_id():
    client, api = authenticate()
    id = client.get_me().data.id
    print(id)
    return id

def get_post(request_data: PostId):
    print(request_data)
    post = firestore_service.get_documents_by_query('x_post', [
        {
            "field": "x_post_ids",
            "operator": "ARRAY_CONTAINS",
            "value": request_data['x_post_id']
        }
    ])
    if not post:
        # raise ValueError('Post not found')
        abort(404, description="Post not found")

    print('post', post)
    return post

def test():
    load_dotenv()
    client, api = authenticate()
    res = client.get_users_posts(id=1771855319825625088)
    print(res)
    return res


def get_x_blog_post(post_id):
    print('--------------------', post_id)
    post = firestore_service.get_documents_by_query('x_post', [
    {
        "field": "_blog_post_id",
        "operator": "EQUAL",
        "value": post_id
    }])
    print('--------------------', post)

    if not post:
        return {
            'error': 'post not found'
        }

    print('post', post)
    return post

def schedule(x_post_id, schedule_times):
    print('-------------------------',x_post_id, schedule_times)

    data = {
        'schedule_times': schedule_times,
        'status': 'scheduled'

    }

    updated = firestore_service.update_document('x_post', x_post_id, data)

    print(updated)
    return updated

def get_scheduled_blog_posts():
    print('-------------------------')
    posts = firestore_service.get_documents_by_query('x_post', [
        {
            "field": "status",
            "operator": "EQUAL",
            "value": 'scheduled'
        }
    ])
    # print('posts', posts)

    result = []

    for post in posts:
        print('============', post)
        print('----------------', post['_keyword'])
        # print(post)
        keyword = firestore_service.get_document('keyword', post['_keyword'])
        blog_post = firestore_service.get_document('blog_post', post['_blog_post_id'])
        image_url = storage_service.get_image_url(f'blog_post/${post["_blog_post_id"]}/thumbnail-${blog_post["thumbnail_image"]}.webp')

        for schedule in post['schedule_times']:
            date_str = schedule['date']
            time_str = schedule['time']
            time_zone_str = schedule['timezone']

            date_time_str = f"{date_str} {time_str}"
            naive_datetime = datetime.strptime(date_time_str, '%Y-%m-%d %H:%M')
            local_tz = pytz.timezone(time_zone_str)
            local_datetime = local_tz.localize(naive_datetime)

            start_datetime = local_datetime.isoformat()


            result.append({
                'title': blog_post['title'],
                'post_id': post['id'],
                'start': start_datetime,
                'time': schedule['time'],
                'keyword': keyword['title'],
                'content': post['caption'],
                'image': image_url,
                'day': schedule['date'],
                'time': schedule['time'],
                'timezone': schedule['timezone']
            })

    print('----------------------------', result)
    print('result', result)
    return result

def update_scheduled_posts(post_id: str, date: str, time: str, time_zone: str):
    
    print('''''''')
    post = firestore_service.get_document('x_post', post_id)

    print(post)
    if not post:
        print('Post not found')
        return False

    # Check if the post has a schedule_times field
    if 'schedule_times' in post:
        schedule_times = post['schedule_times']
        
        # Prepare updated schedule_times list
        updated_schedule_times = []
        updated = False
        
        for schedule in schedule_times:
            if schedule['date'] == date:
                updated_schedule_times.append({
                    'date': date,
                    'timezone': time_zone,
                    'time': time
                })
                updated = True
            else:
                updated_schedule_times.append(schedule)
        print('-------')

        if updated:
            print('=======')
            # post['schedule_times'] = updated_schedule_times
            firestore_service.update_document('x_post', post_id,{'schedule_times': updated_schedule_times})
            print('Post updated successfully')
            return True

    print('No matching date found for update')
    return False

def publish_scheduled_posts():
    current_time = datetime.now(timezone.utc)
    print('----------------')
    posts = firestore_service.get_documents_by_query('x_post', [
        {
            "field": "status",
            "operator": "EQUAL",
            "value": 'scheduled'
        }
    ])
    
    print('===========')
    for post in posts:
        schedule_times = post.get('schedule_times', [])

        print(schedule_times)

        for schedule in schedule_times:
            try:
                local_tz = pytz.timezone(schedule['timezone'])
                scheduled_time = local_tz.localize(
                    datetime.strptime(f"{schedule['date']} {schedule['time']}", "%Y-%m-%d %H:%M")
                ).astimezone(pytz.utc)
            except Exception as e:
                print(f"Error processing schedule: {e}")
                continue

            if current_time >= scheduled_time:

                print('[[[[[[[[[[[[[[[[[]]]]]]]]]]]]]]]]]', post)
                image_url = storage_service.get_image_url(f'blog_post/{post["_blog_post_id"]}/thumbnail-{post["image"]}.webp')

                print(image_url)

                image_url = storage_service.get_image_url(f'blog_post/{post["_blog_post_id"]}/thumbnail-{post["image"]}.webp')
                
                # published_id = create_x_post_with_photo({'caption': post['caption'], 'image_url': image_url})

                destination_path = 'app/core/assets/images/x_post/post.webp'
                image_path = f'blog_post/{post["_blog_post_id"]}/thumbnail-{post["image"]}.webp'

                downloaded = storage_service.download_file(destination_path, image_path)
                print(downloaded)
                
                client, api = authenticate()
                media_id = api.media_upload(filename=destination_path).media_id_string
                print(media_id)

                post = client.create_post(text=post["caption"], media_ids=[media_id])
                print('post', post)

                published_id = post.data['id']
                print('published_id', published_id)

                os.remove('app/core/assets/images/x_post/post.webp')

                print('published_id', published_id)
                data = {
                    'published_at': current_time,    
                    'x_post_ids': firestore.ArrayUnion([published_id]), 
                    'status': 'published'
                }
                
                print('ppppppppppppp')
                firestore_service.update_document('x_post', post["id"], data)
                return 'Post published successfully'

    return 'No Scheduled posts now'

def update_scheduled_posts(request_data: UpdateScheduledXBlogPost):

    post = firestore_service.get_document('x_post', request_data['post_id'])

    print(request_data['post_id'], '[[[[[[[[[[[]]]]]]]]]]]')
    if not post:
        print('Post not found')
        return False

    if 'schedule_times' in post:
        schedule_times = post['schedule_times']
        
        updated_schedule_times = []
        updated = False

        for schedule in schedule_times:
            updated_schedule_times.append({
                'date': request_data['date'],
                'timezone': request_data['time_zone'],
                'time': request_data['time']
            })
            updated = True
        print('-------')

        if updated:
            firestore_service.update_document('x_post', request_data['post_id'], {'schedule_times': updated_schedule_times})
            print('Post updated successfully')
            return True

    print('No matching date found for update')
    return False