from flask import Blueprint, jsonify, request
from flask_cors import cross_origin
from pydantic import ValidationError
from app.modules.social_media.x.schema.x_schema import SchedulePost, PostId, UpdateScheduledXBlogPost, XPost
from app.modules.social_media.x.service import x_service
from flask_jwt_extended import jwt_required

x_route = Blueprint('x_route', __name__, template_folder='templates')

@x_route.route('/blog_post', methods=['POST'])
@cross_origin()
@jwt_required()
def create_post():
    print('-----------')
    data = request.get_json()
    print(data)
    # try:
    request_data = XPost(**data)
    print('====')
    print('=============')

    post = x_service.create_x_blog_post(request_data.model_dump())

    if post:
        return jsonify(post)
    return jsonify({'Error': 'Error in creating Post'})

@x_route.route('/schedule_post', methods=['POST'])
def schedule_post():
    data = request.get_json()
    request_data = SchedulePost(**data)

    x_service.schedule_post(request_data.model_dump())

    return jsonify({'Data': 'Post scheduled successfully'})

@x_route.route('/delete_post', methods=['DELETE'])
@jwt_required()
def delete_post():
    data = request.get_json()
    request_data = PostId(**data)

    posts = x_service.delete_post(request_data.model_dump())

    if posts:
        return jsonify(posts)
    return jsonify({"error": "Post not found"}), 404

@x_route.route('/stop_schedule', methods=['POST'])
@jwt_required()
def stop_schedule():
    res = x_service.stop_schedule()

    if res:
        return jsonify(res)
    return jsonify({'Error': 'Error in stop schedule'})

@x_route.route('/get_post', methods=['GET'])
def get_post():
    data = request.get_json()
    request_data = PostId(**data)

    print(request_data)
    post = x_service.get_post(request_data.model_dump())

    if post:
        return jsonify(post[0])
    return jsonify({'Error': 'Error in retrieving post'})

@x_route.route('/test', methods=['GET'])
@jwt_required()
def test():
    res = x_service.test()

    if res:
        return jsonify(res)
    return jsonify({'Error': 'Error'})

@x_route.route('/get_x_post', methods=['POST'])
@jwt_required()
def get_meta_blog_post():
    post_id = request.json.get('post_id')
    print(post_id)

    post = x_service.get_x_blog_post(post_id)

    if post:
        return jsonify(post)
    
@x_route.route('/schedule', methods=['POST'])
@cross_origin()
@jwt_required()
def schedule():
    x_post_id = request.json.get('x_post_id')
    schedule_times = request.json.get('schedule_times')

    post = x_service.schedule(x_post_id, schedule_times)

    if post:
        return jsonify({'Success': 'Post scheduled scucceflly'})
    return jsonify({'Error': 'Error in scheduling Posts'})

@x_route.route('/scheduled_posts', methods=['GET'])
@jwt_required()
def get_scheduled_posts():

    posts = x_service.get_scheduled_blog_posts()

    return posts

@x_route.route('/scheduled_posts', methods=['PUT'])
@jwt_required()
def update_scheduled_posts():
    data = request.get_json()
    request_data = UpdateScheduledXBlogPost(**data)

    updated = x_service.update_scheduled_posts(request_data.model_dump())

    if updated:
        return jsonify({'Success': 'Post updated scucceflly'})

    return jsonify({'Error': 'Error in updating Post'})

@x_route.route('/publish_scheduled_posts', methods=['POST'])
# @jwt_required()
def publish_scheduled_posts():
    message = x_service.publish_scheduled_posts()
    return message