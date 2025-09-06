from datetime import datetime, timezone
import pytz
import os
import threading
import time
import requests
import schedule
from app.modules.google_services.firestore.service import firestore_service
from app.core.shared import shared_service
from app.modules.openai.message.service import message_service
from app.modules.openai.run.schema.run_schema import RunWithThread
from app.modules.social_media.meta.constants.popular_locations import popular_timezones_with_locations
from app.modules.social_media.meta.schema.meta_schema import MetaBlogPost, MetaPost, MetaPostWithPhoto, UpdateMetaBlogPost, UpdateMetaPost, UpdateScheduledMetaBlogPost, publishPost
from app.modules.openai.run.service import run_service
from app.modules.google_services.storage.service import storage_service
from google.cloud import firestore
from flask import abort

blog_post_assistant_id = os.getenv('BLOG_POST_ASSISTANT_ID')

meta_link = os.getenv('META_LINK')

page_id = os.getenv('META_PAGE_ID')
app_id = os.getenv('META_APP_ID')
app_secret = os.getenv('META_APP_SECRET')
non_expiring_token = os.getenv('META_NON_EXPIRING_TOKEN')

access_token = os.getenv('META_ACCESS_TOKEN')

fields = 'scheduled_publish_time, targeting, is_published, created_time, updated_time, is_hidden, is_expired, message'
def create_access_token():
    try:
        short_access_token = requests.get(f'{meta_link}oauth/access_token',
                                params = {
                                    'grant_type': 'fb_exchange_token',
                                    'client_id': app_id,
                                    'client_secret': app_secret,
                                    'fb_exchange_token': access_token
                                })

        print(access_token, short_access_token.json())

        user_id = requests.get('https://graph.facebook.com/v2.10/me',
                               params = {'access_token': short_access_token.json()['access_token']}).json()['id']
        
        print('user_id', user_id)

        non_expiring_token = requests.get(f'{meta_link}{user_id}/accounts?',
                                            params = {
                                                'access_token': short_access_token.json()['access_token']
                                            })
        
        print(non_expiring_token.json()['data'][0]['access_token'])
        return non_expiring_token.json()['data'][0]['access_token']

    except Exception as e:
        print(f"Error sending GET request: {e}")
        return None

def create_meta_post(request_data: MetaPost):
    try:
        print('request_data', request_data)
        data = {
            'message': request_data['message'],
            'published': request_data['published'],
        }

        if request_data['scheduled_publish_time'] is not None:
            data.update({'scheduled_publish_time': request_data['scheduled_publish_time']})
        print('----', data)

        if request_data['link'] is not None:
            data.update({'link': request_data['link']})
        print('----', data)

        if request_data['targeting'] is not None:
            data.update({'targeting': request_data['targeting']})

        print('data', data)
        response = requests.post(
            f'{meta_link}{page_id}/feed',
            params={'access_token': non_expiring_token},
            data=data
        )
        print('data', data)

        print('response', response.json())

        if response.status_code == 200:
            data = {
                'created_at': datetime.now(timezone.utc),
                'created_by': request_data.created_by,
                'last_updated_at': datetime.now(timezone.utc),
                'last_updated_by': request_data.created_by,
                'message': request_data['message'],
            }


            post_id = response.json()['id'].split('_')[1]
            print('post_id', post_id)

            firestore_service.create_document_with_id('meta_post', post_id, data)
            print(post_id)

            return response.json()['id'].split('_')[1]

        else:
            print(response.json())
            raise ValueError(response.json()['error']['message'])
    except requests.RequestException as e:
        print('Error creating post:', str(e))
        return None
    except ValueError as e:
        print('ValueError:', str(e))
        return None

def create_meta_post_with_photo(request_data: MetaPostWithPhoto):
    try:
        data = {
            'message': request_data['caption'],
            'published': 'true',
            'url': request_data['image_url']
        }

        response = requests.post(
            f'{meta_link}{page_id}/photos',
            params={'access_token': non_expiring_token},
            data=data
        )

        print('.......', response)
        if response.status_code == 200:
            post_id = response.json()['id']
            # firestore_service.create_document_with_id('meta_post', post_id, data)
            print(post_id)

            return response.json()['id']

        else:
            print(response.json())
            raise ValueError(response.json()['error']['message'])
    except requests.RequestException as e:
        print('Error creating post:', str(e))
        return None
    except ValueError as e:
        print('ValueError:', str(e))
        return None

def create_meta_caption(thread_id: str, content: str):
    run = shared_service.create_message_with_run(blog_post_assistant_id, thread_id, content)
    message = shared_service.get_assistant_response(thread_id, run.id, 5)

    return message['content']['value']

def create_meta_blog_post(request_data: MetaBlogPost):
    try:
        blog_post = firestore_service.get_document('blog_post', request_data['blog_post_id'])
        keyword = firestore_service.get_document('keyword', blog_post['_keyword'])

        caption = create_meta_caption(blog_post['thread_id'], f'Write attractive readable facebook post with {keyword["title"]} keyword to share this blog post on it with appropriate emojis')

        image_path = f'blog_post/{request_data["blog_post_id"]}/thumbnail-{blog_post["thumbnail_image"]}.webp'
        print('-------', image_path)
        image_url = storage_service.get_image_url(image_path)
 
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

        meta_post_id = firestore_service.create_document_auto_id('meta_post', data)

        print('===========', meta_post_id)

        return {
            'caption': caption,
            'keyword': keyword["title"],
            'meta_post_id': meta_post_id,
            'image_url': image_url,
            'image_type': blog_post["thumbnail_image"]
            }

        data = {
            'caption': caption,
            'published': request_data['published'],
            'url': image_url
        }

        if request_data['scheduled_publish_time'] is not None:
            data.update({'scheduled_publish_time': request_data['scheduled_publish_time']})

        if request_data['targeting'] is not None:
            data.update({'targeting': request_data['targeting']})

        print('data', data)
        response_id = requests.post(
            f'{meta_link}{page_id}/photos',
            params={'access_token': non_expiring_token},
            data=data
        )

        if response_id.status_code == 200:
            data={
                'created_at': datetime.now(timezone.utc),
                'created_by': shared_service.get_logged_in_user_name(),
                'last_updated_at': datetime.now(timezone.utc),
                'last_updated_by': shared_service.get_logged_in_user_name(),
                'message': caption,
                'image_url': image_url
            }

            if blog_post is not None:
                data.update({'_keyword': blog_post['_keyword']})
                data.update({'_blog_post_id': request_data["blog_post_id"]})
            print('res', response_id.json())
            post_id = response_id.json()['id']

            firestore_service.create_document_with_id('meta_post', post_id, data)
            firestore_service.update_document('blog_post', request_data['blog_post_id'], {'_meta_post': post_id})
            return response_id.json()['id']

        else:
            print(response_id.json())
            raise ValueError(response_id.json()['error']['message'])
    except requests.RequestException as e:
        print('Error creating post:', str(e))
        return None
    except ValueError as e:
        print('ValueError:', str(e))
        return None

def get_posts():
    try:
        response = requests.get(
            f'{meta_link}{page_id}/feed',
            params={
                'fields': fields,
                'access_token': access_token},
        )

        print(response.json())
        return response.json()
    except requests.RequestException as e:
        print('Error getting posts:', str(e))
        return None

def get_post(post_id: str):
    try:
        print(post_id)
        response = requests.get(
            f'{meta_link}{post_id}',
            params={
                'fields': fields,
                'access_token': access_token},
        )

        print(response.json())
        return response.json()
    except requests.RequestException as e:
        print('Error getting posts:', str(e))
        return None

def update_meta_plog_post(updated_meta_blog_post: UpdateMetaBlogPost):
    try:
        data={}

        if updated_meta_blog_post['scheduled_publish_time'] is not None:
            data.update({'scheduled_publish_time': updated_meta_blog_post['scheduled_publish_time']})

        if updated_meta_blog_post['targeting'] is not None:
            data.update({'targeting': updated_meta_blog_post['targeting']})

        if updated_meta_blog_post['content'] is not None:
            data.update({'message': updated_meta_blog_post['content']})

        response = requests.post(
            f'{meta_link}{page_id}_{updated_meta_blog_post["post_id"]}',
            params={'access_token': access_token},
            data=data
        )

        print('Response:', updated_meta_blog_post["post_id"], response.json())

        firestore_service.update_document('meta_post', updated_meta_blog_post["post_id"], data)

        return response.json()

    except requests.RequestException as e:
        print(f'Error updating post: {str(e)}')
        return None

def delete_post(post_id: str):
    try:
        response = requests.delete(
            f'{meta_link}{page_id}_{post_id}',
            params={'access_token': access_token}
        )
        response_data = response.json()
        print('Response:', response_data)
        firestore_service.delete_document('meta_post', post_id)

        return response_data

    except requests.RequestException as e:
        print(f'Error updating post: {str(e)}')
        return None
    
def schedule_job(meta_post_id, blog_post_id, caption):
    image_path = f'blog_post/{blog_post_id}/new.webp'
    image_url = storage_service.get_image_url(image_path)
    
    creation_id = create_meta_post_with_photo({'meta_post_id': meta_post_id, 'caption': caption,'image_url': image_url, 'scheduled_publish_time': None, 'targeting': None})

    firestore_service.update_document('meta_post', meta_post_id, {'meta_post_ids': firestore.ArrayUnion([creation_id])})
    return creation_id

def schedule_meta_blog_post(request_data):
    meta_post = firestore_service.get_document('meta_post', request_data['meta_post_id'])
    print(datetime.now())
    
    start_schedule(request_data['schedule_dict'], request_data['meta_post_id'], meta_post['_blog_post_id'], meta_post['caption'])

def create_schedule(schedule_dict, meta_post_id, blog_post_id, caption):
    for date, time_str in schedule_dict.items():
        print('create schedule')
        schedule.every().day.at(time_str).do(lambda: schedule_job(meta_post_id, blog_post_id, caption)).tag(date)

def run_schedule():
    while True:
        schedule.run_pending()
        time.sleep(1)

def start_schedule(schedule_dict, meta_post_id, blog_post_id, caption):
    create_schedule(schedule_dict, meta_post_id, blog_post_id, caption)
    schedule_thread = threading.Thread(target=run_schedule)
    schedule_thread.start()

def get_meta_blog_post(post_id):
    print('--------------------', post_id)
    post = firestore_service.get_documents_by_query('meta_post', [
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

def schedule(meta_post_id, schedule_times):
    print('-------------------------',meta_post_id, schedule_times)

    data = {
        'schedule_times': schedule_times,
        'status': 'scheduled'

    }

    updated = firestore_service.update_document('meta_post', meta_post_id, data)

    print(updated)
    return 'Saved successfully'

def get_scheduled_blog_posts():
    print('-------------------------')
    posts = firestore_service.get_documents_by_query('meta_post', [
        {
            "field": "status",
            "operator": "EQUAL",
            "value": 'scheduled'
        }
    ])

    result = []

    for post in posts:
        keyword = firestore_service.get_document('keyword', post['_keyword'])
        blog_post = firestore_service.get_document('blog_post', post['_blog_post_id'])
        image_url = storage_service.get_image_url(f'blog_post/{post["_blog_post_id"]}/thumbnail-{blog_post["thumbnail_image"]}.webp')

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

def publish_meta_post(request_data: publishPost):
    try:
        print('request_data', request_data)
        data = {
            'message': request_data['message'],
            'published': request_data['published'],
        }

        print('data', data)
        response = requests.post(
            f'{meta_link}{page_id}/feed',
            params={'access_token': non_expiring_token},
            data=data
        )
        print('data', data)

        print('response', response.json())

        if response.status_code == 200:

            post_id = response.json()['id'].split('_')[1]
            print('post_id', post_id)
            data = {
                'published_at': datetime.now(pytz.timezone.utc),
                'published_id': post_id,
                'status': 'published'
            }

            # firestore_service.create_document_with_id('meta_post', post_id, data)
            firestore_service.update_document('meta_post', request_data["post_id"], data)

            print(post_id)

            return post_id

        else:
            print(response.json())
            raise ValueError(response.json()['error']['message'])
    except requests.RequestException as e:
        print('Error creating post:', str(e))
        return None
    except ValueError as e:
        print('ValueError:', str(e))
        return None
    
def publish_scheduled_posts():
    current_time = datetime.now(timezone.utc)
    print('----------------')
    posts = firestore_service.get_documents_by_query('meta_post', [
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

                print(f'app/core/assets/images/meta_post/{post["_blog_post_id"]}_thumbnail-{post["image"]}.webp.webp', f'blog_post/{post["_blog_post_id"]}/thumbnail-{post["image"]}.webp')
                image_url = storage_service.get_image_url(f'blog_post/{post["_blog_post_id"]}/thumbnail-{post["image"]}.webp')
                
                published_id = create_meta_post_with_photo({'caption': post['caption'], 'image_url': image_url})

                print(']]]]]]]]]]]]]')

                print('post_id', published_id)
                data = {
                    'published_at': current_time,    
                    'published_id': published_id, 
                    'status': 'published'
                }
                
                print('ppppppppppppp')
                firestore_service.update_document('meta_post', post["id"], data)
                return 'Post published successfully'

    return 'No Scheduled posts now'

def update_scheduled_posts(request_data: UpdateScheduledMetaBlogPost):
    
    post = firestore_service.get_document('meta_post', request_data['post_id'])

    print(post)
    if not post:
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

        if updated:
            firestore_service.update_document('meta_post', request_data['post_id'], {'schedule_times': updated_schedule_times})
            print('Post updated successfully')
            return True

    print('No matching date found for update')
    return False