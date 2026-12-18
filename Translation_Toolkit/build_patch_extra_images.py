import os
import sys
import io
from PIL import Image
import UnityPy
from bundle_utils import find_game_paths, CatalogIndex, load_bundle_bytes, save_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_SCHEMES_RU = os.path.join(GAME_ROOT, "Translation_Work", "06_Схемы_интерфейсов_PNG", "РУССКИЙ_ПЕРЕВОД")
WORK_POPUPS_RU = os.path.join(GAME_ROOT, "Translation_Work", "07_Окна_механик_DLC_PNG", "РУССКИЙ_ПЕРЕВОД")
WORK_ROCKET_RU = os.path.join(GAME_ROOT, "Translation_Work", "08_Обучающие_карточки_Ракета_PNG", "РУССКИЙ_ПЕРЕВОД")
WORK_EXTRA_RU = os.path.join(GAME_ROOT, "Translation_Work", "09_Остальные_картинки_PNG", "РУССКИЙ_ПЕРЕВОД")

print("=" * 70)
print("  Touhou Hero of Ice Fairy - Сборка патча схем и окон (PNG)")
print("=" * 70)

sa_dir, data_dir_name = find_game_paths(GAME_ROOT)
if not sa_dir or not data_dir_name:
    print("[ОШИБКА] Не удалось найти папку StreamingAssets игры!")
    sys.exit(1)

aa_dir = os.path.join(sa_dir, "aa")
streaming_dir = os.path.join(aa_dir, "StandaloneWindows64")
patch_streaming_dir = os.path.join(GAME_ROOT, "Dist_Patch", data_dir_name, "StreamingAssets", "aa", "StandaloneWindows64")
os.makedirs(patch_streaming_dir, exist_ok=True)

# Collect all translated files
ru_images = {}
for d in [WORK_SCHEMES_RU, WORK_POPUPS_RU, WORK_ROCKET_RU, WORK_EXTRA_RU]:
    if os.path.exists(d):
        for f in os.listdir(d):
            if f.endswith('.png'):
                name_key = f[:-4]
                ru_images[name_key] = os.path.join(d, f)

if not ru_images:
    print("В папках РУССКИЙ_ПЕРЕВОД пока нет готовых файлов PNG.")
    print(f"Поместите переведенные картинки в:\n  {WORK_SCHEMES_RU}\n  {WORK_POPUPS_RU}\n  {WORK_ROCKET_RU}\n  {WORK_EXTRA_RU}")
    sys.exit(0)

print(f"Найдено {len(ru_images)} переведенных картинок:")
for k in sorted(ru_images.keys()):
    print(f"  * {k}")

# Find which bundles need updating via catalog.json (or legacy filename fallback)
bundles_to_update = set()
catalog_path = os.path.join(aa_dir, "catalog.json")
if os.path.exists(catalog_path):
    idx = CatalogIndex(aa_dir)
    matched = idx.find_bundles_by_predicate(
        lambda p: p.startswith("Assets/AddressableAssets/SingleSprite/")
        and os.path.splitext(os.path.basename(p))[0] in ru_images
    )
    for bname in matched:
        if os.path.exists(os.path.join(streaming_dir, bname)):
            bundles_to_update.add(bname)
else:
    all_bundles = [f for f in os.listdir(streaming_dir) if f.endswith('.bundle')]
    for bname in all_bundles:
        if not any(k in bname for k in ["界面教程", "勇者模式教程", "ui界面-", "ui界面_", "小火箭", "dlc", "4k", "2k", "1k", "杂-弹窗", "杂"]):
            continue
        bpath = os.path.join(streaming_dir, bname)
        try:
            dec, _ = load_bundle_bytes(bpath)
            env = UnityPy.load(io.BytesIO(dec))
            for obj in env.objects:
                if obj.type.name == 'Texture2D':
                    t = obj.read()
                    tname = getattr(t, 'm_Name', getattr(t, 'name', 'unnamed'))
                    if tname in ru_images:
                        bundles_to_update.add(bname)
                        break
        except Exception:
            pass

print(f"\nБандлов для обновления: {len(bundles_to_update)}")

for bname in sorted(bundles_to_update):
    print(f"\n-> Обработка: {bname}")
    src_bundle = os.path.join(streaming_dir, bname)
    dec, was_encrypted = load_bundle_bytes(src_bundle)
    env = UnityPy.load(io.BytesIO(dec))
    
    modified = False
    for obj in env.objects:
        if obj.type.name == 'Texture2D':
            t = obj.read()
            tname = getattr(t, 'm_Name', getattr(t, 'name', 'unnamed'))
            if tname in ru_images:
                img_path = ru_images[tname]
                orig_w, orig_h = t.image.size
                with Image.open(img_path) as im:
                    im_rgba = im.convert('RGBA')
                    if im_rgba.size != (orig_w, orig_h):
                        print(f"   Масштабирование {tname}: {im_rgba.size} -> ({orig_w}, {orig_h})")
                        im_rgba = im_rgba.resize((orig_w, orig_h), Image.Resampling.LANCZOS)
                    t.image = im_rgba
                    t.save()
                    modified = True
                    print(f"   [OK] Внедрена русская версия для: {tname} ({orig_w}x{orig_h})")
                    
    if modified:
        new_dec = env.file.save(packer='lz4')
        new_out = save_bundle_bytes(new_dec, encrypt=was_encrypted, zero_pad=True)
        
        # Write to game
        with open(src_bundle, 'wb') as f:
            f.write(new_out)
            
        # Write to Dist_Patch
        dst_patch_bundle = os.path.join(patch_streaming_dir, bname)
        with open(dst_patch_bundle, 'wb') as f:
            f.write(new_out)
        print(f"   -> Сохранен в игру и Dist_Patch")

print("\n" + "=" * 70)
print("  Сборка патча успешно завершена!")
print("=" * 70)
