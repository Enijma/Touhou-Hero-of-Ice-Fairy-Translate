import os
import sys
import io
import shutil
import argparse
import openpyxl
import UnityPy
from bundle_utils import find_game_paths, find_config_bundle, load_bundle_bytes, save_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work")
DIST_DIR = os.path.join(GAME_ROOT, "Dist_Patch")

parser = argparse.ArgumentParser(description="Сборка русификатора Touhou Hero of Ice Fairy")
parser.add_argument("--no-install", action="store_true", help="Не применять изменения в папку игры сразу, только собрать Dist_Patch")
args = parser.parse_args()

print("=" * 60)
print("  Touhou Hero of Ice Fairy - Сборка русификатора")
print("=" * 60)

# --- 1. Поиск оригинальных путей в игре ---
streaming_dir, data_dir_name = find_game_paths(GAME_ROOT)
bundle_path = find_config_bundle(streaming_dir) if streaming_dir else None

if not streaming_dir or not bundle_path:
    print("[ОШИБКА] Не удалось найти папки игры или бандл конфигураций!")
    sys.exit(1)

print(f"[+] Бандл конфигураций: {os.path.basename(bundle_path)}")

# Создаем структуру Dist_Patch
dist_streaming = os.path.join(DIST_DIR, data_dir_name, "StreamingAssets")
dist_bundle_dir = os.path.join(dist_streaming, "aa", "StandaloneWindows64")
os.makedirs(dist_bundle_dir, exist_ok=True)

# --- 2. Чтение 01_Сюжетные_диалоги.xlsx ---
# Примечание: игра в обычном режиме читает CfgDialogue/CfgDialogueBubble из бандла,
# поэтому не перезаписываем StreamingAssets/Dialogue.xlsx и DialogueBubble.xlsx.
f_dialogue = os.path.join(WORK_DIR, "01_Сюжетные_диалоги.xlsx")
dialogue_map = {} # id -> en_text
if os.path.exists(f_dialogue):
    
    wb_d = openpyxl.load_workbook(f_dialogue, data_only=True)
    if "Dialogue" in wb_d.sheetnames:
        ws_d = wb_d['Dialogue']
        for r in range(4, ws_d.max_row + 1):
            raw_id = ws_d.cell(row=r, column=1).value
            if raw_id is None or str(raw_id).startswith('='):
                c = ws_d.cell(row=r, column=3).value
                d = ws_d.cell(row=r, column=4).value
                j = ws_d.cell(row=r, column=5).value
                if c is not None and d is not None and j is not None:
                    try:
                        raw_id = int(c) * 10000 + int(d) * 100 + int(j)
                    except:
                        pass
            rid = str(raw_id or '').strip()
            val = ws_d.cell(row=r, column=10).value # Col J
            if rid and val is not None:
                dialogue_map[rid] = str(val).replace('\r\n', '\n')
    print(f"[+] Загружено {len(dialogue_map)} сюжетных диалогов из 01_Сюжетные_диалоги.xlsx")

# --- 2.1 Чтение 05_Диалоги_DLC_Сюжетные.xlsx ---
f_dlc_dialogue = os.path.join(WORK_DIR, "05_Диалоги_DLC_Сюжетные.xlsx")
if os.path.exists(f_dlc_dialogue):
    wb_dlc_d = openpyxl.load_workbook(f_dlc_dialogue, data_only=True)
    if "Dialogue" in wb_dlc_d.sheetnames:
        ws_dlc_d = wb_dlc_d['Dialogue']
        dlc_cnt = 0
        for r in range(4, ws_dlc_d.max_row + 1):
            rid = str(ws_dlc_d.cell(row=r, column=1).value or '').strip()
            val = ws_dlc_d.cell(row=r, column=10).value
            if rid and val is not None:
                dialogue_map[rid] = str(val).replace('\r\n', '\n')
                dlc_cnt += 1
        print(f"[+] Загружено {dlc_cnt} DLC диалогов из 05_Диалоги_DLC_Сюжетные.xlsx")

# --- 3. Чтение 02_Боевые_реплики_и_выборы.xlsx ---
f_bubble = os.path.join(WORK_DIR, "02_Боевые_реплики_и_выборы.xlsx")
bubble_map = {} # id -> {content, a, b, c, d}
if os.path.exists(f_bubble):
    
    wb_b = openpyxl.load_workbook(f_bubble, data_only=True)
    f_bubble_bak = os.path.join(WORK_DIR, "backup", "02_Боевые_реплики_и_выборы.xlsx")
    wb_b_bak = openpyxl.load_workbook(f_bubble_bak, data_only=True) if os.path.exists(f_bubble_bak) else None
    ws_b_bak = wb_b_bak['DialogueBubble'] if wb_b_bak else None

    if "DialogueBubble" in wb_b.sheetnames:
        ws_b = wb_b['DialogueBubble']
        for r in range(4, ws_b.max_row + 1):
            raw_id = ws_b.cell(row=r, column=1).value
            if (raw_id is None or str(raw_id).startswith('=')) and ws_b_bak:
                raw_id = ws_b_bak.cell(row=r, column=1).value
            if raw_id is None or str(raw_id).startswith('='):
                c = ws_b.cell(row=r, column=3).value
                d = ws_b.cell(row=r, column=4).value
                e = ws_b.cell(row=r, column=5).value
                if c is not None and d is not None and e is not None:
                    try:
                        raw_id = int(c) * 10000 + int(d) * 100 + int(e)
                    except:
                        pass
            rid = str(raw_id or '').strip()
            if rid and not rid.startswith('='):
                c_val = ws_b.cell(row=r, column=10).value # Col J (Main)
                a_val = ws_b.cell(row=r, column=16).value # Col P (A)
                b_val = ws_b.cell(row=r, column=21).value # Col U (B)
                c_val_choice = ws_b.cell(row=r, column=26).value # Col Z (C)
                d_val = ws_b.cell(row=r, column=31).value # Col AE (D)
                bubble_map[rid] = {
                    'content': str(c_val).replace('\r\n', '\n') if c_val is not None else None,
                    'a': str(a_val).replace('\r\n', '\n') if a_val is not None else None,
                    'b': str(b_val).replace('\r\n', '\n') if b_val is not None else None,
                    'c': str(c_val_choice).replace('\r\n', '\n') if c_val_choice is not None else None,
                    'd': str(d_val).replace('\r\n', '\n') if d_val is not None else None,
                }
    print(f"[+] Загружено {len(bubble_map)} боевых реплик и выборов из 02_Боевые_реплики_и_выборы.xlsx")

# --- 3.1 Чтение 06_Реплики_и_выборы_DLC.xlsx ---
f_dlc_bubble = os.path.join(WORK_DIR, "06_Реплики_и_выборы_DLC.xlsx")
if os.path.exists(f_dlc_bubble):
    wb_dlc_b = openpyxl.load_workbook(f_dlc_bubble, data_only=True)
    if "DialogueBubble" in wb_dlc_b.sheetnames:
        ws_dlc_b = wb_dlc_b['DialogueBubble']
        dlc_b_cnt = 0
        for r in range(4, ws_dlc_b.max_row + 1):
            rid = str(ws_dlc_b.cell(row=r, column=1).value or '').strip()
            if rid:
                c_val = ws_dlc_b.cell(row=r, column=10).value
                a_val = ws_dlc_b.cell(row=r, column=16).value
                b_val = ws_dlc_b.cell(row=r, column=21).value
                c_val_choice = ws_dlc_b.cell(row=r, column=26).value
                d_val = ws_dlc_b.cell(row=r, column=31).value
                bubble_map[rid] = {
                    'content': str(c_val).replace('\r\n', '\n') if c_val is not None else None,
                    'a': str(a_val).replace('\r\n', '\n') if a_val is not None else None,
                    'b': str(b_val).replace('\r\n', '\n') if b_val is not None else None,
                    'c': str(c_val_choice).replace('\r\n', '\n') if c_val_choice is not None else None,
                    'd': str(d_val).replace('\r\n', '\n') if d_val is not None else None,
                }
                dlc_b_cnt += 1
        print(f"[+] Загружено {dlc_b_cnt} DLC боевых реплик из 06_Реплики_и_выборы_DLC.xlsx")

# --- 4. Чтение перевода CfgText ---
f_cfg = os.path.join(WORK_DIR, "03_Интерфейс_Предметы_Навыки_CfgText.xlsx")
cfg_translations = {} # id -> ru_text
if os.path.exists(f_cfg):
    wb_cfg = openpyxl.load_workbook(f_cfg, data_only=True)
    ws_cfg = wb_cfg.active
    for row in ws_cfg.iter_rows(min_row=2, values_only=True):
        if row and len(row) >= 4:
            row_id = str(row[0]).strip()
            ru_val = row[3]
            if ru_val is not None:
                cfg_translations[row_id] = str(ru_val).replace("\r\n", "\n")
    print(f"[+] Загружено {len(cfg_translations)} строк из 03_Интерфейс_Предметы_Навыки_CfgText.xlsx")

# --- 5. Чтение перевода Комиксов и Музыки ---
f_extra = os.path.join(WORK_DIR, "04_Комиксы_и_Музыка.xlsx")
comic_translations = {}
music_translations = {}
if os.path.exists(f_extra):
    wb_extra = openpyxl.load_workbook(f_extra, data_only=True)
    if "CfgComic" in wb_extra.sheetnames:
        ws_c = wb_extra["CfgComic"]
        for row in ws_c.iter_rows(min_row=2, values_only=True):
            if row and len(row) >= 5:
                cid = str(row[0]).strip()
                ru_val = row[4]
                if ru_val is not None:
                    comic_translations[cid] = str(ru_val).replace("\r\n", "\n")
    if "CfgMusicAppreciate" in wb_extra.sheetnames:
        ws_m = wb_extra["CfgMusicAppreciate"]
        for row in ws_m.iter_rows(min_row=2, values_only=True):
            if row and len(row) >= 7:
                mid = str(row[0]).strip()
                ru_val = row[6]
                if ru_val is not None:
                    music_translations[mid] = str(ru_val).replace("\r\n", "\n")
    print(f"[+] Загружено {len(comic_translations)} строк комиксов и {len(music_translations)} названий музыки из 04_Комиксы_и_Музыка.xlsx")

# --- 5.1 Чтение перевода Боевой Рации (CfgCommunication) ---
f_comm = os.path.join(WORK_DIR, "07_Боевая_рация_CfgCommunication.xlsx")
communication_map = {}
if os.path.exists(f_comm):
    wb_comm = openpyxl.load_workbook(f_comm, data_only=True)
    ws_comm = wb_comm.active
    for r in range(2, ws_comm.max_row + 1):
        cid = str(ws_comm.cell(row=r, column=1).value or '').strip()
        ru_val = ws_comm.cell(row=r, column=8).value
        if cid and ru_val is not None:
            communication_map[cid] = str(ru_val).replace('\r\n', '\n')
    print(f"[+] Загружено {len(communication_map)} строк радиопереговоров из 07_Боевая_рация_CfgCommunication.xlsx")

# --- 6. Загрузка (при необходимости расшифровка) оригинального бандла и замена текстов ---
clean_dec_data, was_encrypted = load_bundle_bytes(bundle_path)
env = UnityPy.load(io.BytesIO(clean_dec_data))

for obj in env.objects:
    if obj.type.name == "TextAsset":
        data = obj.read()
        name = getattr(data, 'm_Name', getattr(data, 'name', ''))
        script = getattr(data, 'm_Script', getattr(data, 'script', ''))
        if isinstance(script, bytes):
            text_val = script.decode('utf-8', errors='ignore')
        else:
            text_val = str(script)

        # 6.1 Обновление CfgDialogue (Сюжетные диалоги)
        if name == "CfgDialogue" and dialogue_map:
            lines = text_val.splitlines()
            new_lines = lines[:3]
            d_count = 0
            for line in lines[3:]:
                if not line.strip():
                    new_lines.append(line)
                    continue
                parts = line.split('#')
                rid = parts[0]
                if rid in dialogue_map:
                    if len(parts) > 10:
                        parts[10] = dialogue_map[rid]
                        d_count += 1
                    line = "#".join(parts)
                new_lines.append(line)
            data.m_Script = "\n".join(new_lines)
            data.save()
            print(f"[+] Обновлен TextAsset: CfgDialogue ({d_count} строк диалогов)")

        # 6.2 Обновление CfgDialogueBubble (Боевые реплики и выборы)
        elif name == "CfgDialogueBubble" and bubble_map:
            lines = text_val.splitlines()
            new_lines = lines[:3]
            b_count = 0
            for line in lines[3:]:
                if not line.strip():
                    new_lines.append(line)
                    continue
                parts = line.split('#')
                rid = parts[0]
                if rid in bubble_map:
                    b_entry = bubble_map[rid]
                    if b_entry['content'] is not None and len(parts) > 10:
                        parts[10] = b_entry['content']
                    if b_entry['a'] is not None and len(parts) > 18:
                        parts[18] = b_entry['a']
                    if b_entry['b'] is not None and len(parts) > 23:
                        parts[23] = b_entry['b']
                    if b_entry['c'] is not None and len(parts) > 28:
                        parts[28] = b_entry['c']
                    if b_entry['d'] is not None and len(parts) > 33:
                        parts[33] = b_entry['d']
                    line = "#".join(parts)
                    b_count += 1
                new_lines.append(line)
            data.m_Script = "\n".join(new_lines)
            data.save()
            print(f"[+] Обновлен TextAsset: CfgDialogueBubble ({b_count} строк реплик)")

        # 6.3 Обновление CfgText (Интерфейс, предметы, спеллы, ачивки)
        elif name == "CfgText" and cfg_translations:
            lines = text_val.splitlines()
            new_lines = lines[:3]
            for line in lines[3:]:
                if not line.strip():
                    new_lines.append(line)
                    continue
                parts = line.split('#')
                row_id = parts[0]
                if row_id in cfg_translations:
                    if len(parts) > 2:
                        parts[2] = cfg_translations[row_id]
                    line = "#".join(parts)
                new_lines.append(line)
            data.m_Script = "\n".join(new_lines)
            data.save()
            print(f"[+] Обновлен TextAsset: CfgText")

        # 6.4 Обновление CfgComic
        elif name == "CfgComic" and comic_translations:
            lines = text_val.splitlines()
            new_lines = lines[:3]
            for line in lines[3:]:
                if not line.strip():
                    new_lines.append(line)
                    continue
                parts = line.split('#')
                cid = parts[0]
                if cid in comic_translations and len(parts) > 3:
                    parts[3] = comic_translations[cid]
                    line = "#".join(parts)
                new_lines.append(line)
            data.m_Script = "\n".join(new_lines)
            data.save()
            print(f"[+] Обновлен TextAsset: CfgComic")

        # 6.5 Обновление CfgMusicAppreciate
        elif name == "CfgMusicAppreciate" and music_translations:
            lines = text_val.splitlines()
            new_lines = lines[:3]
            for line in lines[3:]:
                if not line.strip():
                    new_lines.append(line)
                    continue
                parts = line.split('#')
                mid = parts[0]
                if mid in music_translations and len(parts) > 7:
                    parts[7] = music_translations[mid]
                    line = "#".join(parts)
                new_lines.append(line)
            data.m_Script = "\n".join(new_lines)
            data.save()
            print(f"[+] Обновлен TextAsset: CfgMusicAppreciate")

        # 6.5.1 Обновление CfgCommunication (Радиопереговоры Дайёсей и Нитори)
        elif name == "CfgCommunication" and communication_map:
            lines = text_val.splitlines()
            new_lines = lines[:3]
            c_count = 0
            for line in lines[3:]:
                if not line.strip():
                    new_lines.append(line)
                    continue
                parts = line.split('#')
                cid = parts[0]
                if cid in communication_map and len(parts) > 6:
                    parts[6] = communication_map[cid]
                    c_count += 1
                    line = "#".join(parts)
                new_lines.append(line)
            data.m_Script = "\n".join(new_lines)
            data.save()
            print(f"[+] Обновлен TextAsset: CfgCommunication ({c_count} строк радиопереговоров)")

        # 6.6 Обновление CfgFontMap (Привязка кириллических шрифтов к английскому слоту)
        elif name == "CfgFontMap":
            # Используем шрифт 1 (LiberationSans.ttf) для UI.Text (содержит полную кириллицу и правильные метрики высоты строк)
            # и 166/167 для TextMeshPro
            font_map_ru = """id#Desc#FontId#FontId#FontId
字体配置id#描述#中文字体#英文字体#日文字体
int#string#int#int#int
1#Text默认#1#1#111
2#MeshPro默认#16#166#166
3#MeshPro#1016#167#167
4#Text预设2#3#1#111
5#沐瑶随心手写体#2000#1#111
6#位图字体#3000#3000#3000
7#荆南麦圆体#4000#1#111
8#中文像素字体#7000#1#111
111#None#111#111#111
80#诅咒#80#80#111"""
            data.m_Script = font_map_ru
            data.save()
            print(f"[+] Обновлен TextAsset: CfgFontMap (LiberationSans для UI.Text + 166/167 для TextMeshPro)")

        # 6.7 Обновление CfgFontSetting (Корректировка межстрочного интервала)
        elif name == "CfgFontSetting":
            # В оригинале для профиля 4 (立绘界面描述框) lineSpacingScale = 1.2275, из-за чего 3-я строка описания
            # вылезала за границы текстового блока и обрезалась.
            # Устанавливаем lineSpacingScale = 0.85, чтобы строки ложились ровно на полоски блокнота
            # и все 3 строки полностью помещались без обрезки.
            lines = text_val.splitlines()
            new_lines = lines[:3]
            for line in lines[3:]:
                if not line.strip():
                    new_lines.append(line)
                    continue
                parts = line.split('#')
                sid = parts[0]
                if sid == "4" and len(parts) > 5:
                    parts[5] = "0.85"  # Описание предметов (блокнот, 3 строки)
                elif sid == "3" and len(parts) > 5:
                    parts[4] = "0.78"  # Описание заданий на планшете (размер шрифта: 78% вместо 100%)
                    parts[5] = "0.85"  # Межстрочный интервал (85% вместо 90%)
                elif sid == "2" and len(parts) > 5:
                    parts[5] = "0.95"
                elif sid == "8" and len(parts) > 5:
                    parts[5] = "0.88"
                elif sid == "9" and len(parts) > 5:
                    parts[5] = "0.95"
                new_lines.append("#".join(parts))
            data.m_Script = "\n".join(new_lines)
            data.save()
            print(f"[+] Обновлен TextAsset: CfgFontSetting (Скорректирован межстрочный интервал)")

# --- 7. Сохранение бандла (без шифрования для новой версии игры, с автосохранением формата) ---
saved_lz4 = env.file.save(packer="lz4")
out_bundle_bytes = save_bundle_bytes(saved_lz4, encrypt=was_encrypted)

bundle_filename = os.path.basename(bundle_path)
target_bundle = os.path.join(dist_bundle_dir, bundle_filename)
with open(target_bundle, 'wb') as f:
    f.write(out_bundle_bytes)
print(f"[+] Собран бандл ({'AES' if was_encrypted else 'UnityFS'}): {target_bundle} ({len(out_bundle_bytes)} байт)")

if not args.no_install:
    shutil.copy2(target_bundle, bundle_path)
    print(f"    -> Установлено в игру: {bundle_path}")

# --- 7.1 Сборка переведенных видео-катсцен ---
video_script = os.path.join(BASE_DIR, "build_patch_videos.py")
if os.path.exists(video_script):
    import subprocess
    cmd = [sys.executable, video_script]
    if args.no_install:
        cmd.append("--no-install")
    try:
        subprocess.run(cmd, check=True)
    except Exception as e:
        print(f"[!] Предупреждение при сборке видео: {e}")

# --- 8. Создание файла авто-установщика для игроков ---
bat_content = f"""@echo off
chcp 65001 > nul
echo ========================================================
echo   Установка русификатора для Touhou Hero of Ice Fairy
echo ========================================================
echo.

if not exist "{data_dir_name}" (
    echo [ОШИБКА] Поместите файлы русификатора в корневую папку с игрой!
    echo Там, где находится Touhou Hero of Ice Fairy.exe
    pause
    exit /b
)

echo Копирование файлов локализации...
xcopy /Y /S /E "{data_dir_name}" "{data_dir_name}\\" > nul

echo.
echo [УСПЕХ] Русификатор успешно установлен!
echo Запустите игру и в настройках выберите язык "English".
echo Приятной игры!
pause
"""

bat_path = os.path.join(DIST_DIR, "INSTALL_RUS.bat")
with open(bat_path, "w", encoding="utf-8") as f:
    f.write(bat_content)

print("\n" + "=" * 60)
print(f"Сборка завершена успешно!")
print(f"Готовая папка для раздачи игрокам:\n{DIST_DIR}")
if not args.no_install:
    print(f"\n[!] Изменения также АВТОМАТИЧЕСКИ ПРИМЕНЕНЫ в вашей игре для тестирования.")
print("=" * 60)
