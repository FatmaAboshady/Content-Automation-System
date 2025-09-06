import os
from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
from flask_jwt_extended import jwt_required
from app.modules.social_media.meta.schema.meta_schema import MetaBlogPost, MetaPost, MetaPostWithPhoto, SchedulePost, UpdateMetaBlogPost, UpdateMetaPost, UpdateScheduledMetaBlogPost
from app.modules.social_media.meta.service import meta_service

meta_route = Blueprint('meta_route', __name__, template_folder='templates')
@meta_route.route('/create_access_token', methods=['POST'])
def create_access_token():
    res = meta_service.create_access_token()
    return res

@meta_route.route('/create_meta_post', methods=['POST'])
@jwt_required()
def create_meta_post():
    # data = request.get_json()
    # request_data = MetaPost(**data)

    # print(data)
    # post_id = meta_service.create_meta_post(request_data.model_dump())
    post_id = meta_service.create_meta_post()

    if post_id:
        return jsonify({'Message': 'Post created successfully', 'Post_id': post_id})
    return jsonify({'Error': 'Error in creating Post'})

@meta_route.route('/meta_post_with_photo', methods=['POST'])
@jwt_required()
def create_meta_post_with_photo():
    # data = request.get_json()
    # request_data = MetaPostWithPhoto(**data)

    # post_id = meta_service.create_meta_post_with_photo(request_data.model_dump())
    post_id = meta_service.publish_scheduled_posts()
    if post_id:
        return jsonify({'Message': 'Post created successfully', 'Post_id': post_id})
    return jsonify({'Error': 'Error in creating Post'})

@meta_route.route('/blog_post', methods=['POST'])
@cross_origin()
@jwt_required()
def create_meta_blog_post():
    data = request.get_json()
    request_data = MetaBlogPost(**data)

    print(data)
    post = meta_service.create_meta_blog_post(request_data.model_dump())

    if post:
        return jsonify(post)
    return jsonify({'Error': 'Error in creating Post'})

@meta_route.route('/get_meta_post', methods=['POST'])
@cross_origin()
@jwt_required()
def get_meta_blog_post():
    post_id = request.json.get('post_id')
    print(post_id)

    post = meta_service.get_meta_blog_post(post_id)

    if post:
        return jsonify(post)
    # return jsonify({'Error': 'Error in creating Post'})

@meta_route.route('/schedule_blog_post', methods=['POST'])
@jwt_required()
def schedule_post():
    data = request.get_json()
    request_data = SchedulePost(**data)

    meta_service.schedule_meta_blog_post(request_data.model_dump())

    return jsonify({'Data': 'Post scheduled successfully'})

@meta_route.route('/schedule', methods=['POST'])
@jwt_required()
def schedule():
    meta_post_id = request.json.get('meta_post_id')
    schedule_times = request.json.get('schedule_times')

    post = meta_service.schedule(meta_post_id, schedule_times)

    if post:
        return jsonify({'Success': 'Post scheduled scucceflly'})
    return jsonify({'Error': 'Error in scheduling Posts'})

@meta_route.route('/scheduled_posts', methods=['GET'])
@jwt_required()
def get_scheduled_posts():

    posts = meta_service.get_scheduled_blog_posts()

    return posts

@meta_route.route('/scheduled_posts', methods=['PUT'])
@jwt_required()
def update_scheduled_posts():
    data = request.get_json()
    request_data = UpdateScheduledMetaBlogPost(**data)

    updated = meta_service.update_scheduled_posts(request_data.model_dump())

    if updated:
        return jsonify({'Success': 'Post updated scucceflly'})

    return jsonify({'Error': 'Error in updating Post'})

@meta_route.route('/get_posts', methods=['POST'])
@jwt_required()
def get_Posts():

    posts = meta_service.get_posts()

    if posts:
        return jsonify(posts)
    return jsonify({'Error': 'Error in retrieving Posts'})

@meta_route.route('/get_post', methods=['GET'])
@jwt_required()
def get_post():
    post_id = request.json.get('post_id')

    posts = meta_service.get_post(post_id)
    if posts:
        return jsonify(posts)
    return jsonify({'Error': 'Error in retrieving Posts'})

@meta_route.route('/update_meta_plog_post', methods=['POST'])
@jwt_required()
def update_meta_plog_post():
    data = request.get_json()
    request_data = UpdateMetaBlogPost(**data)

    posts = meta_service.update_meta_plog_post(request_data.model_dump())
    if posts:
        return jsonify(posts)
    return jsonify({'Error': 'Error in retrieving Posts'})

@meta_route.route('/delete_post', methods=['DELETE'])
@jwt_required()
def delete_post():
    post_id = request.json.get('post_id')
    
    print(post_id)
    posts = meta_service.delete_post(post_id)
    if posts:
        return jsonify(posts)
    return jsonify({'Error': 'Error in deleting Posts'})

@meta_route.route('/test', methods=['POST'])
def test():
    posts = meta_service.update_scheduled_posts('VyxJ7opsii3SsOQj0XA3', '2024-08-07', '22:43', 'America/Antigua')
    if posts:
        return jsonify(posts)
    return jsonify({'Error': 'Error in deleting Posts'})

@meta_route.route('/publish_scheduled_posts', methods=['POST'])
# @jwt_required()
def publish_scheduled_posts():
    message = meta_service.publish_scheduled_posts()
    return message
