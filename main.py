from app import create_app

app = create_app()

def main(request):
    """
    Entry point for Google Cloud Functions.
    This function handles the HTTP requests and forwards them to the Flask application.
    """
    with app.request_context(request.environ):
        # Process the request and generate a response
        response = app.full_dispatch_request()
        return response.get_data(), response.status_code, response.headers