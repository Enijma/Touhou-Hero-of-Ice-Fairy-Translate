import os
import sys
import io
import shutil
import hashlib
import argparse
from PIL import Image
import UnityPy
from bundle_utils import find_game_paths, CatalogIndex, load_bundle_bytes, save_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work", "05_Обучающие_карточки_PNG")
EN_DIR = os.path.join(WORK_DIR, "EN")
RU_DIR = os.path.join(WORK_DIR, "РУССКИЙ_ПЕРЕВОД")
DIST_DIR = os.path.join(GAME_ROOT, "Dist_Patch")

parser = argparse.ArgumentParser(description="Запаковка переведенных обучающих карточек (PNG) в игру")
parser.add_argument("--force", action="store_true", help="Запаковать все картинки из папки перевода, даже если они не изменялись")
parser.add_argument("--no-install", action="store_true", help="Не применять изменения в игру сразу, только собрать Dist_Patch")
parser.add_argument("--specific", type=str, default="", help="Запаковать только конкретное имя текстуры (без .png)")
args = parser.parse_args()

print("=" * 65)
print("  Touhou Hero of Ice Fairy - Запаковка обучающих карточек")
print("=" * 65)

if not os.path.exists(RU_DIR):
    print(f"[ОШИБКА] Папка с русскими картинками не найдена:\n{RU_DIR}")
    sys.exit(1)

# 1. Поиск оригинальных путей
streaming_dir, data_dir_name = find_game_paths(GAME_ROOT)

if not streaming_dir or not data_dir_name:
    print("[ОШИБКА] Не удалось найти папку StreamingAssets игры!")
    sys.exit(1)

aa_dir = os.path.join(streaming_dir, "aa")
sw_dir = os.path.join(aa_dir, "StandaloneWindows64")
dist_streaming = os.path.join(DIST_DIR, data_dir_name, "StreamingAssets")
dist_bundle_dir = os.path.join(dist_streaming, "aa", "StandaloneWindows64")
os.makedirs(dist_bundle_dir, exist_ok=True)

# 2. Определяем, какие картинки были отредактированы
def calc_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

modified_images = {} # name -> PIL.Image

for fname in os.listdir(RU_DIR):
    if not fname.lower().endswith(".png"):
        continue
    tex_name = os.path.splitext(fname)[0]
    if args.specific and tex_name != args.specific:
        continue
    
    ru_path = os.path.join(RU_DIR, fname)
    en_path = os.path.join(EN_DIR, fname)
    
    is_modified = False
    if args.force:
        is_modified = True
    elif not os.path.exists(en_path):
        is_modified = True
    else:
        ru_hash = calc_sha256(ru_path)
        en_hash = calc_sha256(en_path)
        if ru_hash != en_hash:
            is_modified = True
            
    if is_modified:
        try:
            img = Image.open(ru_path).convert("RGBA")
            modified_images[tex_name] = img
            print(f"[+] Найдена отредактированная карточка: {fname} ({img.size[0]}x{img.size[1]})")
        except Exception as e:
            print(f"[!] Ошибка открытия {ru_path}: {e}")

if not modified_images:
    print("\n[!] Не найдено измененных картинок в папке:\n" + RU_DIR)
    print("    Картинки в РУССКИЙ_ПЕРЕВОД совпадают с оригиналами EN.")
    print("    Отредактируйте нужные PNG (например, в Photoshop/Figma) и запустите скрипт снова.")
    print("    (Или используйте флаг --force для принудительной пересборки всех карточек).")
    sys.exit(0)

print(f"\n[+] Всего карточек для запаковки: {len(modified_images)}")

# 3. Находим все бандлы _en для всех уровней разрешения (4k, 2k, 1k)
target_bundles = {} # bundle_filename -> full_path
catalog_path = os.path.join(aa_dir, "catalog.json")
if os.path.exists(catalog_path):
    idx = CatalogIndex(aa_dir)
    matched = idx.find_bundles_by_predicate(
        lambda p: "教程弹窗/" in p and "/_en/" in p.lower() and p.lower().endswith(".png")
    )
    for bname in matched:
        cand = os.path.join(sw_dir, bname)
        if os.path.exists(cand):
            target_bundles[bname] = cand
else:
    for root, dirs, files in os.walk(streaming_dir):
        for f in files:
            if f.endswith('.bundle') and "教程弹窗-" in f and "-_en-" in f:
                target_bundles[f] = os.path.join(root, f)

print(f"[+] Найдено целевых бандлов обучения (4K, 2K, 1K): {len(target_bundles)}")

# 4. Обрабатываем бандлы
total_patched_bundles = 0

for bname, bpath in sorted(target_bundles.items()):
    clean_dec_data, was_encrypted = load_bundle_bytes(bpath)
    env = UnityPy.load(io.BytesIO(clean_dec_data))
    bundle_needs_save = False
    
    for obj in env.objects:
        if obj.type.name == 'Texture2D':
            data = obj.read()
            tname = getattr(data, 'm_Name', '')
            if tname in modified_images:
                ru_img = modified_images[tname]
                target_w = data.m_Width
                target_h = data.m_Height
                
                if ru_img.size != (target_w, target_h):
                    resized_img = ru_img.resize((target_w, target_h), Image.Resampling.LANCZOS)
                else:
                    resized_img = ru_img
                    
                data.image = resized_img
                data.save()
                bundle_needs_save = True
                print(f"  -> Вшита текстура [{tname}] ({target_w}x{target_h}) в бандл {bname}")
                
    if bundle_needs_save:
        saved_lz4 = env.file.save(packer="lz4")
        out_bundle = save_bundle_bytes(saved_lz4, encrypt=was_encrypted)
        
        # Сохранение в Dist_Patch
        dist_file = os.path.join(dist_bundle_dir, bname)
        with open(dist_file, 'wb') as f:
            f.write(out_bundle)
            
        # Установка в игру
        if not args.no_install:
            shutil.copy2(dist_file, bpath)
            
        total_patched_bundles += 1

print("\n" + "=" * 65)
print(f"Сборка карточек завершена успешно!")
print(f"Обновлено бандлов (4K/2K/1K): {total_patched_bundles}")
print(f"Файлы помещены в патч:\n{dist_bundle_dir}")
if not args.no_install:
    print(f"Изменения автоматически установлены в игру для тестирования.")
print("=" * 65)
