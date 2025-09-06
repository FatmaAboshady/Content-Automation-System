from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
from app.modules.social_media.instagram.schema.instagram_schema import Container, InstagramPost, PostId, SchedulePost, UpdateScheduledInstagramBlogPost
from app.modules.social_media.instagram.service import instagram_service
from app.core.shared import schedule_service
from flask_jwt_extended import jwt_required

instagram_route = Blueprint('instagram_route', __name__, template_folder='templates')

@instagram_route.route('/create_ig_user_id', methods=['POST'])
@jwt_required()
def create_ig_user_id():
    image_url = request.json.get('image_url')
    caption = request.json.get('caption')

    ig_id = instagram_service.create_container(image_url, caption)

    if ig_id:
        return jsonify({'Message': 'Id created successfully', 'IG_id': ig_id})
    return jsonify({'Error': 'Error in creating id'})

@instagram_route.route('/publish_container', methods=['POST'])
@jwt_required()
def publish_container():
    data = request.get_json()
    print('data', data)
    request_data = Container(**data)
    print('data', request_data)

    published_id = instagram_service.publish_container(request_data)

    if published_id:
        return jsonify({'Message': 'Container published successfully', 'Published_id': published_id})
    return jsonify({'Error': 'Error in creating Post'})

@instagram_route.route('/blog_post', methods=['POST'])
@cross_origin()
@jwt_required()
def create_post():
    data = request.get_json()
    request_data = InstagramPost(**data)

    post_id = instagram_service.create_instagram_blog_post(request_data.model_dump())

    if post_id:
        return jsonify({'Message': 'Post created successfully', 'Post_id': post_id})
    return jsonify({'Error': 'Error in creating Post'})

@instagram_route.route('/schedule_post', methods=['POST'])
def schedule_post():
    data = request.get_json()
    request_data = SchedulePost(**data)

    instagram_service.schedule_post(request_data.model_dump())

    return jsonify({'Data': 'Post scheduled successfully'})

@instagram_route.route('/get_posts', methods=['POST'])
@jwt_required()
def get_posts():
    posts = instagram_service.get_posts()

    if posts:
        return jsonify(posts)
    return jsonify({'Error': 'Error in retrieving Post'})

@instagram_route.route('/delete_post', methods=['DELETE'])
@jwt_required()
def delete_post():
    data = request.get_json()
    request_data = PostId(**data)

    posts = instagram_service.delete_post(request_data.model_dump())

    if posts:
        return jsonify(posts)
    return jsonify({'Error': 'Error in retrieving Post'})

@instagram_route.route('/test', methods=['get'])
def test():
    schedule_dict = {
        '2024-03-23': '13:40',
        '2024-03-26': '11:30',
        '2024-03-27': '09:00'
    }

    schedule_service.start_schedule(schedule_dict)

    return 'finish'

@instagram_route.route('/get_instagram_post', methods=['POST'])
@jwt_required()
def get_meta_blog_post():
    post_id = request.json.get('post_id')
    print(post_id)

    post = instagram_service.get_instagram_blog_post(post_id)

    if post:
        return jsonify(post)
    
@instagram_route.route('/schedule', methods=['POST'])
@cross_origin()
@jwt_required()
def schedule():
    instagram_post_id = request.json.get('instagram_post_id')
    schedule_times = request.json.get('schedule_times')

    post = instagram_service.schedule(instagram_post_id, schedule_times)

    if post:
        return jsonify({'Success': 'Post scheduled scucceflly'})
    return jsonify({'Error': 'Error in scheduling Posts'})

@instagram_route.route('/scheduled_posts', methods=['GET'])
@jwt_required()
def get_scheduled_posts():

    posts = instagram_service.get_scheduled_blog_posts()

    return posts

@instagram_route.route('/scheduled_posts', methods=['PUT'])
@jwt_required()
def update_scheduled_posts():
    data = request.get_json()
    request_data = UpdateScheduledInstagramBlogPost(**data)

    updated = instagram_service.update_scheduled_posts(request_data.model_dump())

    if updated:
        return jsonify({'Success': 'Post updated scucceflly'})

    return jsonify({'Error': 'Error in updating Post'})

@instagram_route.route('/publish_scheduled_posts', methods=['POST'])
def publish_scheduled_posts():
    message = instagram_service.publish_scheduled_posts()
    return message