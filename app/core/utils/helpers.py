from datetime import datetime

def object_to_dict(obj, attribute_names):
    return {attr: isoformat(getattr(obj, attr, None)) for attr in attribute_names}

def isoformat(value):
    if isinstance(value, datetime):
        return value.isoformat()
    else:
        return value