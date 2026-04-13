def is_image_file(filename):
    valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']
    return any(filename.lower().endswith(ext) for ext in valid_extensions)

def undo_action(action_stack):
    if action_stack:
        return action_stack.pop()
    return None

def validate_image_format(image):
    if not isinstance(image, str) or not is_image_file(image):
        raise ValueError("Invalid image format. Supported formats are: .jpg, .jpeg, .png, .gif, .bmp")