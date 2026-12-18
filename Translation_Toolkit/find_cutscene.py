import os
import sys
import io
import UnityPy
from bundle_utils import find_game_paths, CatalogIndex, load_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')


def inspect_bundle(bundle_path):
    dec, _ = load_bundle_bytes(bundle_path)
    env = UnityPy.load(io.BytesIO(dec))
    types = {}
    names = []
    for obj in env.objects:
        t = obj.type.name
        types[t] = types.get(t, 0) + 1
        try:
            d = obj.read()
            name = getattr(d, 'm_Name', getattr(d, 'name', ''))
            if name:
                names.append((t, name))
        except Exception:
            pass
    return types, names


def main():
    game_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    sa_dir, _ = find_game_paths(game_root)
    aa_dir = os.path.join(sa_dir, "aa")
    streaming = os.path.join(aa_dir, 'StandaloneWindows64')

    print("[*] Inspecting mix-ui-videos...")
    if os.path.exists(os.path.join(aa_dir, "catalog.json")):
        idx = CatalogIndex(aa_dir)
        targets = idx.find_bundles_by_predicate(lambda p: "Mix/UI/Videos/" in p)
        for f in sorted(targets):
            bp = os.path.join(streaming, f)
            if os.path.exists(bp):
                types, names = inspect_bundle(bp)
                print(f"{f} ({targets[f][0]}): {types} -> {names[:5]}")
    else:
        for f in os.listdir(streaming):
            if 'mix-ui-videos' in f and f.endswith('.bundle'):
                bp = os.path.join(streaming, f)
                types, names = inspect_bundle(bp)
                print(f"{f}: {types} -> {names[:5]}")


if __name__ == '__main__':
    main()
