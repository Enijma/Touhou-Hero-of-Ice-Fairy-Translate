import os
import sys
import io
import UnityPy
from bundle_utils import find_game_paths, CatalogIndex, load_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))

WORK_SCHEMES = os.path.join(GAME_ROOT, "Translation_Work", "06_Схемы_интерфейсов_PNG")
WORK_POPUPS = os.path.join(GAME_ROOT, "Translation_Work", "07_Окна_механик_DLC_PNG")

for w in [WORK_SCHEMES, WORK_POPUPS]:
    os.makedirs(os.path.join(w, "EN"), exist_ok=True)
    os.makedirs(os.path.join(w, "CN_Оригинал"), exist_ok=True)
    os.makedirs(os.path.join(w, "РУССКИЙ_ПЕРЕВОД"), exist_ok=True)

sa_dir, _ = find_game_paths(GAME_ROOT)
if not sa_dir:
    print("[ОШИБКА] Не найдена папка StreamingAssets игры!")
    sys.exit(1)

aa_dir = os.path.join(sa_dir, "aa")
streaming_dir = os.path.join(aa_dir, "StandaloneWindows64")
print(f"Экспорт из: {streaming_dir}")

# 1. Схемы интерфейсов (4K 资源: 界面教程 / 勇者模式教程 / UI界面 18..31)
schemes_exported = set()
catalog_path = os.path.join(aa_dir, "catalog.json")
if os.path.exists(catalog_path):
    idx = CatalogIndex(aa_dir)
    scheme_bundles = idx.find_bundles_by_predicate(
        lambda p: "/4k资源/" in p.lower() and ("界面教程" in p or "勇者模式教程" in p) and p.lower().endswith(".png")
    )
    popup_bundles = idx.find_bundles_by_predicate(
        lambda p: "/4k资源/ui界面/" in p.lower() and p.lower().endswith(".png")
    )
    for bname, paths in sorted(scheme_bundles.items()):
        bpath = os.path.join(streaming_dir, bname)
        if not os.path.exists(bpath):
            continue
        is_en = any("_en" in p.lower() for p in paths)
        dec, _ = load_bundle_bytes(bpath)
        env = UnityPy.load(io.BytesIO(dec))
        for obj in env.objects:
            if obj.type.name == 'Texture2D':
                t = obj.read()
                tname = getattr(t, 'm_Name', getattr(t, 'name', 'unnamed'))
                target_folder = os.path.join(WORK_SCHEMES, "EN" if is_en else "CN_Оригинал")
                t.image.save(os.path.join(target_folder, f"{tname}.png"))
                print(f"  [Схема {'EN' if is_en else 'CN'}] Сохранено: {tname}.png ({t.image.size})")
                schemes_exported.add(tname)

    for bname in sorted(popup_bundles):
        bpath = os.path.join(streaming_dir, bname)
        if not os.path.exists(bpath):
            continue
        dec, _ = load_bundle_bytes(bpath)
        env = UnityPy.load(io.BytesIO(dec))
        for obj in env.objects:
            if obj.type.name == 'Texture2D':
                t = obj.read()
                tname = getattr(t, 'm_Name', getattr(t, 'name', 'unnamed'))
                is_en = tname.endswith('_en')
                target_folder = os.path.join(WORK_POPUPS, "EN" if is_en else "CN_Оригинал")
                t.image.save(os.path.join(target_folder, f"{tname}.png"))
                print(f"  [Окно {'EN' if is_en else 'CN'}] Сохранено: {tname}.png ({t.image.size})")
else:
    bundles = [f for f in os.listdir(streaming_dir) if f.endswith('.bundle')]
    for bname in bundles:
        bpath = os.path.join(streaming_dir, bname)
        if any(k in bname for k in ["界面教程", "勇者模式教程"]) and "4k" in bname.lower():
            is_en = "_en" in bname
            dec, _ = load_bundle_bytes(bpath)
            env = UnityPy.load(io.BytesIO(dec))
            for obj in env.objects:
                if obj.type.name == 'Texture2D':
                    t = obj.read()
                    tname = getattr(t, 'm_Name', getattr(t, 'name', 'unnamed'))
                    target_folder = os.path.join(WORK_SCHEMES, "EN" if is_en else "CN_Оригинал")
                    t.image.save(os.path.join(target_folder, f"{tname}.png"))
                    print(f"  [Схема {'EN' if is_en else 'CN'}] Сохранено: {tname}.png ({t.image.size})")
                    schemes_exported.add(tname)
        if ("ui界面-" in bname or "ui界面_" in bname) and "4k" in bname.lower():
            dec, _ = load_bundle_bytes(bpath)
            env = UnityPy.load(io.BytesIO(dec))
            for obj in env.objects:
                if obj.type.name == 'Texture2D':
                    t = obj.read()
                    tname = getattr(t, 'm_Name', getattr(t, 'name', 'unnamed'))
                    is_en = tname.endswith('_en')
                    target_folder = os.path.join(WORK_POPUPS, "EN" if is_en else "CN_Оригинал")
                    t.image.save(os.path.join(target_folder, f"{tname}.png"))
                    print(f"  [Окно {'EN' if is_en else 'CN'}] Сохранено: {tname}.png ({t.image.size})")

print("Экспорт завершен успешно!")
