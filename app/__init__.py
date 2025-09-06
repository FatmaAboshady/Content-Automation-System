import json
from flask import Flask, current_app, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from app.modules.google_services.firebase.firebase_auth import initialize_firebase
from app.modules.google_services.storage.service.storage_service import initialize_storage

from app.modules.openai.assistant.route.assistant_route import assistant_route
from app.modules.openai.thread.route.thread_route import thread_route
from app.modules.openai.message.route.message_route import message_route
from app.modules.openai.run.route.run_route import run_route
from app.modules.blog_post.route.blog_post_route import blog_post_route
from app.modules.openai.image.route.image_route import image_route
from app.modules.google_services.firestore.route.firestore_route import firestore_route
from app.modules.google_services.storage.route.storage_route import storage_route
from app.core.shared.shared_route import shared_route
from app.core.auth.auth_route import auth_route
from app.modules.social_media.meta.route.meta_route import meta_route
from app.modules.social_media.instagram.route.instagram_route import instagram_route
from app.modules.social_media.x.route.x_route import x_route
from app.modules.wordpress.route.wordpress_route import wordpress_route
from app.modules.intercom.route.intercom_route import intercom_route
from app.modules.message_analyzer.route.message_analyzer_route import message_analyzer_route
from app.modules.text_humanizer.route.text_humanizer_route import text_humanizer_route

from app.modules.parameters_check.route.parameters_check_route import parameters_check_route

from app.core.utils.error_message import register_error_handlers

def create_app():
    app = Flask(__name__)
    app.config.from_pyfile('../config.py')

    JWTManager(app)
    CORS(app, origins=[ "http://localhost:4200"],
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
        max_age=3600)

    initialize_firebase()
    initialize_storage()

    app.register_blueprint(firestore_route, url_prefix='/firestore')
    app.register_blueprint(storage_route, url_prefix='/storage')

    app.register_blueprint(shared_route, url_prefix='/shared')
    app.register_blueprint(auth_route, url_prefix='/auth')

    app.register_blueprint(assistant_route, url_prefix='/assistants')
    app.register_blueprint(thread_route, url_prefix='/threads')
    app.register_blueprint(message_route, url_prefix='/messages')
    app.register_blueprint(run_route, url_prefix='/runs')
    app.register_blueprint(image_route, url_prefix='/images')

    app.register_blueprint(blog_post_route, url_prefix='/blog_post')

    app.register_blueprint(meta_route, url_prefix='/meta')
    app.register_blueprint(instagram_route, url_prefix='/instagram')
    app.register_blueprint(x_route, url_prefix='/x')

    app.register_blueprint(wordpress_route, url_prefix='/wordpress')

    app.register_blueprint(intercom_route, url_prefix='/intercom')

    app.register_blueprint(message_analyzer_route, url_prefix='/message_analyzer')
    app.register_blueprint(text_humanizer_route, url_prefix='/text_humanizer')

    app.register_blueprint(parameters_check_route, url_prefix='/parameters_check')

    register_error_handlers(app)

    return app