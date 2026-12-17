import json
from pathlib import Path
SPEC = json.loads((Path(__file__).with_name('spec.json')).read_text(encoding='utf-8'))
from src import extra
extra.attach(SPEC)
