# Minimal helpers so YOLOv5 utils imports work

class TryExcept:
    """Decorator that wraps a function and ignores any exceptions."""

    def __init__(self, message=""):
        self.message = message

    def __call__(self, func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception:
                # In full YOLO this would log self.message; here we just ignore.
                return None
        return wrapper

def emojis(s=""):
    """Return text unchanged (YOLOv5 uses this to add emojis in logs)."""
    return s

def threaded(func):
    """No-op threaded decorator: just returns the function itself."""
    return func
