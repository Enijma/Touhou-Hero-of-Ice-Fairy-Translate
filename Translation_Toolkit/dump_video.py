import os
import sys
import io
import UnityPy
from bundle_utils import find_game_paths, CatalogIndex, load_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')


def dump_video_clip(bundle_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    dec, _ = load_bundle_bytes(bundle_path)
    env = UnityPy.load(io.BytesIO(dec))
    for obj in env.objects:
        if obj.type.name == "VideoClip":
            clip = obj.read()
            name = getattr(clip, 'm_Name', getattr(clip, 'name', 'video'))
            print(f"Dumping VideoClip: {name} (size: {len(clip.m_VideoData)})")
            out_file = os.path.join(out_dir, f"{name}.mp4")
            with open(out_file, 'wb') as f:
                f.write(clip.m_VideoData)
            print(f"Saved to {out_file}")


def main():
    game_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    sa_dir, _ = find_game_paths(game_root)
    aa_dir = os.path.join(sa_dir, "aa")
    streaming = os.path.join(aa_dir, 'StandaloneWindows64')
    catalog = CatalogIndex(aa_dir) if os.path.exists(os.path.join(aa_dir, "catalog.json")) else None
    out_dir = os.path.join(game_root, "Translation_Work", "extracted_videos")

    for asset_path, legacy_name in [
        ("Assets/AddressableAssets/Mix/UI/Videos/6/2/回忆_en.mp4", "assets-addressableassets-mix-ui-videos-6-2_assets_all.bundle"),
        ("Assets/AddressableAssets/Mix/UI/Videos/6/1/回忆_cn.mp4", "assets-addressableassets-mix-ui-videos-6-1_assets_all.bundle"),
    ]:
        bname = (catalog.find_bundle_for_asset(asset_path) if catalog else None) or legacy_name
        bp = os.path.join(streaming, bname)
        if os.path.exists(bp):
            dump_video_clip(bp, out_dir)


if __name__ == '__main__':
    main()
