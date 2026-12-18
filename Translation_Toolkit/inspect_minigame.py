import os
import sys
import io
import UnityPy
from bundle_utils import find_game_paths, load_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')
game_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sa_dir, _ = find_game_paths(game_root)
bundle_dir = os.path.join(sa_dir, 'aa', 'StandaloneWindows64')

# Search ALL bundles for 'ultimate cucumber'
for fname in os.listdir(bundle_dir):
    if not fname.endswith('.bundle'):
        continue
    bp = os.path.join(bundle_dir, fname)
    try:
        dec, _ = load_bundle_bytes(bp)
        if b'ultimate cucumber' in dec.lower():
            print(f'FOUND IN BUNDLE: {fname}')
            env = UnityPy.load(io.BytesIO(dec))
            for obj in env.objects:
                try:
                    d = obj.read()
                    name = getattr(d, 'm_Name', getattr(d, 'name', 'unnamed'))
                    # check string representation
                    s = ''
                    if hasattr(d, 'm_Script'):
                        s = str(d.m_Script)
                    elif hasattr(d, 'text'):
                        s = str(d.text)
                    elif hasattr(d, 'to_dict'):
                        s = str(d.to_dict())
                    if 'ultimate cucumber' in s.lower():
                        print(f'  Object {obj.type.name}: {name}')
                        for line in s.split('\n'):
                            if 'ultimate cucumber' in line.lower():
                                print(f'    Line: {line}')
                except Exception as e:
                    pass
    except Exception as e:
        pass
