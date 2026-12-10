# Writes data/mock/situationers.json from the three source files. Run: python3 data_src/mock/build_mock.py
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from sit_a import S as A
from sit_b import S as B
from sit_c import S as C
items = A + B + C
ids = [x['id'] for x in items]; assert len(ids) == len(set(ids)), 'duplicate id'
out = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'mock', 'situationers.json')
json.dump(items, open(out, 'w'), ensure_ascii=False, indent=1)
print(len(items), 'situationers ->', os.path.normpath(out))
