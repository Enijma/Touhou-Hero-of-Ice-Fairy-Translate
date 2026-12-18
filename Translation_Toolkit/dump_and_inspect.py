import os
import sys
import io
import UnityPy
from bundle_utils import find_game_paths, CatalogIndex, load_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')


def dump_video_from_bundle(bundle_path, out_file):
    dec, _ = load_bundle_bytes(bundle_path)
    env = UnityPy.load(io.BytesIO(dec))
    bf = list(env.files.values())[0]
    for fname, fobj in bf.files.items():
        if fname.endswith('.resource'):
            data = fobj.bytes if hasattr(fobj, 'bytes') else fobj.read()
            os.makedirs(os.path.dirname(out_file), exist_ok=True)
            with open(out_file, 'wb') as fp:
                fp.write(data)
            print(f"Dumped {bundle_path} -> {out_file} ({len(data)} bytes)")
            return True
    return False


def main():
    game_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    sa_dir, _ = find_game_paths(game_root)
    aa_dir = os.path.join(sa_dir, "aa")
    streaming = os.path.join(aa_dir, "StandaloneWindows64")
    catalog = CatalogIndex(aa_dir) if os.path.exists(os.path.join(aa_dir, "catalog.json")) else None
    out_dir = os.path.join(game_root, "Translation_Work", "extracted_videos")

    videos = [
        ("Assets/AddressableAssets/Mix/UI/Videos/6/1/回忆_cn.mp4", "assets-addressableassets-mix-ui-videos-6-1_assets_all.bundle", "回忆_cn.mp4"),
        ("Assets/AddressableAssets/Mix/UI/Videos/6/2/回忆_en.mp4", "assets-addressableassets-mix-ui-videos-6-2_assets_all.bundle", "回忆_en.mp4"),
        ("Assets/AddressableAssets/Mix/UI/Videos/4/击败哆来咪后的演出_cn.mp4", "assets-addressableassets-mix-ui-videos-4_assets_all.bundle", "击败哆来咪后的演出_cn.mp4"),
        ("Assets/AddressableAssets/Mix/UI/Videos/5/击败哆来咪后的演出_en.mp4", "assets-addressableassets-mix-ui-videos-5_assets_all.bundle", "击败哆来咪后的演出_en.mp4"),
        ("Assets/AddressableAssets/Mix/UI/Videos/2/倒放_cn.mp4", "assets-addressableassets-mix-ui-videos-2_assets_all.bundle", "倒放_cn.mp4"),
        ("Assets/AddressableAssets/Mix/UI/Videos/3/倒放_en.mp4", "assets-addressableassets-mix-ui-videos-3_assets_all.bundle", "倒放_en.mp4"),
    ]

    for asset_path, legacy_name, out_name in videos:
        bname = (catalog.find_bundle_for_asset(asset_path) if catalog else None) or legacy_name
        bp = os.path.join(streaming, bname)
        op = os.path.join(out_dir, out_name)
        if not os.path.exists(op) and os.path.exists(bp):
            dump_video_from_bundle(bp, op)
        else:
            print(f"Already exists or missing bundle: {op}")


if __name__ == '__main__':
    main()
