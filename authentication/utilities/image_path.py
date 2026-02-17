import uuid

def ProfileImagePath(instance, filename):
    user_id = instance.id if instance.id else "temp"
    name = instance.name or "user"
    ext = filename.split('.')[-1]
    new_filename = f"{uuid.uuid4()}.{ext}"
    
    return f"user/profile/{new_filename}"
    