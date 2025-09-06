from datetime import datetime, timezone
import os
import threading
import time
import pytz
import requests
import schedule
from app.core.shared import shared_service
from app.core.shared import schedule_service
from app.modules.social_media.instagram.schema.instagram_schema import Container, InstagramPost, UpdateScheduledInstagramBlogPost
from app.modules.google_services.firestore.service import firestore_service
from app.modules.google_services.storage.service import storage_service
from google.cloud import firestore

page_id = os.getenv('META_PAGE_ID')
blog_post_assistant_id = os.getenv('BLOG_POST_ASSISTANT_ID')
meta_link = 'https://graph.facebook.com/v19.0/'
access_token = os.getenv('META_NON_EXPIRING_TOKEN')
ig = os.getenv('IG')

def create_container(image_url: str, caption: str):
    print('access', access_token)
    response = requests.post(
        f'{meta_link}{ig}/media?',
        params={
            'image_url': image_url,
            'caption': caption,
            'access_token': access_token
        }
    )

    print('res', response.json())
    return response.json()['id']

def publish_container(creation_id):
    print('creation', creation_id)
    response = requests.post(
        f'{meta_link}{ig}/media_publish?',
        params={
            'creation_id': creation_id,
            'access_token': access_token
        }
    )

    print(response.json())
    return response.json()['id']

def create_instagram_blog_post(request_data: InstagramPost):
    blog_post = firestore_service.get_document('blog_post', request_data["blog_post_id"])
    keyword = firestore_service.get_document('keyword', blog_post['_keyword'])
    
    image_path = f'blog_post/{request_data["blog_post_id"]}/thumbnail.webp'
    image_url = storage_service.get_image_url(image_path)
    
    caption = shared_service.create_message_get_response(blog_post_assistant_id, blog_post['thread_id'], f'Write attractive Instagram post with {keyword["title"]} keyword to share this blog post on it with appropriate emojis and add this link {request_data["link"]} to it', 5)

    data = {
        'created_at': datetime.now(timezone.utc),
        'created_by': request_data['user_name'],
        'last_updated_at': datetime.now(timezone.utc),
        'last_updated_by': request_data['user_name'],
        'caption': caption,
        '_blog_post_id': request_data['blog_post_id'],
        '_keyword': blog_post['_keyword'],
        'url': image_url
    }

    instagram_post_id = firestore_service.create_document_auto_id('instagram_post', data)
    print('instagram_post_id', instagram_post_id)

    return {
        'caption': caption,
        'image': image_url,
        'keyword': keyword,
        'instagram_post_id': instagram_post_id
    }

def get_posts():

    response = requests.get(
    f'{meta_link}{ig}/media?',
    params={
        'fields': f'caption,id,permalink,thumbnail_url,media_url,username',
        'access_token': access_token
    }
    )

    print(response.json())
    return response.json()

def delete_post(request_data):
    response = requests.delete(
        f'{meta_link}{ig}/media/{request_data["media_id"]}',
        params={
            'access_token': access_token
        }
    )

    print(response.json())
    return response.json()

def schedule_job(instagram_post_id, blog_post_id, caption):
    image_path = f'blog_post/{blog_post_id}/thumbnail.webp'
    image_url = storage_service.get_image_url(image_path)

    creation_id = create_container(image_url, caption)
    published_id = publish_container(creation_id)

    firestore_service.update_document('instagram_post', instagram_post_id, {'instagram_post_ids': firestore.ArrayUnion([published_id])})
    return published_id

def schedule_post(request_data):
    instagram_post = firestore_service.get_document('instagram_post', request_data['instagram_post_id'])
    
    start_schedule(request_data['schedule_dict'], request_data['instagram_post_id'], instagram_post['_blog_post_id'], instagram_post['caption'])

def create_schedule(schedule_dict, instagram_post_id, blog_post_id, caption):
    for date, time_str in schedule_dict.items():
        print('create schedule')
        schedule.every().day.at(time_str).do(lambda: schedule_job(instagram_post_id, blog_post_id, caption)).tag(date)

def run_schedule():
    while True:
        schedule.run_pending()
        time.sleep(1)

def start_schedule(schedule_dict, instagram_post_id, blog_post_id, caption):
    print('start schedule', datetime.now())
    create_schedule(schedule_dict, instagram_post_id, blog_post_id, caption)
    schedule_thread = threading.Thread(target=run_schedule)
    schedule_thread.start()

def get_instagram_blog_post(post_id):
    print('--------------------', post_id)
    post = firestore_service.get_documents_by_query('instagram_post', [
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

def schedule(instagram_post_id, schedule_times):
    print('-------------------------', instagram_post_id, schedule_times)

    data = {
        'schedule_times': schedule_times,
        'status': 'scheduled'

    }

    updated = firestore_service.update_document('instagram_post', instagram_post_id, data)

    print(updated)
    return updated

def get_scheduled_blog_posts():
    print('-------------------------')
    posts = firestore_service.get_documents_by_query('instagram_post', [
        {
            "field": "status",
            "operator": "EQUAL",
            "value": 'scheduled'
        }
    ])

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
            print(date_str)
            print(time_str)
            print(time_zone_str)
            print('============')

            # Combine date and time into a single datetime string
            date_time_str = f"{date_str} {time_str}"
            # Parse the datetime string
            naive_datetime = datetime.strptime(date_time_str, '%Y-%m-%d %H:%M')
            # Localize the datetime to the specified timezone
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

def update_scheduled_posts(request_data: UpdateScheduledInstagramBlogPost):
    
    print(request_data['post_id'], '[[[[[[[[[[[]]]]]]]]]]]')
    post = firestore_service.get_document('instagram_post', request_data['post_id'])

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
            updated_schedule_times.append({
                'date': request_data['date'],
                'timezone': request_data['time_zone'],
                'time': request_data['time']
            })
            updated = True

        if updated:
            firestore_service.update_document('instagram_post', request_data['post_id'],{'schedule_times': updated_schedule_times})
            print('Post updated successfully')
            return True

    print('No matching date found for update')
    return False


def publish_scheduled_posts():
    current_time = datetime.now(timezone.utc)
    print('----------------')
    posts = firestore_service.get_documents_by_query('instagram_post', [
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

                print(f'app/core/assets/images/meta_post/{post["_blog_post_id"]}_thumbnail-{post["image"]}.webp', f'blog_post/{post["_blog_post_id"]}/thumbnail-{post["image"]}.webp')
                image_url = storage_service.get_image_url(f'blog_post/{post["_blog_post_id"]}/thumbnail-{post["image"]}.webp')
                
                creation_id = create_container(image_url, post['caption'])
                published_id = publish_container(creation_id)

                print('post_id', published_id)
                data = {
                    'published_at': current_time,    
                    'instagram_post_ids': firestore.ArrayUnion([published_id]), 
                    'status': 'published'
                }
                
                print('ppppppppppppp')
                firestore_service.update_document('meta_post', post["id"], data)
                return 'Post published successfully'

    return 'No Scheduled posts now'
