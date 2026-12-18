import os
import sys
import io
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
import UnityPy
from bundle_utils import find_game_paths, find_config_bundle, load_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work")
EDIT_DIR = os.path.join(WORK_DIR, "edit")
os.makedirs(WORK_DIR, exist_ok=True)
os.makedirs(EDIT_DIR, exist_ok=True)

# Быстрый поиск бандла
streaming_dir, _ = find_game_paths(GAME_ROOT)
bundle_path = find_config_bundle(streaming_dir) if streaming_dir else None

if not bundle_path:
    print("[ОШИБКА] Не найден бандл конфигураций!")
    sys.exit(1)

print("=" * 60)
print("  Touhou Hero of Ice Fairy - Экспорт DLC диалогов")
print("=" * 60)
print(f"[+] Бандл: {bundle_path}")

dec_bundle, _ = load_bundle_bytes(bundle_path)
env = UnityPy.load(io.BytesIO(dec_bundle))

text_assets = {}
for obj in env.objects:
    if obj.type.name == "TextAsset":
        data = obj.read()
        name = getattr(data, 'm_Name', getattr(data, 'name', ''))
        script = getattr(data, 'm_Script', getattr(data, 'script', ''))
        if isinstance(script, bytes):
            s_val = script.decode('utf-8', errors='ignore')
        else:
            s_val = str(script)
        text_assets[name] = s_val

# Загружаем существующие ID из 01_Сюжетные_диалоги.xlsx
f_dialogue_01 = os.path.join(WORK_DIR, "01_Сюжетные_диалоги.xlsx")
existing_01_ids = set()
if os.path.exists(f_dialogue_01):
    wb_01 = openpyxl.load_workbook(f_dialogue_01, read_only=True, data_only=True)
    if "Dialogue" in wb_01.sheetnames:
        ws_01 = wb_01["Dialogue"]
        for row in ws_01.iter_rows(min_row=4, values_only=True):
            if row and row[0] is not None:
                val = row[0]
                if str(val).startswith('='):
                    c = row[2] if len(row) > 2 else None
                    d = row[3] if len(row) > 3 else None
                    j = row[4] if len(row) > 4 else None
                    if c is not None and d is not None and j is not None:
                        try: val = int(c) * 10000 + int(d) * 100 + int(j)
                        except: pass
                existing_01_ids.add(str(val).strip())
    wb_01.close()

# Загружаем существующие ID из 02_Боевые_реплики_и_выборы.xlsx
f_bubble_02 = os.path.join(WORK_DIR, "02_Боевые_реплики_и_выборы.xlsx")
existing_02_ids = set()
if os.path.exists(f_bubble_02):
    wb_02 = openpyxl.load_workbook(f_bubble_02, read_only=True, data_only=True)
    if "DialogueBubble" in wb_02.sheetnames:
        ws_02 = wb_02["DialogueBubble"]
        for row in ws_02.iter_rows(min_row=4, values_only=True):
            if row and row[0] is not None:
                existing_02_ids.add(str(row[0]).strip())
    wb_02.close()

# Проверяем, есть ли уже переводы в 05_Диалоги_DLC_Сюжетные.xlsx (чтобы не затереть!)
f_dlc_dialogue = os.path.join(WORK_DIR, "05_Диалоги_DLC_Сюжетные.xlsx")
saved_dlc_dialogue_translations = {}
if os.path.exists(f_dlc_dialogue):
    wb_prev = openpyxl.load_workbook(f_dlc_dialogue, data_only=True)
    if "Dialogue" in wb_prev.sheetnames:
        ws_prev = wb_prev["Dialogue"]
        for r in range(4, ws_prev.max_row + 1):
            rid = str(ws_prev.cell(row=r, column=1).value or '').strip()
            ru_val = ws_prev.cell(row=r, column=10).value
            if rid and ru_val is not None:
                saved_dlc_dialogue_translations[rid] = str(ru_val)

# Проверяем, есть ли уже переводы в 06_Реплики_и_выборы_DLC.xlsx
f_dlc_bubble = os.path.join(WORK_DIR, "06_Реплики_и_выборы_DLC.xlsx")
saved_dlc_bubble_translations = {}
if os.path.exists(f_dlc_bubble):
    wb_prev_b = openpyxl.load_workbook(f_dlc_bubble, data_only=True)
    if "DialogueBubble" in wb_prev_b.sheetnames:
        ws_prev_b = wb_prev_b["DialogueBubble"]
        for r in range(4, ws_prev_b.max_row + 1):
            rid = str(ws_prev_b.cell(row=r, column=1).value or '').strip()
            if rid:
                saved_dlc_bubble_translations[rid] = {
                    'content': ws_prev_b.cell(row=r, column=10).value,
                    'a': ws_prev_b.cell(row=r, column=18).value,
                    'b': ws_prev_b.cell(row=r, column=23).value,
                    'c': ws_prev_b.cell(row=r, column=28).value,
                    'd': ws_prev_b.cell(row=r, column=33).value,
                }

# Проверяем 07_Боевая_рация_CfgCommunication.xlsx
f_dlc_comm = os.path.join(WORK_DIR, "07_Боевая_рация_CfgCommunication.xlsx")
saved_comm_translations = {}
if os.path.exists(f_dlc_comm):
    wb_prev_c = openpyxl.load_workbook(f_dlc_comm, data_only=True)
    ws_prev_c = wb_prev_c.active
    for r in range(2, ws_prev_c.max_row + 1):
        cid = str(ws_prev_c.cell(row=r, column=1).value or '').strip()
        ru_val = ws_prev_c.cell(row=r, column=8).value
        if cid and ru_val is not None:
            saved_comm_translations[cid] = str(ru_val)

header_fill = PatternFill(start_color="2B5797", end_color="2B5797", fill_type="solid")
header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
ru_header_fill = PatternFill(start_color="107C41", end_color="107C41", fill_type="solid")
section_fill = PatternFill(start_color="404040", end_color="404040", fill_type="solid")
section_font = Font(name="Segoe UI", size=11, bold=True, color="FFD700")

# =========================================================================
# 1. Экспорт 05_Диалоги_DLC_Сюжетные.xlsx
# =========================================================================
print("\n[1/3] Формирование 05_Диалоги_DLC_Сюжетные.xlsx...")
raw_cfg_d = text_assets.get('CfgDialogue', '')
d_lines = raw_cfg_d.splitlines()

wb_d = openpyxl.Workbook()
ws_d = wb_d.active
ws_d.title = "Dialogue"

# Заголовки (строки 1-3)
headers_d_1 = ["id", "NextID", "Z", "D", "J", "StartEvnets", "EndEvents", "SpeakerIndex", "Content", "Content", "Content", "FrameName", "Name1", "Face1", "Pos1", "Att1", "Name2", "Face2", "Pos2", "Att2", "Name3", "Face3", "Pos3", "Att3", "SpeakSpeed"]
headers_d_2 = ["总ID", "下一句ID", "章", "段", "句", "开始事件", "结束事件", "说话者\n立绘ID", "对话内容(CN)", "Русский перевод диалогов", "对话内容(JA)", "对话框预制体\n名称", "1号立绘", "1号表情", "1号立绘坐标", "1号立绘基准位置0代表左中位置1是代表右侧", "2号立绘", "2号表情", "2号立绘坐标", "2号立绘基准位置0代表左中位置1是代表右侧", "3号立绘", "3号表情", "3号立绘坐标", "3号立绘基准位置0代表左中位置1是代表右侧", "文字出现速率"]
headers_d_3 = ["int", "int", "int", "int", "int", "string", "string", "int", "string", "string", "string", "string", "string", "string", "string", "string", "string", "string", "string", "string", "string", "string", "string", "string", "float"]

ws_d.append(headers_d_1)
ws_d.append(headers_d_2)
ws_d.append(headers_d_3)

# Стиль заголовков
for row_idx in [1, 2, 3]:
    for col_idx in range(1, len(headers_d_1) + 1):
        cell = ws_d.cell(row=row_idx, column=col_idx)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ws_d.cell(row=2, column=10).fill = ru_header_fill

# Разделы DLC для удобной навигации
CHAPTER_NAMES = {
    '7': "Глава 7: Великая Цитадель Хакурей (Красная Рейму Хакурей и Мариса)",
    '9': "Глава 9: Мир Снов (Дореми Свит и Синяя Рейму Хакурей)",
    '10': "Глава 10: DLC «Идол Розы» — Коиси Комейдзи (Встреча перед битвой)",
    '62': "Глава 62: DLC «Идол Розы» — Коиси Комейдзи (Диалог после концерта / Золотой билет)",
    '107': "Глава 107: Кроличий Поезд (Прибытие после Цитадели / Рейму)",
    '108': "Глава 108: Кроличий Поезд (События перед Миром Снов)",
    '110': "Глава 110: Кроличий Поезд (Воспоминания Сырно)",
    '120': "Глава 120: Кроличий Поезд (Побочная история / Видеоигра для кролика)",
    '7001': "Глава 7001: Реванш — Синяя Рейму Хакурей",
    '10001': "Глава 10001: Реванш — Коиси Комейдзи (DLC Идол Розы)",
    '10101': "Глава 10101: DLC «Бессмертный Феникс и Лунная Принцесса» — Фудзивара-но Моко",
    '10201': "Глава 10201: DLC «Бессмертный Феникс и Лунная Принцесса» — Кагуя Хорайсан",
    '10301': "Глава 10301: DLC «Бессмертный Феникс и Лунная Принцесса» — Битва Моко и Кагуи",
    '10401': "Глава 10401: DLC «Бессмертный Феникс и Лунная Принцесса» — Моко, Кагуя и Сырно",
    '10402': "Глава 10402: DLC «Бессмертный Феникс и Лунная Принцесса» — Финальная решимость Сырно",
    'None': "Глава 2024: DLC Рейсен Удонгеин Инаба (Посылка для героя / Новые битвы)"
}

current_chap = None
dlc_story_count = 0

for line in d_lines[3:]:
    if not line.strip():
        continue
    parts = line.split('#')
    rid = parts[0]
    
    # Пропускаем строки, которые уже есть в основном 01_Сюжетные_диалоги.xlsx
    if rid in existing_01_ids:
        continue
    
    chap = parts[2] if len(parts) > 2 else 'None'
    
    # Если глава сменилась, добавляем визуальный разделитель
    if chap != current_chap:
        current_chap = chap
        chap_title = CHAPTER_NAMES.get(chap, f"Глава {chap}")
        sep_row = [None] * len(headers_d_1)
        sep_row[1] = f">>> {chap_title} <<<"
        ws_d.append(sep_row)
        r_num = ws_d.max_row
        for c_idx in range(1, len(sep_row) + 1):
            c_cell = ws_d.cell(row=r_num, column=c_idx)
            c_cell.fill = section_fill
            c_cell.font = section_font
    
    # Извлечение данных в точном соответствии со столбцами 01_Сюжетные_диалоги.xlsx
    cn_text = parts[9] if len(parts) > 9 else ""
    en_text = parts[10] if len(parts) > 10 else ""
    ja_text = parts[11] if len(parts) > 11 else ""
    
    saved_val = saved_dlc_dialogue_translations.get(rid)
    if saved_val and saved_val != cn_text:
        ru_text = saved_val
    else:
        ru_text = en_text
        
    frame = parts[12] if len(parts) > 12 else ""
    portraits = parts[13:25] if len(parts) > 13 else []
    while len(portraits) < 12:
        portraits.append("")
    speed = parts[25] if len(parts) > 25 else ""

    row_data = [
        parts[0], parts[1], parts[2], parts[3], parts[4],
        parts[5], parts[6], parts[7],
        cn_text, ru_text, ja_text, frame
    ] + portraits + [speed]

    ws_d.append(row_data)
    dlc_story_count += 1

# Настройка ширины колонок и выравнивания
ws_d.column_dimensions['A'].width = 12
ws_d.column_dimensions['B'].width = 10
ws_d.column_dimensions['C'].width = 8
ws_d.column_dimensions['D'].width = 6
ws_d.column_dimensions['E'].width = 6
ws_d.column_dimensions['H'].width = 14
ws_d.column_dimensions['I'].width = 45
ws_d.column_dimensions['J'].width = 52
ws_d.column_dimensions['K'].width = 35
ws_d.column_dimensions['L'].width = 14
ws_d.column_dimensions['M'].width = 16
ws_d.column_dimensions['N'].width = 16
ws_d.column_dimensions['Q'].width = 16
ws_d.column_dimensions['R'].width = 16
ws_d.freeze_panes = "A4"

top_align = Alignment(wrap_text=True, vertical="top")
for r in range(4, ws_d.max_row + 1):
    for c in [9, 10, 11]:
        ws_d.cell(row=r, column=c).alignment = top_align

wb_d.save(f_dlc_dialogue)
print(f"[+] Успешно сохранен: 05_Диалоги_DLC_Сюжетные.xlsx ({dlc_story_count} строк диалогов)")


# =========================================================================
# 2. Экспорт 06_Реплики_и_выборы_DLC.xlsx
# =========================================================================
print("\n[2/3] Формирование 06_Реплики_и_выборы_DLC.xlsx...")
raw_cfg_b = text_assets.get('CfgDialogueBubble', '')
b_lines = raw_cfg_b.splitlines()

wb_b = openpyxl.Workbook()
ws_b = wb_b.active
ws_b.title = "DialogueBubble"

headers_b_1 = ["id", "NextID", "Z", "D", "J", "StartEvnets", "EndEvents", "SpeakerName", "Content", "Content", "Content", "FrameName", "TargetId", "FrameDir", "AContent", "AContent", "AContent", "ANext", "AEvent", "BContent", "BContent", "BContent", "BNext", "BEvent", "CContent", "CContent", "CContent", "CNext", "CEvent", "DContent", "DContent", "DContent", "DNext", "DEvent", "SpeakSpeed"]
headers_b_2 = ["总ID", "下一句ID", "章", "段", "句", "开始事件", "结束事件", "说话者姓名", "对话内容(CN)", "Русский перевод реплики", "对话内容(JA)", "对话框预制体\n名称", "说话者ID", "话框朝向", "选项A内容(CN)", "选项A内容(RU)", "选项A内容(JA)", "选项A下句ID", "选项A事件", "选项B内容(CN)", "选项B内容(RU)", "选项B内容(JA)", "选项B下句ID", "选项B事件", "选项C内容(CN)", "选项C内容(RU)", "选项C内容(JA)", "选项C下句ID", "选项C事件", "选项D内容(CN)", "选项D内容(RU)", "选项D内容(JA)", "选项D下句ID", "选项D事件", "文字出现速率"]
headers_b_3 = ["int", "int", "int", "int", "int", "string", "string", "string", "string", "string", "string", "string", "string", "int", "string", "string", "string", "int", "string", "string", "string", "string", "int", "string", "string", "string", "string", "int", "string", "string", "string", "string", "int", "string", "float"]

ws_b.append(headers_b_1)
ws_b.append(headers_b_2)
ws_b.append(headers_b_3)

for row_idx in [1, 2, 3]:
    for col_idx in range(1, len(headers_b_1) + 1):
        cell = ws_b.cell(row=row_idx, column=col_idx)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ws_b.cell(row=2, column=10).fill = ru_header_fill

BUBBLE_CHAPTER_NAMES = {
    '7': "Глава 7: Боевые реплики Цитадели Хакурей",
    '8': "Глава 8: Дополнительные реплики",
    '10': "Глава 10: Боевые реплики Коиси Комейдзи (DLC Rose Idol)",
    '11': "Глава 11: Боевые реплики и события Дореми / Сны",
    '61': "Глава 61: Реплики Сырно и газетного кролика",
    '62': "Глава 62: Реплики Коиси (DLC Rose Idol)",
    '70': "Глава 70: Сюжет DLC 2 — Моко и Кагуя (因幡帝 / спящая Сырно / кролики)",
    '71': "Глава 71: Сюжет DLC 2 — Вопросы Сырно кроликам",
    '72': "Глава 72: Сюжет DLC 2 — Вопросы Сырно кроликам",
    '73': "Глава 73: Сюжет DLC 2 — Подготовка к отправлению",
    '74': "Глава 74: Сюжет DLC 2 — Мысли Сырно по возвращении",
    '75': "Глава 75: Сюжет DLC 2 — Диалог Сырно и Моко",
    '101': "Глава 101: Дополнительные реплики Кроличьего Поезда",
    '107': "Глава 107: Реплики Теви после Цитадели",
    '108': "Глава 108: Реплики в Поезде перед Миром Снов",
    '109': "Глава 109: Реплики в Поезде (О Дайёсей)",
    '110': "Глава 110: Реплики в Поезде (Коиси, Сырно, Рейсен)",
    '111': "Глава 111: Реплики в Поезде (Открытие тайной двери)",
    '150': "Глава 150: Реплики Марисы и Рейму",
    '151': "Глава 151: Реплики Красной Рейму",
    '152': "Глава 152: Реплики Красной Рейму",
    '221': "Глава 221: Кролик-обжора (Chubby Rabbit / 肥宅兔子)",
    '222': "Глава 222: Кролик-уборщик (Janitor Rabbit / 勤劳兔子)",
    '223': "Глава 223: Кролик-хулиган (Slacker / 杂鱼兔子3)",
    '224': "Глава 224: Кролики-пассажиры (Rabbits 1 & 2)",
    '225': "Глава 225: Кролик-газетчик (Newsboy Rabbit)",
    '226': "Глава 226: Управляющий аркадой (Arcade Manager)",
    '7001': "Глава 7001: Реванш Рейму (Реплики)",
    '10001': "Глава 10001: Реванш Коиси (Реплики)",
    'None': "Глава None / 2024: Реплики управляющего банком и кроликов DLC"
}

current_b_chap = None
dlc_bubble_count = 0

for line in b_lines[3:]:
    if not line.strip():
        continue
    parts = line.split('#')
    rid = parts[0]
    
    if rid in existing_02_ids:
        continue
    
    chap = parts[2] if len(parts) > 2 else 'None'
    
    if chap != current_b_chap:
        current_b_chap = chap
        chap_title = BUBBLE_CHAPTER_NAMES.get(chap, f"Глава {chap}")
        sep_row = [None] * len(headers_b_1)
        sep_row[1] = f">>> {chap_title} <<<"
        ws_b.append(sep_row)
        r_num = ws_b.max_row
        for c_idx in range(1, len(sep_row) + 1):
            c_cell = ws_b.cell(row=r_num, column=c_idx)
            c_cell.fill = section_fill
            c_cell.font = section_font
    
    saved_entry = saved_dlc_bubble_translations.get(rid, {})

    def pick_txt(saved, cn_idx, en_idx):
        cn = parts[cn_idx] if len(parts) > cn_idx else ''
        en = parts[en_idx] if len(parts) > en_idx else ''
        if saved and str(saved) != cn:
            return str(saved)
        return en

    row_b_data = [
        parts[0] if len(parts) > 0 else '',
        parts[1] if len(parts) > 1 else '',
        parts[2] if len(parts) > 2 else '',
        parts[3] if len(parts) > 3 else '',
        parts[4] if len(parts) > 4 else '',
        parts[5] if len(parts) > 5 else '',
        parts[6] if len(parts) > 6 else '',
        parts[7] if len(parts) > 7 else '',
        parts[9] if len(parts) > 9 else '',
        pick_txt(saved_entry.get('content'), 9, 10),
        parts[11] if len(parts) > 11 else '',
        parts[12] if len(parts) > 12 else '',
        parts[13] if len(parts) > 13 else '',
        parts[14] if len(parts) > 14 else '',
        parts[17] if len(parts) > 17 else '',
        pick_txt(saved_entry.get('a'), 17, 18),
        parts[19] if len(parts) > 19 else '',
        parts[20] if len(parts) > 20 else '',
        parts[21] if len(parts) > 21 else '',
        parts[22] if len(parts) > 22 else '',
        pick_txt(saved_entry.get('b'), 22, 23),
        parts[24] if len(parts) > 24 else '',
        parts[25] if len(parts) > 25 else '',
        parts[26] if len(parts) > 26 else '',
        parts[27] if len(parts) > 27 else '',
        pick_txt(saved_entry.get('c'), 27, 28),
        parts[29] if len(parts) > 29 else '',
        parts[30] if len(parts) > 30 else '',
        parts[31] if len(parts) > 31 else '',
        parts[32] if len(parts) > 32 else '',
        pick_txt(saved_entry.get('d'), 32, 33),
        parts[34] if len(parts) > 34 else '',
        parts[35] if len(parts) > 35 else '',
        parts[36] if len(parts) > 36 else '',
        parts[37] if len(parts) > 37 else '',
    ]
    ws_b.append(row_b_data)
    dlc_bubble_count += 1

ws_b.column_dimensions['A'].width = 12
ws_b.column_dimensions['B'].width = 10
ws_b.column_dimensions['C'].width = 8
ws_b.column_dimensions['D'].width = 6
ws_b.column_dimensions['E'].width = 6
ws_b.column_dimensions['H'].width = 20
ws_b.column_dimensions['I'].width = 45
ws_b.column_dimensions['J'].width = 52
ws_b.column_dimensions['K'].width = 35
ws_b.column_dimensions['L'].width = 12
ws_b.freeze_panes = "A4"

for r in range(4, ws_b.max_row + 1):
    for c in [9, 10, 11, 17, 18, 19, 22, 23, 24]:
        ws_b.cell(row=r, column=c).alignment = top_align

wb_b.save(f_dlc_bubble)
print(f"[+] Успешно сохранен: 06_Реплики_и_выборы_DLC.xlsx ({dlc_bubble_count} строк реплик)")


# =========================================================================
# 3. Экспорт 07_Боевая_рация_CfgCommunication.xlsx
# =========================================================================
print("\n[3/3] Формирование 07_Боевая_рация_CfgCommunication.xlsx...")
raw_comm = text_assets.get('CfgCommunication', '')
c_lines = raw_comm.splitlines()

wb_c = openpyxl.Workbook()
ws_c = wb_c.active
ws_c.title = "CfgCommunication"

ws_c.append(["ID", "NextID", "Условие запуска", "Говорящий (Спрайт)", "Пауза (сек)", "Китайский оригинал", "Английский оригинал", "Русский перевод (Ваш текст)", "Японский"])

for cell in ws_c[1]:
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center", vertical="center")
ws_c.cell(row=1, column=8).fill = ru_header_fill

comm_count = 0
for line in c_lines[3:]:
    if not line.strip():
        continue
    parts = line.split('#')
    cid = parts[0]
    nid = parts[1] if len(parts) > 1 else ""
    cond = parts[2] if len(parts) > 2 else ""
    anim = parts[3] if len(parts) > 3 else ""
    wtime = parts[4] if len(parts) > 4 else ""
    cn = parts[5] if len(parts) > 5 else ""
    en = parts[6] if len(parts) > 6 else ""
    ja = parts[7] if len(parts) > 7 else ""
    
    ru = saved_comm_translations.get(cid, en)
    ws_c.append([cid, nid, cond, anim, wtime, cn, en, ru, ja])
    comm_count += 1

ws_c.column_dimensions['A'].width = 8
ws_c.column_dimensions['B'].width = 8
ws_c.column_dimensions['C'].width = 25
ws_c.column_dimensions['D'].width = 18
ws_c.column_dimensions['E'].width = 12
ws_c.column_dimensions['F'].width = 45
ws_c.column_dimensions['G'].width = 50
ws_c.column_dimensions['H'].width = 50
ws_c.column_dimensions['I'].width = 35
ws_c.freeze_panes = "A2"

for row in ws_c.iter_rows(min_row=2):
    for cell in row:
        cell.alignment = Alignment(wrap_text=True, vertical="top")

wb_c.save(f_dlc_comm)
print(f"[+] Успешно сохранен: 07_Боевая_рация_CfgCommunication.xlsx ({comm_count} строк радиопереговоров)")

print("\n" + "=" * 60)
print("Готово! Все недостающие диалоги DLC успешно извлечены:")
print(f"  1. {f_dlc_dialogue}")
print(f"  2. {f_dlc_bubble}")
print(f"  3. {f_dlc_comm}")
print("=" * 60)
