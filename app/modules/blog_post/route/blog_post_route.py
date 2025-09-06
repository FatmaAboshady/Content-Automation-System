from flask import Blueprint, request, jsonify
from flask_cors import cross_origin
from flask_jwt_extended import jwt_required
from app.modules.blog_post.model.blog_post_model import BlogPostModel
from app.modules.blog_post.service import blog_post_service
from openai import OpenAI

from app.modules.blog_post.schema.blog_post_schema import AddSection, BlogPost, PostDetailsType, UpdateBlogPost, UpdateImage, UpdateImages, UpdateSectionHeader

client = OpenAI()
blog_post_route = Blueprint('blog_post_route', __name__, template_folder='templates')

@blog_post_route.route('', methods=['POST'])
@cross_origin()
@jwt_required()
def create_post():
    data = request.get_json()

    request_data = BlogPost(**data)
    print('request_data----------------', request_data)

    messages = blog_post_service.create_post(request_data)
    if messages:
        return jsonify(messages)
    
    return jsonify({'Error': 'Error in creating post'})

@blog_post_route.route('', methods=['put'])
@cross_origin()
@jwt_required()
def update_post():
    post_id = request.json.get('post_id')
    data = request.json.get('data')

    print(post_id, data)

    blog_post = BlogPostModel(**data)
    print('request_data----------------', blog_post.model_dump())

    post = blog_post_service.update_database(post_id, blog_post)
    if post:
        return jsonify({'Post updated successfully'})
    
    return jsonify({'Error': 'Error in updating post'})

@blog_post_route.route('', methods=['delete'])
@cross_origin()
@jwt_required()
def delete_post():
    post_id = request.json.get('post_id')

    print(post_id)

    post = blog_post_service.deletePost(post_id)
    print(post)
    if post:
        return jsonify('Post deleted successfully')
    
    return jsonify({'Error': 'Error in deleting post'})

@blog_post_route.route('/details', methods=['POST'])
@jwt_required()
def add_post_details():
    thread_id = request.json.get('thread_id')
    content = request.json.get('content')

    message = blog_post_service.add_post_details(thread_id, content)
    return message

@blog_post_route.route('/update_post_text', methods=['PUT'])
@jwt_required()
def update_post_text():
    data = request.get_json()
    request_data = UpdateBlogPost(**data)
    
    print('request', request_data)
    message = blog_post_service.update_post_text(request_data)
    return message

@blog_post_route.route('/get_posts', methods=['POST'])
@cross_origin()
@jwt_required()
def get_posts():
    created_by = request.json.get('created_by')

    posts = blog_post_service.get_posts(created_by)
    return posts

@blog_post_route.route('/get_post', methods=['POST'])
@cross_origin()
@jwt_required()
def get_post():
    post_id = request.json.get('post_id')
    print(post_id)

    post = blog_post_service.get_post(post_id)
    return post

@blog_post_route.route('/get_keyword', methods=['POST'])
@cross_origin()
@jwt_required()
def get_keyword_by_id():
    print(request.get_json())
    print('----------------------')

    keyword_id = request.json.get('keyword_id')
    print(keyword_id)

    keyword = blog_post_service.get_keyword_by_id(keyword_id)
    return keyword

@blog_post_route.route('/add_section', methods=['POST'])
@jwt_required()
def add_new_section():
    data = request.get_json()
    request_data = AddSection(**data)

    print(request_data)
    message = blog_post_service.add_new_section(request_data)
    return message

@blog_post_route.route('/update_post_details', methods=['PUT'])
@cross_origin()
@jwt_required()
def update_post_details():
    content = request.json.get('content')
    post_id = request.json.get('post_id')
    user_name = request.json.get('user_name')
    requirements = request.json.get('requirements')

    try:
        content = PostDetailsType(content)
    except ValueError:
        return jsonify({'error': 'Invalid content type'}), 400

    message = blog_post_service.update_post_details(post_id, content, user_name, requirements)
    return message

@blog_post_route.route('/add_text', methods=['POST'])
@jwt_required()
def add_text():
    thread_id = request.json.get('thread_id')
    post_id = request.json.get('post_id')
    layout_width = request.json.get('layout_width')
    type = request.json.get('type')
    words_space = request.json.get('words_space')
    text = request.json.get('text')

    print(thread_id)

    image = blog_post_service.add_text_to_image(thread_id, post_id, layout_width, type, words_space, text)
    print('=============', image)
    return image

@blog_post_route.route('/remove_text', methods=['POST'])
@jwt_required()
def remove_text():
    print('---------')
    post_id = request.json.get('post_id')
    type = request.json.get('type')

    print('---------')

    image = blog_post_service.remove_text_from_image(post_id, type)
    print('=============', image)
    return image

@blog_post_route.route('/add_logo', methods=['POST'])
@jwt_required()
def add_logo():

    image = blog_post_service.crop_image_add_logo('https://oaidalleapiprodscus.blob.core.windows.net/private/org-NyuPl0wcivjomneCARL1gPRb/user-QQpr5Rj0ePaEYcsSbWTbtvh0/img-GUgxp2EpDQ6bWxt9NopMPQsO.png?st=2024-07-04T10%3A39%3A29Z&se=2024-07-04T12%3A39%3A29Z&sp=r&sv=2023-11-03&sr=b&rscd=inline&rsct=image/png&skoid=6aaadede-4fb3-4698-a8f6-684d7786b067&sktid=a48cca56-e6da-484e-a814-9c849652bcb3&skt=2024-07-04T03%3A55%3A36Z&ske=2024-07-05T03%3A55%3A36Z&sks=b&skv=2023-11-03&sig=xkQXnE4sLLno6dvcAAIEzMkGedawOG3KCtjsd2VwuhM%3D', (5, 2), '0x06YqLCFhBJkZKqg9M9', 'inline')
    return image

@blog_post_route.route('/update_image', methods=['PUT'])
@cross_origin()
@jwt_required()
def update_image():
    data = request.get_json()
    request_data = UpdateImage(**data)

    image = blog_post_service.update_image(request_data)

    return image

@blog_post_route.route('/update_images', methods=['PUT'])
@cross_origin()
@jwt_required()
def update_images():
    data = request.get_json()
    request_data = UpdateImages(**data)

    images = blog_post_service.update_images(request_data)

    return images

@blog_post_route.route('/update_section_header', methods=['PUT'])
@jwt_required()
def update_section_header():
    data = request.get_json()
    print('data', data)
    request_data = UpdateSectionHeader(**data)
    
    print(data)
    images = blog_post_service.update_section_header(request_data)

    return images

@blog_post_route.route('/test', methods=['POST'])
def test():
    blog_post_service.test()
    # image = blog_post_service.crop_image('app/core/assets/images/blog_post/new_photo.jpg', (1,1))
    # data = blog_post_service.crop_image_add_logo('https://oaidalleapiprodscus.blob.core.windows.net/private/org-NyuPl0wcivjomneCARL1gPRb/user-QQpr5Rj0ePaEYcsSbWTbtvh0/img-GUgxp2EpDQ6bWxt9NopMPQsO.png?st=2024-07-04T10%3A39%3A29Z&se=2024-07-04T12%3A39%3A29Z&sp=r&sv=2023-11-03&sr=b&rscd=inline&rsct=image/png&skoid=6aaadede-4fb3-4698-a8f6-684d7786b067&sktid=a48cca56-e6da-484e-a814-9c849652bcb3&skt=2024-07-04T03%3A55%3A36Z&ske=2024-07-05T03%3A55%3A36Z&sks=b&skv=2023-11-03&sig=xkQXnE4sLLno6dvcAAIEzMkGedawOG3KCtjsd2VwuhM%3D', (5, 2), '0x06YqLCFhBJkZKqg9M9', 'inline')
    return jsonify('data')