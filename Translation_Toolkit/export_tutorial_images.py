import os
import sys
import io
import shutil
from PIL import Image
import UnityPy
from bundle_utils import find_game_paths, CatalogIndex, load_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work", "05_Обучающие_карточки_PNG")
EN_DIR = os.path.join(WORK_DIR, "EN")
CN_DIR = os.path.join(WORK_DIR, "CN_Оригинал")
RU_DIR = os.path.join(WORK_DIR, "РУССКИЙ_ПЕРЕВОД")

os.makedirs(EN_DIR, exist_ok=True)
os.makedirs(CN_DIR, exist_ok=True)
os.makedirs(RU_DIR, exist_ok=True)

print("=" * 65)
print("  Touhou Hero of Ice Fairy - Экспорт обучающих карточек (PNG)")
print("=" * 65)

streaming_dir, _ = find_game_paths(GAME_ROOT)
if not streaming_dir:
    print("[ОШИБКА] Не найдена папка StreamingAssets игры!")
    sys.exit(1)

aa_dir = os.path.join(streaming_dir, "aa")
sw_dir = os.path.join(aa_dir, "StandaloneWindows64")
print(f"[+] Папка ассетов: {sw_dir}")

# Ищем все 4K бандлы обучения для _en и _cn
en_bundles = []
cn_bundles = []
catalog_path = os.path.join(aa_dir, "catalog.json")
if os.path.exists(catalog_path):
    idx = CatalogIndex(aa_dir)
    for bname in idx.find_bundles_by_predicate(lambda p: "教程弹窗/4k/_en/" in p.lower() and p.lower().endswith(".png")):
        cand = os.path.join(sw_dir, bname)
        if os.path.exists(cand):
            en_bundles.append(cand)
    for bname in idx.find_bundles_by_predicate(lambda p: "教程弹窗/4k/_cn/" in p.lower() and p.lower().endswith(".png")):
        cand = os.path.join(sw_dir, bname)
        if os.path.exists(cand):
            cn_bundles.append(cand)
else:
    for root, dirs, files in os.walk(streaming_dir):
        for f in files:
            if f.endswith('.bundle') and "教程弹窗-4k-" in f:
                full_path = os.path.join(root, f)
                if "-_en-" in f:
                    en_bundles.append(full_path)
                elif "-_cn-" in f:
                    cn_bundles.append(full_path)

print(f"[+] Найдено 4K бандлов на английском: {len(en_bundles)}")
print(f"[+] Найдено 4K бандлов на китайском: {len(cn_bundles)}")

# Описания карточек для справки
IMAGE_DESC = {
    "DLC2购买提示": "Подсказка покупки DLC 2",
    "教程_HUD介绍": "Обучение: Элементы боевого HUD интерфейса",
    "教程_临时测试结语": "Эпилог / Завершение временного теста",
    "教程_兔子列车": "Обучение: Устройство Кроличьего Поезда",
    "教程_冰雪飞行1": "Обучение: Полёт Сырно (стр. 1 - на земле)",
    "教程_冰雪飞行2": "Обучение: Полёт Сырно (стр. 2 - в воздухе)",
    "教程_冲刺": "Обучение: Рывок (дэш) и неуязвимость",
    "教程_切换符卡": "Обучение: Смена активных спелл-карт",
    "教程_前情提要A": "Обучение: Сводка сюжета (Часть A)",
    "教程_前情提要B": "Обучение: Сводка сюжета (Часть B)",
    "教程_勇气等级": "Обучение: Механика Уровня Храбрости",
    "教程_吧台": "Обучение: Бар и напитки Рейсен",
    "教程_图鉴": "Обучение: Энциклопедия и статистика",
    "教程_地图仪": "Обучение: Планшет выбора глав и миссий",
    "教程_射击": "Обучение: Стрельба и прицеливание",
    "教程_帮助模式A": "Обучение: Режим помощи (Упрощение боссов A)",
    "教程_帮助模式B": "Обучение: Режим помощи (Упрощение боссов B)",
    "教程_帮助模式C": "Обучение: Режим помощи (Упрощение боссов C)",
    "教程_床": "Обучение: Кровать в вагоне отдыха",
    "教程_战斗配置界面介绍": "Обучение: Меню экипировки карт и предметов",
    "教程_挑战关卡A": "Обучение: Испытания и босс-раш (Часть A)",
    "教程_挑战关卡B": "Обучение: Испытания и босс-раш (Часть B)",
    "教程_涂鸦墙": "Обучение: Доска воспоминаний / Достижения",
    "教程_留声机": "Обучение: Музыкальный проигрыватель",
    "教程_移动": "Обучение: Базовое перемещение и прыжки",
    "教程_练习模式": "Обучение: Режим тренировки спелл-карт",
    "教程_释放符卡": "Обучение: Активация спелл-карты"
}

extracted_en = []
extracted_cn = []

# 1. Экспорт EN
print("\n[1/3] Извлечение английских карточек...")
for bp in sorted(en_bundles):
    clean_bytes, _ = load_bundle_bytes(bp)
    env = UnityPy.load(io.BytesIO(clean_bytes))
    for obj in env.objects:
        if obj.type.name == 'Texture2D':
            data = obj.read()
            name = getattr(data, 'm_Name', '')
            out_file = os.path.join(EN_DIR, f"{name}.png")
            data.image.save(out_file)
            extracted_en.append((name, data.image.size, out_file))
            print(f"  -> Сохранен EN: {name}.png ({data.image.size[0]}x{data.image.size[1]})")

# 2. Экспорт CN
print("\n[2/3] Извлечение китайских оригиналов...")
for bp in sorted(cn_bundles):
    clean_bytes, _ = load_bundle_bytes(bp)
    env = UnityPy.load(io.BytesIO(clean_bytes))
    for obj in env.objects:
        if obj.type.name == 'Texture2D':
            data = obj.read()
            name = getattr(data, 'm_Name', '')
            out_file = os.path.join(CN_DIR, f"{name}.png")
            data.image.save(out_file)
            extracted_cn.append((name, data.image.size, out_file))
            print(f"  -> Сохранен CN: {name}.png ({data.image.size[0]}x{data.image.size[1]})")

# 3. Подготовка папки для русского перевода
print("\n[3/3] Подготовка папки РУССКИЙ_ПЕРЕВОД...")
for name, size, en_path in extracted_en:
    ru_path = os.path.join(RU_DIR, f"{name}.png")
    if not os.path.exists(ru_path):
        shutil.copy2(en_path, ru_path)

readme_lines = [
    "# Обучающие карточки (Туториалы) - Touhou Hero of Ice Fairy",
    "",
    "В этой папке находятся все всплывающие карточки обучения управления и механик игры.",
    "",
    "## Структура папок:",
    "* `EN/` — Английские оригиналы (высокое разрешение 2500x2000).",
    "* `CN_Оригинал/` — Китайские оригиналы (для сверки смысла и точных терминов).",
    "* `РУССКИЙ_ПЕРЕВОД/` — **Сюда сохраняйте готовые отредактированные русские картинки** (в формате PNG, с теми же именами файлов).",
    "",
    "## Как запаковать в игру:",
    "Запустите скрипт `Translation_Toolkit/build_patch_images.py` или батник `СОБРАТЬ_РУСИФИКАТОР.bat`.",
    "Скрипт автоматически возьмёт отредактированные картинки из папки `РУССКИЙ_ПЕРЕВОД`, смасштабирует их для всех настроек разрешения (4K, 2K, 1K), зашифрует и установит в игру и в папку `Dist_Patch`.",
    "",
    "## Список всех карточек:",
    "| Файл PNG | Разрешение | Описание карточки |",
    "|---|---|---|"
]

for name, size, _ in sorted(extracted_en):
    desc = IMAGE_DESC.get(name, "Обучающая карточка")
    readme_lines.append(f"| `{name}.png` | {size[0]}x{size[1]} | {desc} |")

readme_path = os.path.join(WORK_DIR, "СПИСОК_И_ИНСТРУКЦИЯ.md")
with open(readme_path, "w", encoding="utf-8") as f:
    f.write("\n".join(readme_lines))

print("\n" + "=" * 65)
print(f"Экспорт завершён успешно!")
print(f"Всего извлечено карточек: {len(extracted_en)}")
print(f"Папка с файлами: {WORK_DIR}")
print("=" * 65)
