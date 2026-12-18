import os
import sys
import io
import shutil
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
import UnityPy
from bundle_utils import find_game_paths, find_config_bundle, load_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work")
os.makedirs(WORK_DIR, exist_ok=True)

print("=" * 60)
print("  Touhou Hero of Ice Fairy - Экспорт текстов для перевода")
print("=" * 60)

streaming_dir, _ = find_game_paths(GAME_ROOT)
bundle_path = find_config_bundle(streaming_dir) if streaming_dir else None

if not streaming_dir or not bundle_path:
    print("[ОШИБКА] Не найдена папка StreamingAssets или бандл конфигураций!")
    sys.exit(1)

print(f"[+] Папка StreamingAssets: {streaming_dir}")
print(f"[+] Бандл конфигураций: {bundle_path}")

# 1. Экспорт Dialogue.xlsx (только если файла еще нет)
src_dialogue = os.path.join(streaming_dir, "Dialogue.xlsx")
dst_dialogue = os.path.join(WORK_DIR, "01_Сюжетные_диалоги.xlsx")
if not os.path.exists(dst_dialogue) and os.path.exists(src_dialogue):
    shutil.copy2(src_dialogue, dst_dialogue)
    print(f"[+] Скопирован: 01_Сюжетные_диалоги.xlsx")
else:
    print(f"[*] 01_Сюжетные_диалоги.xlsx уже существует (сохранен с текущими переводами)")

# 2. Экспорт DialogueBubble.xlsx (только если файла еще нет)
src_bubble = os.path.join(streaming_dir, "DialogueBubble.xlsx")
dst_bubble = os.path.join(WORK_DIR, "02_Боевые_реплики_и_выборы.xlsx")
if not os.path.exists(dst_bubble) and os.path.exists(src_bubble):
    shutil.copy2(src_bubble, dst_bubble)
    print(f"[+] Скопирован: 02_Боевые_реплики_и_выборы.xlsx")
else:
    print(f"[*] 02_Боевые_реплики_и_выборы.xlsx уже существует (сохранен с текущими переводами)")

# 3. Загрузка (при необходимости расшифровка) CfgText
clean_dec_data, _ = load_bundle_bytes(bundle_path)
env = UnityPy.load(io.BytesIO(clean_dec_data))

config_texts = {}
for obj in env.objects:
    if obj.type.name == "TextAsset":
        data = obj.read()
        name = getattr(data, 'm_Name', getattr(data, 'name', ''))
        script = getattr(data, 'm_Script', getattr(data, 'script', ''))
        if isinstance(script, bytes):
            text_val = script.decode('utf-8', errors='ignore')
        else:
            text_val = str(script)
        config_texts[name] = text_val

# Сохраняем CfgText.xlsx
cfg_text_str = config_texts.get('CfgText', '')
wb_cfg = openpyxl.Workbook()
ws_cfg = wb_cfg.active
ws_cfg.title = "CfgText (Интерфейс и Описания)"

header_fill = PatternFill(start_color="2B5797", end_color="2B5797", fill_type="solid")
header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
ru_header_fill = PatternFill(start_color="107C41", end_color="107C41", fill_type="solid")

ws_cfg.append(["ID строки", "Оригинал (Китайский)", "Оригинал (Английский)", "Русский перевод (Ваш текст)", "Японский"])

for cell in ws_cfg[1]:
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center", vertical="center")
ws_cfg.cell(row=1, column=4).fill = ru_header_fill

lines = cfg_text_str.splitlines()
for line in lines[3:]:
    if not line.strip():
        continue
    parts = line.split('#')
    line_id = parts[0] if len(parts) > 0 else ""
    cn = parts[1] if len(parts) > 1 else ""
    en = parts[2] if len(parts) > 2 else ""
    ja = parts[3] if len(parts) > 3 else ""
    ws_cfg.append([line_id, cn, en, en, ja])

ws_cfg.column_dimensions['A'].width = 12
ws_cfg.column_dimensions['B'].width = 40
ws_cfg.column_dimensions['C'].width = 45
ws_cfg.column_dimensions['D'].width = 50
ws_cfg.column_dimensions['E'].width = 30
ws_cfg.freeze_panes = "A2"

for row in ws_cfg.iter_rows(min_row=2):
    for cell in row:
        cell.alignment = Alignment(wrap_text=True, vertical="top")

dst_cfg = os.path.join(WORK_DIR, "03_Интерфейс_Предметы_Навыки_CfgText.xlsx")
wb_cfg.save(dst_cfg)
print(f"[+] Экспортирован: 03_Интерфейс_Предметы_Навыки_CfgText.xlsx ({len(lines)-3} строк)")

# 4. Комиксы и Музыка
wb_extra = openpyxl.Workbook()

ws_comic = wb_extra.active
ws_comic.title = "CfgComic"
ws_comic.append(["ID", "NextID", "Китайский", "Английский", "Русский перевод", "Японский", "Длительность (сек)", "Префаб", "EnterSkip"])
for cell in ws_comic[1]:
    cell.font = header_font
    cell.fill = header_fill
ws_comic.cell(row=1, column=5).fill = ru_header_fill

comic_lines = config_texts.get('CfgComic', '').splitlines()
for line in comic_lines[3:]:
    if not line.strip():
        continue
    parts = line.split('#')
    cid = parts[0] if len(parts) > 0 else ""
    nid = parts[1] if len(parts) > 1 else ""
    cn = parts[2] if len(parts) > 2 else ""
    en = parts[3] if len(parts) > 3 else ""
    ja = parts[4] if len(parts) > 4 else ""
    dur = parts[5] if len(parts) > 5 else ""
    pref = parts[8] if len(parts) > 8 else ""
    skip = parts[11] if len(parts) > 11 else ""
    ws_comic.append([cid, nid, cn, en, en, ja, dur, pref, skip])

ws_comic.column_dimensions['A'].width = 8
ws_comic.column_dimensions['B'].width = 8
ws_comic.column_dimensions['C'].width = 40
ws_comic.column_dimensions['D'].width = 45
ws_comic.column_dimensions['E'].width = 50
ws_comic.column_dimensions['F'].width = 30
ws_comic.freeze_panes = "A2"

ws_music = wb_extra.create_sheet(title="CfgMusicAppreciate")
ws_music.append(["ID", "BGM Префаб", "Тип", "Условие", "Китайское название", "Английское название", "Русское название", "Японское название"])
for cell in ws_music[1]:
    cell.font = header_font
    cell.fill = header_fill
ws_music.cell(row=1, column=7).fill = ru_header_fill

music_lines = config_texts.get('CfgMusicAppreciate', '').splitlines()
for line in music_lines[3:]:
    if not line.strip():
        continue
    parts = line.split('#')
    mid = parts[0] if len(parts) > 0 else ""
    bgm = parts[2] if len(parts) > 2 else ""
    mtype = parts[3] if len(parts) > 3 else ""
    cond = parts[4] if len(parts) > 4 else ""
    cn = parts[6] if len(parts) > 6 else ""
    en = parts[7] if len(parts) > 7 else ""
    ja = parts[8] if len(parts) > 8 else ""
    ws_music.append([mid, bgm, mtype, cond, cn, en, en, ja])

ws_music.column_dimensions['A'].width = 8
ws_music.column_dimensions['B'].width = 20
ws_music.column_dimensions['C'].width = 8
ws_music.column_dimensions['D'].width = 25
ws_music.column_dimensions['E'].width = 30
ws_music.column_dimensions['F'].width = 35
ws_music.column_dimensions['G'].width = 35
ws_music.column_dimensions['H'].width = 30
ws_music.freeze_panes = "A2"

dst_extra = os.path.join(WORK_DIR, "04_Комиксы_и_Музыка.xlsx")
wb_extra.save(dst_extra)
print(f"[+] Экспортирован: 04_Комиксы_и_Музыка.xlsx")

# 5. Экспорт диалогов DLC (05, 06, 07 и Markdown)
print("\n[+] Запуск экспорта дополнительных диалогов и DLC...")
dlc_exporter = os.path.join(BASE_DIR, "export_dlc_dialogues.py")
if os.path.exists(dlc_exporter):
    import subprocess
    subprocess.run([sys.executable, dlc_exporter], check=True)

dlc_md_exporter = os.path.join(BASE_DIR, "create_dlc_md_editors.py")
if os.path.exists(dlc_md_exporter):
    import subprocess
    subprocess.run([sys.executable, dlc_md_exporter], check=True)

print("\n" + "=" * 60)
print(f"Готово! Все файлы для перевода созданы в папке:\n{WORK_DIR}")
print("=" * 60)
