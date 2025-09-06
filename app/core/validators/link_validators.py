import re

def validate_link(v):
    if not re.match(r'^[a-zA-Z0-9_/:.-]+$', v):
        raise ValueError("Invalid characters in link. Only alphanumeric characters, underscores, and hyphens are allowed.")
    return v