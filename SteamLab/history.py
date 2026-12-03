"""Local, human-readable calculation history."""
import json
from pathlib import Path
from datetime import datetime

PATH = Path.home() / '.steamlab' / 'history.json'

def load():
    try:
        data = json.loads(PATH.read_text(encoding='utf-8'))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []

def save(items):
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(items[-100:], indent=2), encoding='utf-8')

def add(items, pairs):
    items.append({'time': datetime.now().isoformat(timespec='seconds'), 'inputs': pairs})
    save(items)
