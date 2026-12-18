import os
import sys
import io
import shutil
import argparse
import UnityPy
from UnityPy.streams import EndianBinaryReader
from bundle_utils import find_game_paths, CatalogIndex, load_bundle_bytes, save_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work")
EDIT_DIR = os.path.join(WORK_DIR, "edit")
BACKUP_DIR = os.path.join(WORK_DIR, "backup", "original_video_bundles")
DIST_DIR = os.path.join(GAME_ROOT, "Dist_Patch")

VIDEOS_MAP = [
    {
        "name": "Воспоминания Чирно (Flashback / Memory)",
        "mp4_candidates": [
            os.path.join(EDIT_DIR, "回忆_en_2.mp4"),
            os.path.join(WORK_DIR, "extracted_videos", "回忆_ru.mp4"),
            os.path.join(EDIT_DIR, "回忆_ru.mp4"),
        ],
        "asset_path": "Assets/AddressableAssets/Mix/UI/Videos/6/2/回忆_en.mp4",
        "legacy_bundle": "assets-addressableassets-mix-ui-videos-6-2_assets_all.bundle",
        "clip_name": "回忆_en"
    },
    {
        "name": "Катсцена после победы над Дореми (After Doremy)",
        "mp4_candidates": [
            os.path.join(EDIT_DIR, "击败哆来咪后的演出_en_3.mp4"),
            os.path.join(EDIT_DIR, "击败哆来咪后的演出_en_2.mp4"),
            os.path.join(EDIT_DIR, "击败哆来咪后的演出_ru.mp4"),
            os.path.join(WORK_DIR, "extracted_videos", "击败哆来咪后的演出_ru.mp4"),
        ],
        "asset_path": "Assets/AddressableAssets/Mix/UI/Videos/5/击败哆来咪后的演出_en.mp4",
        "legacy_bundle": "assets-addressableassets-mix-ui-videos-5_assets_all.bundle",
        "clip_name": "击败哆来咪后的演出_en"
    }
]

def patch_video_into_bundle(bundle_source_path: str, mp4_path: str, expected_clip: str, encrypt: bool):
    with open(mp4_path, 'rb') as f:
        video_bytes = f.read()
    
    dec_data, _ = load_bundle_bytes(bundle_source_path)
    env = UnityPy.load(io.BytesIO(dec_data))
    
    res_names = [k for k in env.file.files.keys() if k.endswith('.resource')]
    if not res_names:
        raise RuntimeError(f"В бандле {bundle_source_path} не найден .resource файл!")
    res_name = res_names[0]
    
    orig_flags = getattr(env.file.files[res_name], 'flags', 0)
    reader = EndianBinaryReader(video_bytes)
    reader.flags = orig_flags
    env.file.files[res_name] = reader
    
    clip_found = False
    for obj in env.objects:
        if obj.type.name == 'VideoClip':
            clip = obj.read()
            clip.m_ExternalResources.m_Size = len(video_bytes)
            clip.save()
            clip_found = True
            print(f"      [+] Обновлен VideoClip '{getattr(clip, 'm_Name', expected_clip)}' (размер: {len(video_bytes)} байт)")
    
    if not clip_found:
        raise RuntimeError(f"VideoClip не найден в бандле {bundle_source_path}!")
        
    saved_lz4 = env.file.save(packer='lz4')
    return save_bundle_bytes(saved_lz4, encrypt=encrypt)

def verify_bundle(out_bundle: bytes, expected_video_bytes: bytes):
    from bundle_utils import decrypt_bundle_bytes
    dec, _ = decrypt_bundle_bytes(out_bundle)
    env = UnityPy.load(io.BytesIO(dec))
    res_names = [k for k in env.file.files.keys() if k.endswith('.resource')]
    assert res_names, "Проверка не удалась: нет .resource"
    read_bytes = env.file.files[res_names[0]].bytes
    assert len(read_bytes) == len(expected_video_bytes), "Проверка не удалась: не совпадает длина видео"
    assert read_bytes == expected_video_bytes, "Проверка не удалась: байты видео не совпадают"

def main():
    parser = argparse.ArgumentParser(description="Запаковка переведенных видео-катсцен (MP4) в игру и Dist_Patch")
    parser.add_argument("--no-install", action="store_true", help="Не применять изменения в игру сразу, только собрать Dist_Patch")
    args = parser.parse_args()

    print("=" * 65)
    print("  Touhou Hero of Ice Fairy - Запаковка видео-катсцен")
    print("=" * 65)

    streaming_dir, data_dir_name = find_game_paths(GAME_ROOT)
    if not streaming_dir or not data_dir_name:
        print("[ОШИБКА] Не удалось найти папки игры!")
        sys.exit(1)

    os.makedirs(BACKUP_DIR, exist_ok=True)
    aa_dir = os.path.join(streaming_dir, "aa")
    catalog = CatalogIndex(aa_dir) if os.path.exists(os.path.join(aa_dir, "catalog.json")) else None
    game_aa_dir = os.path.join(aa_dir, "StandaloneWindows64")
    dist_aa_dir = os.path.join(DIST_DIR, data_dir_name, "StreamingAssets", "aa", "StandaloneWindows64")
    os.makedirs(dist_aa_dir, exist_ok=True)

    success_count = 0

    for item in VIDEOS_MAP:
        title = item["name"]
        bundle_file = (catalog.find_bundle_for_asset(item["asset_path"]) if catalog else None) or item["legacy_bundle"]
        expected_clip = item["clip_name"]
        
        # Находим рабочий MP4 файл
        mp4_found = None
        for cand in item["mp4_candidates"]:
            if os.path.exists(cand) and os.path.getsize(cand) > 1000000:
                mp4_found = cand
                break
                
        if not mp4_found:
            print(f"[-] Пропуск '{title}': MP4 файл с переводом не найден.")
            continue
            
        print(f"\n[*] Обработка: {title} -> {bundle_file}")
        print(f"    Видео: {os.path.relpath(mp4_found, GAME_ROOT)} ({os.path.getsize(mp4_found) / (1024*1024):.2f} MB)")
        
        game_bundle_path = os.path.join(game_aa_dir, bundle_file)
        backup_bundle_path = os.path.join(BACKUP_DIR, bundle_file)
        
        if not os.path.exists(game_bundle_path) and not os.path.exists(backup_bundle_path):
            print(f"    [!] Ошибка: оригинальный бандл {bundle_file} не найден в игре!")
            continue

        # Определяем, зашифрован ли актуальный бандл игры
        encrypt_output = False
        if os.path.exists(game_bundle_path):
            _, encrypt_output = load_bundle_bytes(game_bundle_path)

        # Создаем бэкап оригинального бандла, если его еще нет
        if not os.path.exists(backup_bundle_path):
            shutil.copy2(game_bundle_path, backup_bundle_path)
            print(f"    [+] Создан бэкап оригинала: {os.path.relpath(backup_bundle_path, GAME_ROOT)}")

        # В качестве основы всегда используем чистый бэкап
        try:
            with open(mp4_found, 'rb') as f:
                target_video_bytes = f.read()

            out_bundle = patch_video_into_bundle(backup_bundle_path, mp4_found, expected_clip, encrypt=encrypt_output)
            verify_bundle(out_bundle, target_video_bytes)
            print("    [+] Проверка целостности пройдена (видео совпадает 1:1)")

            # Сохранение в Dist_Patch
            dist_bundle_path = os.path.join(dist_aa_dir, bundle_file)
            with open(dist_bundle_path, 'wb') as f:
                f.write(out_bundle)
            print(f"    [+] Сохранено в Dist_Patch: {os.path.relpath(dist_bundle_path, GAME_ROOT)} ({len(out_bundle) / (1024*1024):.2f} MB)")

            # Установка в игру
            if not args.no_install:
                with open(game_bundle_path, 'wb') as f:
                    f.write(out_bundle)
                print(f"    [+] Установлено в игру: {os.path.relpath(game_bundle_path, GAME_ROOT)}")
                
            success_count += 1
        except Exception as e:
            print(f"    [ОШИБКА] Не удалось запаковать {bundle_file}: {e}")

    print("\n" + "=" * 65)
    print(f"Завершено! Успешно обновлено катсцен: {success_count}/{len(VIDEOS_MAP)}")
    print("=" * 65)

if __name__ == '__main__':
    main()
