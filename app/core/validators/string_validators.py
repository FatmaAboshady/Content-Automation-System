import re

def validate_alphanumeric(v):
    if not re.match(r'^[a-zA-Z0-9_-]+$', v):
        raise ValueError("Invalid characters. Only alphanumeric characters, underscores, and hyphens are allowed.")
    return v