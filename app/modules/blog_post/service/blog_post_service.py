from datetime import datetime, timezone
from io import BytesIO
import textwrap
from typing import Any, Dict
from flask_jwt_extended import get_jwt_identity
from flask import abort
from openai import OpenAI
import os
import requests
from app.modules.blog_post.model.blog_post_model import BlogPostModel, PostDetails
from app.modules.blog_post.model.keyword_model import KeywordModel
from app.modules.blog_post.schema.blog_post_schema import AddSection, BlogPost, BlogPostResponse, PostDetailsType, PostDetailsUpdateResult, UpdateBlogPost, UpdateImage, UpdateImages, UpdateSectionHeader
from app.modules.openai.message.schema.message_schema import Message, MessageResponse
from app.modules.openai.run.service import run_service
from app.modules.openai.message.service import message_service
from app.modules.openai.image.service import image_service
import time
import re
from PIL import Image, ImageDraw, ImageFont

from app.modules.openai.run.schema.run_schema import Run, RunWithThread
from app.modules.google_services.firestore.service import firestore_service
from app.modules.google_services.storage.service import storage_service

from bs4 import BeautifulSoup

import re

from app.modules.wordpress.service import wordpress_service

client = OpenAI()
blog_post_assistant_id = os.getenv('BLOG_POST_ASSISTANT_ID')

# def get_logged_in_user_name():
#     current_user_id = get_jwt_identity()
#     print('current_user', current_user_id)
#     print(firestore_service.get_document('users', current_user_id))
#     user = firestore_service.get_document('users', current_user_id)

#     print('user_name', user['name'])

#     return user['name']

def create_message_with_run(thread_id: str, content: str) -> Run:
    message_service.create_message(Message(**{'thread_id': thread_id, 'content': content}))
    run = run_service.create_run(Run(**{'thread_id': thread_id, 'assistant_id': blog_post_assistant_id}))
    return run

def get_assistant_response(thread_id: str, run_id: str, sleep_time: int) -> Message:
    messages = []

    for _ in range(6):
        time.sleep(sleep_time)
        run = run_service.get_run(thread_id, run_id)

        if run.status == 'completed':
            print('Run is Completed')
            messages = message_service.get_messages(thread_id)
            break
        else:
            print('Run is in progress - Please Wait')
    return messages[0]

def create_post(request_data: BlogPost) -> BlogPostResponse:
    print('start post')

    blog_post_template_intro = f''' Write me a professional, SEO-optimized blog post strictly related to:
                                Subject: {request_data.subject}
                                Keyword: '{request_data.keyword}'
                                Ensure the content does not include any unrelated topics. 
                                Follow SEO best practices, including avoiding passive voice and targeting keywords with a search volume of at least 1000.
                            '''
    if request_data.actions:
        blog_post_template_intro += f'''
                                    Include at least two clear and actionable calls to action:
                                '''
        for i, action in enumerate(request_data.actions):
            if i > 0:
                blog_post_template_intro += ' -'
            blog_post_template_intro += f' {action.title} using the following link {action.link}'

    blog_post_template_intro += f'''
                                - Include a few reputable external links as references.
                                - Use the keyword naturally in the title and throughout the content.
                                - The intended audience is {request_data.audience.value}.
                                - Reflect emotions that resonate with the audience, such as {request_data.emotions.value}.
                                - Keep paragraphs concise, around {request_data.sentences} sentences each.
                                - Avoid passive voice entirely.
                                - Incorporate references from the Quran and Hadith where relevant.
                                - Use simple language for better understanding.
                                - Utilize transition words to enhance readability.
                                - Add one of these words once: (Insha'Allah, Masha'Allah, Alhamdulillah, SubhanAllah). Do not bold these words or include them in Quranic text.
                                - The primary content goal is {request_data.goal.value}.
                                - Format the blog post in HTML wrapped in a div tag.
                                - Include headings (h1 to h3) with appropriate Tailwind CSS classes, e.g., for letter spacing or link colors.
                                - Ensure links open in a new tab with `cursor-pointer` class, are clearly displayed, and not broken.
                                - Use 'title' as the id for the title tag.
                                - Write Quranic text in *italic* format.
                                - Write the introduction and two sections, leaving the post open for additional sections. Do not include a conclusion section initially.
                            '''

    req_prompt = f''' Write two additional sections strictly related to the same title and keyword:
                    - Avoid passive voice entirely.
                    - Include references from the Quran and Hadith.
                    - Use simple language for clarity.
                    - Utilize transition words for better flow.
                    - Add one of these words once: (Insha'Allah, Masha'Allah, Alhamdulillah, SubhanAllah). Do not bold these words or include them in Quranic text.
                    - Do not write anything outside the blog content.
                    - Ensure all links are functional and not broken.
                    - Write Quranic text in *italic* format.
                '''
    # intro
    created_run = run_service.create_thread_with_run(RunWithThread(**{'assistant_id': blog_post_assistant_id, 'content': blog_post_template_intro}))
    thread_id = created_run.thread_id
    blog_post_intro = get_assistant_response(thread_id, created_run.id, 20)

    print('Intro created scucceflly')

    # middle
    run = create_message_with_run(thread_id, req_prompt)
    blog_post_middle = get_assistant_response(thread_id, run.id, 20)

    run = create_message_with_run(thread_id, req_prompt)
    blog_post_middle['content']['value'] += get_assistant_response(thread_id, run.id, 20)['content']['value']

    if request_data.words == '1000-2000':
        times = 2
    elif request_data.words == '2000-3000':
        times = 4
    elif request_data.words == '3000-4000':
        times = 6

    for _ in range(times):
        run = create_message_with_run(thread_id, req_prompt)
        blog_post_middle['content']['value'] += get_assistant_response(thread_id, run.id, 20)['content']['value']


    # outro

    blog_post_template_outro = f''' Write two additional sections strictly related to the same title and keyword, and include a strong conclusion at the end:
                                - Avoid passive voice entirely.
                                - Include references from the Quran and Hadith.
                                - Use simple language for clarity.
                                - Utilize transition words for better flow.
                                - Add one of these words once: (Insha'Allah, Masha'Allah, Alhamdulillah, SubhanAllah). Do not bold these words or include them in Quranic text.
                                - Do not write anything outside the blog content.
                                - Ensure all links are functional and not broken.
                                - Write Quranic text in *italic* format.
                            '''

    run = create_message_with_run(thread_id, blog_post_template_outro)
    blog_post_outro = get_assistant_response(thread_id, run.id, 20)


    # original_blog_post = get_assistant_response(thread_id, created_run.id, 20)
    original_blog_post = blog_post_intro['content']['value'] + blog_post_middle['content']['value'] + blog_post_outro['content']['value']

    # split_blog_intro = original_blog_intro['content']['value'].split('Conclusion:', 1)
    # if len(split_blog_intro) > 1:
    #     blog_intro_without_conclusion = split_blog_intro[0]
    # else:
    #     blog_intro_without_conclusion = split_blog_intro[0]

    # blog_outro = add_blog_outro(thread_id)
    # original_blog_post = blog_intro_without_conclusion + blog_outro['content']['value']

    blog_with_misspelling = original_blog_post.replace('O', '0', 4)

    # edited_blog_post = original_blog_post + blog_with_misspelling

    keyword_id = create_keyword_in_database(request_data.keyword)

    print(keyword_id, 'keyword created scucceflly')

    # original_blog_post

    soup = BeautifulSoup(original_blog_post, 'lxml')
    h1_text = soup.find('h1').get_text()

    # Find the text inside the <h1> tag
    h1_text = soup.find('h1').get_text()

    post_data = {
        'thread_id': thread_id,
        'original_post': original_blog_post,
        'edited_post': blog_with_misspelling,
        'created_at': datetime.now(timezone.utc),
        'created_by': request_data.created_by,
        'keyword_id': keyword_id,
        'post_details': { 
            'subject': request_data.subject,
            'audience': request_data.audience,
            'emotions': request_data.emotions,
            'goal': request_data.goal
        },
        'title': h1_text
        }

    post_id = create_post_in_database(BlogPostModel(**post_data))
    print(f'blog post created scucceflly with id {post_id}')

    if request_data.excerpt:
        excerpt = add_post_details(thread_id, 'Add EXCERPT to the post, write only the value without any extra letter')
        excerpt['content']['value'] = excerpt['content']['value'].replace('Excerpt:', '').replace('EXCERPT:', '') 
              

    if request_data.image:
        image_idea = add_post_details(thread_id, 'Please provide one suggestion for an image suitable for your main blog post without any extra letter, ensuring it aligns with Islamic principles. Include at least one person but no more than ten, positioned preferably on the right side or in the center not in the left. If the post does not focus on women specifically, exclude them from the image and include only men, also dont mention the Prophet Muhammad (pbuh)')
        image_idea['content']['value'] = image_idea['content']['value'].replace('Image:', '').replace('Image recommendation:', '').replace('Image suggestion:', '')

        print(f'Image idea created scucceflly for post {post_id}')
        # image_text = add_post_details(thread_id, 'Write only 1 sentence with 3 or 4 words to write them on the image without any extra letter')
        # image_text['content']['value'] = image_text['content']['value'].replace('"', '').replace('.', '')

        banner_image_path = create_images(image_idea['content']['value'], '1792x1024', (4, 1), post_id, 'banner')
        banner_destination = banner_image_path.split('/')[-1].replace('_', '/')
        banner = storage_service.upload_file(banner_image_path, f'blog_post/{banner_destination}')
        print(f'Banner image created scucceflly for post {post_id}')

        thumbnail_image_path = create_images(image_idea['content']['value'], '1024x1024', (2, 1), post_id, 'thumbnail')
        thumbnail_destination = thumbnail_image_path.split('/')[-1].replace('_', '/')
        thumbnail = storage_service.upload_file(thumbnail_image_path, f'blog_post/{thumbnail_destination}')
        print(f'Thumbnail image created scucceflly for post {post_id}')

        inline_image_path = create_images(image_idea['content']['value'], '1792x1024', (5, 2), post_id, 'inline')
        inline_destination = inline_image_path.split('/')[-1].replace('_', '/')
        inline = storage_service.upload_file(inline_image_path, f'blog_post/{inline_destination}')
        print(f'Inline image created scucceflly for post {post_id}')

        new_image_path = create_images(image_idea['content']['value'], '1792x1024', (16, 9), post_id, 'new')
        new_destination = new_image_path.split('/')[-1].replace('_', '/')
        new = storage_service.upload_file(new_image_path, f'blog_post/{new_destination}')
        print(f'New image created scucceflly for post {post_id}')

        remove_images_from_folder('app/core/tmp/blog_post')

    if request_data.alt:
        alt = add_post_details(thread_id, 'Add alt text, write only alt value without any additional words without any extra letter')
        alt['content']['value'] = alt['content']['value'].replace('Alt:', '').replace('Alt text:', '').replace('alt=', '').replace('alt:', '').replace('Alt Text:', '')
        print(f'alt text created scucceflly for post {post_id}')

    if request_data.caption:
        caption = add_post_details(thread_id, 'Add caption, write only the caption without any additional words')
        caption['content']['value'] = caption['content']['value'].replace('Caption:', '')
        print(f'caption created scucceflly for post {post_id}')

    if request_data.description:
        description = add_post_details(thread_id, 'Add description, write only the description without any extra letter')
        description['content']['value'] = description['content']['value'].replace('Description:', '').replace('description:', '')
        print(f'description created scucceflly for post {post_id}')

    if request_data.slug:
        slug = add_post_details(thread_id, 'Add Slug, write only the Slug without any additional words')
        # caption['content']['value'] = caption['content']['value'].replace('Caption:', '')
        print(f'slug created scucceflly for post {post_id}')

    if request_data.seo_title:
        seo_title = add_post_details(thread_id, 'Add SEO title, write only the SEO title without any additional words')
        print(f'seo title created scucceflly for post {post_id}')
        # caption['content']['value'] = caption['content']['value'].replace('Caption:', '')


    if request_data.meta_description:
        meta_description = add_post_details(thread_id, 'Add Meta description, write only the Meta description without any additional words')
        print(f'meta description created scucceflly for post {post_id}')
        # caption['content']['value'] = caption['content']['value'].replace('Caption:', '')

    post_data = {
    'excerpt': excerpt['content']['value'],
    'image_idea': image_idea['content']['value'],
    'alt': alt['content']['value'],
    'caption': caption['content']['value'],
    'description': description['content']['value'],
    'slug': slug['content']['value'],
    'seo_title': seo_title['content']['value'],
    'meta_description': meta_description['content']['value'],
    'banner_image': 'logo',
    'thumbnail_image': 'logo',
    'inline_image': 'logo',
    }

    update_post_in_database(post_id, BlogPostModel(**post_data), request_data.created_by)

    print(post_id)

    return {
        'post_id': post_id,
        'original_post': original_blog_post,
        'edited_post': blog_with_misspelling,
        'keyword_id': keyword_id,
        'title': h1_text,
        'excerpt': excerpt['content']['value'],
        'image_idea': image_idea['content']['value'],
        'banner_logo_image': 'logo',
        'thumbnail_logo_image': 'logo',
        'inline_logo_image': 'logo',
        'new_logo_image': 'logo',
        'alt': alt['content']['value'],
        'caption': caption['content']['value'],
        'description': description['content']['value'],
        'slug': slug['content']['value'],
        'seo_title': seo_title['content']['value'],
        'meta_description': meta_description['content']['value'],
    }

def create_posts(request_data: BlogPost, post_numbers=2):
    for index, _ in enumerate(range(post_numbers), start=1):
        print(f"Creating post {index} out of {post_numbers}")
        create_post(request_data)

def add_blog_outro(thread_id: str) -> Message:
    content = 'Add 2 sections, References, and Conclusion'

    run = create_message_with_run(thread_id, content)
    message = get_assistant_response(thread_id, run.id, 20)

    return message

def create_images(image_idea: str, dimensions: str, crop_ratio: tuple, post_id: str, type: str):
    print(image_idea, crop_ratio)
    original_image = image_service.create_image(image_idea, dimensions)
    image = original_image.model_dump()['data'][0]['url']
    print(image)
    
    image_path = crop_image_add_logo(image, crop_ratio, post_id, type)

    return image_path

def crop_image(image: str, crop_ratio: tuple):
    print('image', image)
    try:
        print('image', image)
        # response = requests.get(image)
        # print('response', response)
        # response.raise_for_status()
        # original_image = Image.open(BytesIO(response.content))
        original_image = Image.open(image)

        print('original_image', original_image)
        width, height = original_image.size
        crop_width = min(width, height * crop_ratio[0] / crop_ratio[1])
        crop_height = min(height, width * crop_ratio[1] / crop_ratio[0])
        cropped_image = original_image.crop(((width - crop_width) / 2, (height - crop_height) / 2, crop_width, crop_height))

        output_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app/core/tmp/blog_post')
        os.makedirs(output_folder, exist_ok=True)
        output_filename = os.path.join(output_folder, f'cropped_original_image_{crop_ratio[0]}x{crop_ratio[1]}.webp')
    
        cropped_image.save(output_filename, format='WEBP')
        print('output_filename', output_filename)
        return output_filename
    except requests.exceptions.RequestException as e:
        return f'Error fetching or cropping original image: {e}', 500

def crop_image_add_logo(image: str, crop_ratio: tuple, post_id: str, type: str):
    print('image', image)
    try:
        response = requests.get(image)
        print('response', response)
        response.raise_for_status()
        original_image = Image.open(BytesIO(response.content))
        print('response', response)

        width, height = original_image.size

        target_aspect_ratio = crop_ratio[0] / crop_ratio[1]
        original_aspect_ratio = width / height
        print('response', response)

        if original_aspect_ratio > target_aspect_ratio:
            new_width = int(height * target_aspect_ratio)
            new_height = height
        else:
            new_width = width
            new_height = int(width / target_aspect_ratio)

        left = (width - new_width) / 2
        top = (height - new_height) / 2
        right = (width + new_width) / 2
        bottom = (height + new_height) / 2

        cropped_image = original_image.crop((left, top, right, bottom))

        logo = Image.open('app/core/assets/images/logo.png')
        logo_width = 75
        ratio = logo_width / float(logo.size[0])
        logo_height = int(float(logo.size[1]) * float(ratio))
        logo = logo.resize((logo_width, logo_height))
        logo_background = Image.new('RGBA', logo.size, (255, 255, 255, 200))
        logo_background.paste(logo, (0, 0), logo)
        logo_position = (cropped_image.width - logo.width - 75, 0)
        
        cropped_image = cropped_image.convert('RGB')

        cropped_image.paste(logo_background, logo_position, logo_background)

        # Save to the /tmp directory
        output_folder = '/tmp/blog_post/'
        os.makedirs(output_folder, exist_ok=True)
        output_path = os.path.join(output_folder, f'{post_id}_{type}-logo.webp')

        cropped_image.save(output_path, 'WEBP')

        return output_path

    except requests.exceptions.RequestException as e:
        return f'Error fetching or cropping original image: {e}', 500
    
def add_text_to_image(thread_id: str, post_id: str, layout_width: int, type: str, words_space: int, text: str):
    if text is None: 
        image_text = add_post_details(thread_id, 'Write only 1 sentence with 3 or 4 words to write them on the image without any extra letter')
        text = image_text['content']['value'].replace('"', '').replace('.', '')

    print('text', text)
    print('post_id', post_id)
    print('type', type)

    image_path = f'blog_post/{post_id}/{type}-logo.webp'
    image = storage_service.get_image_url(image_path)
    print('image', image)

    response = requests.get(image)
    print('image', response)
    response.raise_for_status()
    main_image = Image.open(BytesIO(response.content))

    print('main', main_image)

    main_image = main_image.convert('RGB')

    draw = ImageDraw.Draw(main_image)
    background_width = main_image.width // layout_width

    font_size = 50
    font_path = 'app/core/assets/fonts/helvetica-rounded.otf'
    font = ImageFont.truetype(font_path, font_size)
    print(font)

    words = text.split()
    total_text_height = sum([draw.textbbox((0, 0), word, font=font)[3] for word in words])

    space_between_words = (main_image.height - total_text_height) / (len(words) + len(words) - 3) / words_space if len(words) > 1 else 0

    start_y = (main_image.height - total_text_height - space_between_words * (len(words) - 1)) / 2
    y_position = start_y
    horizontal_center = background_width / 2

    background_color = (255, 0, 0, 200)
    background = Image.new('RGBA', (background_width, main_image.height), background_color)
    main_image.paste(background, (0, 0), background)

    for word in words:
        word_bbox = draw.textbbox((0, 0), word, font=font)
        x_position = horizontal_center - (word_bbox[2] - word_bbox[0]) / 2

        word_position = (
            int(x_position),
            int(y_position)
        )

        background_color = (255, 0, 0, 200)
        background = Image.new('RGBA', (word_bbox[2] - word_bbox[0], word_bbox[3] - word_bbox[1]), background_color)

        main_image.paste(background, (int(x_position), int(y_position)), background)
        draw.text(word_position, word, fill=(255, 255, 255), font=font)

        y_position += word_bbox[3] - word_bbox[1] + space_between_words

    output_path = f'app/core/tmp/blog_post/{post_id}_{type}-text.webp'
    print('output_path', output_path)

    output_dir = os.path.dirname(output_path)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    main_image.save(output_path, format='WEBP')
    print('output_with_logo.webp', main_image)

    new_destination = output_path.split('/')[-1].replace('_', '/')
    new_image = storage_service.upload_file(output_path, f'blog_post/{new_destination}')

    print(new_destination, '======================')
    print(new_image, '[[[[[[[[[[[[[[[[[[]]]]]]]]]]]]]]]]]]')
    remove_images_from_folder('app/core/tmp/blog_post')

    post_data = {
        f'{type}_image': 'text',
    }

    update_database(post_id, BlogPostModel(**post_data))

    return {
        'image_url': new_image
    }

def remove_text_from_image(post_id: str, image_type: str):
    print('---------')

    update_database(post_id, BlogPostModel(**{f'{image_type}_image': 'logo'}))

    image_path = f'blog_post/{post_id}/{type}-logo.webp'
    image = storage_service.get_image_url(image_path)

    print(image)

    return {
        'image_url': image
    }

def add_logo_to_image(path: str, post_id: str, type: str):
    print('path--------------------------', path)
    main_image = Image.open(path)

    logo = Image.open('app/core/tmp/logo.png')
    logo_width = 75
    ratio = logo_width / float(logo.size[0])
    logo_height = int(float(logo.size[1]) * float(ratio))
    logo = logo.resize((logo_width, logo_height))
    logo_background = Image.new('RGBA', logo.size, (255, 255, 255, 200))
    logo_background.paste(logo, (0, 0), logo)
    logo_position = (main_image.width - logo.width - 75, 0)

    main_image = main_image.convert('RGB')

    main_image.paste(logo_background, logo_position, logo_background)
    
    main_image.save(f'app/core/tmp/blog_post/{post_id}_{type}_logo.webp')

    print('output_with_logo.webp', main_image)
    
    return f'app/core/tmp/blog_post/{post_id}_{type}_logo.webp'

def add_logo_and_text(path: str, text: str, layout_width: int, post_id: str, type: str, words_space: int):
    print('path', path)
    main_image = Image.open(path)

    logo = Image.open('app/core/tmp/logo.png')
    logo_width = 75
    ratio = logo_width / float(logo.size[0])
    logo_height = int(float(logo.size[1]) * float(ratio))
    logo = logo.resize((logo_width, logo_height))
    logo_background = Image.new('RGBA', logo.size, (255, 255, 255, 200))
    logo_background.paste(logo, (0, 0), logo)
    logo_position = (main_image.width - logo.width - 75, 0)

    main_image = main_image.convert('RGB')

    draw = ImageDraw.Draw(main_image)
    
    background_width = main_image.width // layout_width

    font_size = 50
    font_path = 'app/core/assets/fonts/helvetica-rounded.otf'
    font = ImageFont.truetype(font_path, font_size)
    print(font)

    words = text.split()

    total_text_height = sum([draw.textbbox((0, 0), word, font=font)[3] for word in words])

    space_between_words = (main_image.height - total_text_height) / (len(words) + len(words) - 3) / words_space if len(words) > 1 else 0

    start_y = (main_image.height - total_text_height - space_between_words * (len(words) - 1)) / 2

    y_position = start_y

    horizontal_center = background_width / 2

    background_color = (255, 0, 0, 200)
    background = Image.new('RGBA', (background_width, main_image.height), background_color)

    main_image.paste(background, (0, 0), background)

    for word in words:
        word_bbox = draw.textbbox((0, 0), word, font=font)
        x_position = horizontal_center - (word_bbox[2] - word_bbox[0]) / 2

        word_position = (
            int(x_position),
            int(y_position)
        )

        background_color = (255, 0, 0, 200)
        background = Image.new('RGBA', (word_bbox[2] - word_bbox[0], word_bbox[3] - word_bbox[1]), background_color)

        main_image.paste(background, (int(x_position), int(y_position)), background)

        draw.text(word_position, word, fill=(255, 255, 255), font=font)

        y_position += word_bbox[3] - word_bbox[1] + space_between_words

    main_image.paste(logo_background, logo_position, logo_background)
    
    main_image.save(f'app/core/tmp/blog_post/{post_id}_{type}.webp')

    print('output_with_logo.webp', main_image)
    
    return f'app/core/tmp/blog_post/{post_id}_{type}.webp'

def estimate_text_dimensions(draw, text, font):
    temp_img = Image.new('RGB', (1, 1))
    temp_draw = ImageDraw.Draw(temp_img)
    
    return temp_draw.textbbox((0, 0), text, font)

def remove_images_from_folder(folder_path):
    try:
        for file_name in os.listdir(folder_path):
            file_path = os.path.join(folder_path, file_name)
            if os.path.isfile(file_path):
                os.remove(file_path)
                print(f"Image '{file_name}' removed successfully.")
        print('All images removed from the folder.')
    except Exception as e:
        print(f'Error removing images: {e}')

def add_post_details(thread_id: str, content: str) -> MessageResponse:
    run = create_message_with_run(thread_id, content)
    message = get_assistant_response(thread_id, run.id, 5)

    unneeded_chars = ['"', "'", '*', '?', '!', ';', '/n', '\"']
    for i in unneeded_chars:
        message['content']['value'] = message['content']['value'].replace(i, '')

    return message

def add_new_section(request_data: AddSection) -> Dict[str, Any]:
    blog_post = firestore_service.get_document('blog_post', request_data.post_id)
    if blog_post is None:
        raise ValueError(f'Blog post with ID {request_data.post_id} not found.')

    print(blog_post['thread_id'])

    if(request_data.header):
        content = f'''Write me a new section with header {request_data.header} to the post'''
    else:
        # content = 'Write me a new section to the post'
        content = f'Rewrite the blog post with same exact text but add new section in appropriate place with the same criteria of the main blog post, write only the post without any extra letter'

    
    if(request_data.pre_section_number):
        content += f'''after section {request_data.pre_section_number}'''

    print(content)
    run = create_message_with_run(blog_post['thread_id'], content)
    new_section = get_assistant_response(blog_post['thread_id'], run.id, 20)
    
    # new_section_num = int(list(new_section['content']['value'].split(':')[0].split(' '))[-1])
    # last_section = get_last_section_number(blog_post['edited_post'])

    # if new_section_num > last_section + 1:
    #     new_section['content']['value'] = new_section['content']['value'].replace(f'Section {new_section_num}', f'Section {last_section + 1}')
    #     new_section_num = last_section + 1
    #     print('new_section 6uuuuu66', new_section['content']['value'])
    
    # post_with_shifted_sections = increment_sections(blog_post['edited_post'], new_section_num)
    # print('post_with_shifted_sections', post_with_shifted_sections)

    # index = post_with_shifted_sections.find(f'''Section {new_section_num + 1}''')
    # print('index', index)

    # if index != -1:
    #     extra_section_post = post_with_shifted_sections[:index] + new_section['content']['value'] + '' + post_with_shifted_sections[index:]
    # else:
    #     references_index = post_with_shifted_sections.find('References:')
    #     extra_section_post = post_with_shifted_sections[:references_index] + new_section['content']['value'] + post_with_shifted_sections[references_index:]

    # updated = update_database(request_data.post_id, BlogPostModel(**{
    #     'edited_post': extra_section_post,
    #     'last_updated_at': datetime.now(timezone.utc),
    #     'last_updated_by': get_logged_in_user_name(),
    # }))

    # print('updated', updated)

    # return {
    #     'extra_section_post': extra_section_post
    # }

    updated = update_database(request_data.post_id, BlogPostModel(**{
        'edited_post': new_section['content']['value'],
        'last_updated_at': datetime.now(timezone.utc),
        'last_updated_by': request_data.created_by,
    }))

    print('updated', updated)

    return {
        'post': new_section['content']['value']
    }

def get_last_section_number(text):
    last_section_index = text.rfind('Section')

    if last_section_index != -1:
        substring_from_last_section = text[last_section_index:]

        section_number_match = re.search(r'\d+', substring_from_last_section)
        if section_number_match:
            last_section_number = int(section_number_match.group())
            return last_section_number
        else:
            return None
    else:
        return None

def update_section_header(request_data: UpdateSectionHeader):
    blog_post = firestore_service.get_document('blog_post', request_data.post_id)
    if blog_post is None:
        raise ValueError(f'Blog post with ID {request_data.post_id} not found.')

    print(blog_post)
    print(request_data)
    # content = f'''Change header of section {request_data.section_number} {request_data.section}'''
    content = f'''Rewrite the blog post with same exact text but change this header '{request_data.section_header}' with another header'''

    if(request_data.requirements):
        content += f'''as {request_data.requirements}'''
    
    print(content)
    run = create_message_with_run(blog_post['thread_id'], content)
    section_with_new_header = get_assistant_response(blog_post['thread_id'], run.id, 20)

    # new_blog_post = replace_text_between_words(blog_post['edited_post'], f'''Section {request_data.section_number}:''', f'''Section {request_data.section_number + 1}:''', section_with_new_header['content']['value'])

    # updated = update_database(request_data.post_id, BlogPostModel(**{
    #     'edited_post': new_blog_post,
    #     'last_updated_at': datetime.now(timezone.utc),
    #     'last_updated_by': get_logged_in_u+4ser_name()
    # }))

    # print('updated', updated)
    # print(new_blog_post)

    # return {
    #     'new_blog_post': new_blog_post
    # }

    updated = update_database(request_data.post_id, BlogPostModel(**{
        'edited_post': section_with_new_header['content']['value'],
        'last_updated_at': datetime.now(timezone.utc),
        'last_updated_by': blog_post['created_name']
    }))

    print('updated', updated)
    print(section_with_new_header['content']['value'])

    return {
        'post': section_with_new_header['content']['value']
    }

def increment_sections(post: str, new_section_num: int):
    pattern = r'Section (\d+)'

    def replace_section(match):
        section_number = int(match.group(1))

        if section_number >= new_section_num:
            incremented_number = section_number + 1
            print(incremented_number)
            return f'Section {incremented_number}'
        else:
            return match.group(0)

    updated_text = re.sub(pattern, replace_section, post)
    
    return updated_text

def update_post_text(request_data: UpdateBlogPost) -> Dict[str, str]:
    blog_post = firestore_service.get_document('blog_post', request_data.post_id)
    if blog_post is None:
        raise ValueError(f'Blog post with ID {request_data.post_id} not found.')

    # content = f'''Write section {request_data.section_number} with edit this specific part from the blog post '{request_data.text}' '''

    content = f'''Rewrite the blog post with same exact text but change this specific part '{request_data.text}' '''

    if(request_data.requirements):
        content += f'''as {request_data.requirements}'''

    print(content)
    run = create_message_with_run(blog_post['thread_id'], content)
    message = get_assistant_response(blog_post['thread_id'], run.id, 20)

    # new_blog_post = replace_text_between_words(blog_post['edited_post'], f'''section {request_data.section_number}:''', f'''section {request_data.section_number + 1}:''', message['content']['value'])

    # updated = update_database(request_data.post_id, BlogPostModel(**{
    #     'edited_post': new_blog_post,
    #     'last_updated_at': datetime.now(timezone.utc),
    #     'last_updated_by': get_logged_in_user_name()
    # }))

    # return {
    #     'post': new_blog_post
    # }

    updated = update_database(request_data.post_id, BlogPostModel(**{
        'edited_post': message['content']['value'],
        'last_updated_at': datetime.now(timezone.utc),
        'last_updated_by': request_data.user_name
    }))

    return {
        'post': message['content']['value']
    }  

def replace_text_between_words(original_text: str, start_word: str, end_word: str, replacement_text: str) -> str:
    pattern = re.escape(start_word) + r'.*?' + re.escape(end_word)
    modified_text = re.sub(pattern, replacement_text, original_text)
    return modified_text

def update_post_details(post_id: str, type: PostDetailsType, user_name: str, requirements: str=None) -> PostDetailsUpdateResult:
    content = f'''Write new {type.value}'''

    if(requirements):
        print('------------------------')
        content += f''' as {requirements}'''

    content += f', send me the text without any extra words'

    print(content)

    blog_post = firestore_service.get_document('blog_post', post_id)
    if blog_post is None:
        raise ValueError(f'Blog post with ID {post_id} not found.')
    print('type.value', type.value)

    run = create_message_with_run(blog_post['thread_id'], content)
    message = get_assistant_response(blog_post['thread_id'], run.id, 5)

    unneeded_chars = ['"', "'", '*', '?', '!', ';', '/n', '\"']
    for i in unneeded_chars:
        message['content']['value'] = message['content']['value'].replace(i, '')

    updated = update_database(post_id, BlogPostModel(**{
        type.value: message['content']['value'],
        'last_updated_at': datetime.now(timezone.utc),
        'last_updated_by': user_name
    }))

    print('updated', updated)

    return {
        'field': type,
        'value': message['content']['value']
    }

def create_keyword_in_database(title: str):
    keyword_data = firestore_service.get_documents_by_query('keyword', [{'field': 'title', 'operator': 'EQUAL', 'value': title}])
    if keyword_data:
        keyword_id = keyword_data[0]['id']
    else:
        keyword_id = firestore_service.create_document_auto_id('keyword', KeywordModel(**{
            'title': title
        })
        .model_dump())

    return keyword_id

def create_post_in_database(blog_post: BlogPostModel):
    print('blog_post', blog_post)
    post_id = firestore_service.create_document_auto_id('blog_post', {
        'post_details': blog_post.post_details.model_dump(),
        'thread_id': blog_post.thread_id,
        'original_post': blog_post.original_post,
        'edited_post': blog_post.edited_post,
        '_keyword': blog_post.keyword_id,
        'created_at': blog_post.created_at,
        'created_by': blog_post.created_by,
        'last_updated_at': datetime.now(timezone.utc),
        'last_updated_by': blog_post.created_by,
        'title': blog_post.title
    })
    print('post_id', post_id)
    return post_id

def update_post_in_database(doc_id: str, blog_post: BlogPostModel, created_by: str):
    print(doc_id, blog_post)
    post_id = firestore_service.update_document('blog_post', doc_id, {
        'excerpt': blog_post.excerpt,
        'image_idea': blog_post.image_idea,
        'image_text': blog_post.image_text,
        'banner_image': blog_post.banner_image,
        'thumbnail_image': blog_post.thumbnail_image,
        'inline_image': blog_post.inline_image,
        'alt': blog_post.alt,
        'caption': blog_post.caption,
        'description': blog_post.description,
        'last_updated_at': datetime.now(timezone.utc),
        'last_updated_by': created_by,
        'slug': blog_post.slug,
        'meta_description' : blog_post.meta_description,
        'seo_title': blog_post.seo_title
    })
    return post_id

def update_database(doc_id: str, blog_post: BlogPostModel):
    print('[[[[[[[[[[[[[[[[[[]]]]]]]]]]]]]]]]]]', blog_post)
    filtered_attrs = {k: v for k, v in blog_post.dict().items() if v is not None}

    print(']]]]]]]]]]]]]]]', filtered_attrs, doc_id)

    print('--------------------', doc_id)
    post = firestore_service.update_document('blog_post', doc_id, filtered_attrs)

    return post

def update_image(request_data: UpdateImage):
    blog_post = firestore_service.get_document('blog_post', request_data.post_id)
    # print('blog_post', blog_post)
    if blog_post is None:
        raise ValueError(f'Blog post with ID {request_data.post_id} not found.')

    if request_data.image_type.value == 'banner':
        dimensions = '1792x1024'
        crop_ratio = (4, 1)
    elif request_data.image_type.value == 'thumbnail':
        dimensions = '1024x1024'
        crop_ratio = (2, 1)
    elif request_data.image_type.value == 'inline':
        dimensions = '1792x1024'
        crop_ratio = (5, 2)
    elif request_data.image_type.value == 'inline':
        dimensions = '1792x1024'
        crop_ratio = (16, 9)

    print('----------')
    print(blog_post['image_idea'], dimensions, crop_ratio, request_data.post_id, request_data.image_type.value)  
    print('----------')

    new_image_path = create_images(blog_post['image_idea'], dimensions, crop_ratio, request_data.post_id, request_data.image_type.value)
    new_destination = new_image_path.split('/')[-1].replace('_', '/')
    print('new_destination', new_destination)
    file = storage_service.upload_file(new_image_path, f'blog_post/{new_destination}')
    print('file-------', file)

    image_path = f'blog_post/{request_data.post_id}/{request_data.image_type.value}.webp'
    print('----------', image_path)

    new_image = storage_service.get_image_url(image_path)
    print(new_image, '==============================')
    remove_images_from_folder('app/core/tmp/blog_post')
    print('----------')

    updated = update_database(request_data.post_id, BlogPostModel(**{
        'last_updated_at': datetime.now(timezone.utc),
        'last_updated_by': request_data.user_name
    }))

    print('updated', updated)

    return {
        'new_image': new_image
    }

def update_images(request_data: UpdateImages):
    blog_post = firestore_service.get_document('blog_post', request_data.post_id)
    if blog_post is None:
        raise ValueError(f'Blog post with ID {request_data.post_id} not found.')

    image_idea = add_post_details(blog_post['thread_id'], 'Write me one new suggestion for an image suitable for the main blog post')
    image_idea['content']['value'] = image_idea['content']['value'].replace('Image:', '').replace('Image recommendation:', '').replace('Image suggestion:', '')


    image_text = add_post_details(blog_post['thread_id'], 'Write only 1 sentence with 3 or 4 words to write them on the image')
    image_text['content']['value'] = image_text['content']['value'].replace('"', '').replace('.', '')

    updated = update_database(request_data.post_id, BlogPostModel(**{
        'image_idea': image_idea['content']['value'],
        'image_text': image_text['content']['value'],
        'last_updated_at': datetime.now(timezone.utc),
        'last_updated_by': request_data.user_name
    }))

    print('updated', updated)

    banner_image_path = create_images(image_idea['content']['value'], '1792x1024', (4, 1), image_text['content']['value'], request_data.post_id, 'banner')
    banner_destination = banner_image_path.split('/')[-1].replace('_', '/')
    banner = storage_service.upload_file(banner_image_path, f'blog_post/{banner_destination}')
    print(banner)

    thumbnail_image_path = create_images(image_idea['content']['value'], '1024x1024', (2, 1), image_text['content']['value'], request_data.post_id, 'thumbnail')
    thumbnail_destination = thumbnail_image_path.split('/')[-1].replace('_', '/')
    thumbnail = storage_service.upload_file(thumbnail_image_path, f'blog_post/{thumbnail_destination}')
    print(thumbnail)

    inline_image_path = create_images(image_idea['content']['value'], '1792x1024', (5, 2), image_text['content']['value'], request_data.post_id, 'inline')
    inline_destination = inline_image_path.split('/')[-1].replace('_', '/')
    inline = storage_service.upload_file(inline_image_path, f'blog_post/{inline_destination}')
    print(inline)

    new_image_path = create_images(image_idea['content']['value'], '1792x1024', (16, 9), image_text['content']['value'], request_data.post_id, 'new')
    new_destination = new_image_path.split('/')[-1].replace('_', '/')
    new = storage_service.upload_file(new_image_path, f'blog_post/{new_destination}')
    print(new)

    updated = update_database(request_data.post_id, BlogPostModel(**{
        'banner_image': 'logo',
        'thumbnail_image': 'logo',
        'inline_image': 'logo',
        'new_image': 'logo',
        'last_updated_at': datetime.now(timezone.utc),
        'last_updated_by': request_data.user_name
    }))
    print('updated', updated)

    remove_images_from_folder('app/core/temp/blog_post')

    return {
        'new_image_idea': image_idea['content']['value'],
        'new_image_text': image_text['content']['value'],
        'new_banner_image': 'logo',
        'new_inline_image': 'logo',
        'new_thumbnail_image': 'logo',
        'new_image': 'logo'
    }

def get_posts(created_by_name):

    posts = firestore_service.get_documents_by_query('blog_post',
    [
        {
            "field": "created_by",
            "operator": "EQUAL",
            "value": created_by_name
        }
    ],
    {
          "field": "created_at",
          "direction": "DESC"
    }
    )

    if not posts:
        abort(404, description="Posts not found for this user")

    for post in posts:
        keyword_id = post['_keyword']

        if keyword_id:
            keyword_data = firestore_service.get_document('keyword', keyword_id)

            if keyword_data:
                post['keyword_name'] = keyword_data['title']

    return posts

def get_post(post_id):
    print(post_id)
    post = firestore_service.get_document('blog_post', post_id)

    if not post:
        # raise ValueError('Tweet not found')
        abort(404, description="Post not found")

    print('post', post)
    return post

def get_keyword_by_id(keyword_id):
    print(keyword_id, 'keyword_id')
    keyword_data = firestore_service.get_document('keyword', keyword_id)

    print(keyword_data, 'keyword')

    if keyword_data:
        keyword_id = keyword_data['title']
    print(keyword_data, '[[[[[[[[[[[[[[[]]]]]]]]]]]]]]]')

    if not keyword_id:
        # raise ValueError('Tweet not found')
        abort(404, description="Post not found")

    print('keyword_id', keyword_id)
    return {
        'keyword': keyword_data['title']
    }

def deletePost(postId):
    deletePost
    response = firestore_service.delete_document('blog_post', postId)
    print(response)

    return response

def test():
    posts = firestore_service.get_documents_by_query('blog_post')

    for post in posts:
        post['_keyword'] = 'jE2xjDyQRunpF1JxR9dz'
        post = firestore_service.update_document('blog_post', post['id'], post)



