import os
import sys
import openpyxl

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work")
EDIT_DIR = os.path.join(WORK_DIR, "edit")
os.makedirs(EDIT_DIR, exist_ok=True)

f_dlc_dialogue = os.path.join(WORK_DIR, "05_Диалоги_DLC_Сюжетные.xlsx")
if not os.path.exists(f_dlc_dialogue):
    print(f"[!] Файл не найден: {f_dlc_dialogue}")
    sys.exit(1)

wb = openpyxl.load_workbook(f_dlc_dialogue, data_only=True)
ws = wb['Dialogue']

# Группировка строк по главам
chapters_data = {}
current_chap = None

for r in range(4, ws.max_row + 1):
    val_a = ws.cell(row=r, column=1).value
    val_b = ws.cell(row=r, column=2).value
    
    if val_b and str(val_b).startswith(">>>"):
        # Это заголовок секции
        current_chap = str(val_b).replace(">>>", "").replace("<<<", "").strip()
        continue
        
    if not val_a:
        continue
        
    chap_code = str(ws.cell(row=r, column=3).value or 'None')
    row_entry = {
        'row': r,
        'id': str(val_a),
        'chap': chap_code,
        'speaker_idx': ws.cell(row=r, column=8).value,
        'cn': str(ws.cell(row=r, column=9).value or ''),
        'en': str(ws.cell(row=r, column=10).value or ''),
        'ja': str(ws.cell(row=r, column=11).value or ''),
        'frame': str(ws.cell(row=r, column=12).value or ''),
        'name1': str(ws.cell(row=r, column=13).value or ''),
        'name2': str(ws.cell(row=r, column=17).value or ''),
    }
    
    # Определим имя говорящего
    sp_name = "Сырно"
    if row_entry['speaker_idx'] == 2 or row_entry['speaker_idx'] == '2':
        sp_name = row_entry['name2'] if row_entry['name2'] and row_entry['name2'] != 'None' else "Собеседник"
    elif row_entry['speaker_idx'] == 1 or row_entry['speaker_idx'] == '1':
        sp_name = row_entry['name1'] if row_entry['name1'] and row_entry['name1'] != 'None' else "Сырно"
    
    # Очистим технические суффиксы для читаемости
    for suffix in ['常规', '战败', '迎战', '开战', '兜帽', '反']:
        sp_name = sp_name.replace(suffix, '')
    if not sp_name or sp_name == 'None':
        sp_name = "Персонаж"
    row_entry['speaker'] = sp_name

    chapters_data.setdefault(chap_code, []).append(row_entry)

# Описание и файлы для каждой главы
CHAP_CONFIGS = [
    {
        'chaps': ['10'],
        'filename': 'DLC_Глава_10_Коиси_Перед_боем.md',
        'title': 'DLC «Идол Розы» (Rose Idol): Глава 10 — Коиси Комейдзи (Перед боем)'
    },
    {
        'chaps': ['62'],
        'filename': 'DLC_Глава_62_Коиси_Встреча_после_концерта.md',
        'title': 'DLC «Идол Розы» (Rose Idol): Глава 62 — Коиси Комейдзи (После концерта / Золотой билет)'
    },
    {
        'chaps': ['10001'],
        'filename': 'DLC_Глава_10001_Коиси_Реванш.md',
        'title': 'DLC «Идол Розы» (Rose Idol): Глава 10001 — Реванш с Коиси Комейдзи'
    },
    {
        'chaps': ['10101'],
        'filename': 'DLC_Глава_10101_Моко.md',
        'title': 'DLC «Бессмертный Феникс и Лунная Принцесса»: Глава 10101 — Фудзивара-но Моко'
    },
    {
        'chaps': ['10201'],
        'filename': 'DLC_Глава_10201_Кагуя.md',
        'title': 'DLC «Бессмертный Феникс и Лунная Принцесса»: Глава 10201 — Кагуя Хорайсан'
    },
    {
        'chaps': ['10301'],
        'filename': 'DLC_Глава_10301_Моко_и_Кагуя_Битва.md',
        'title': 'DLC «Бессмертный Феникс и Лунная Принцесса»: Глава 10301 — Битва Моко и Кагуи'
    },
    {
        'chaps': ['10401', '10402'],
        'filename': 'DLC_Глава_10401_Моко_Кагуя_Сырно_Финал.md',
        'title': 'DLC «Бессмертный Феникс и Лунная Принцесса»: Главы 10401–10402 — Финал истории'
    },
    {
        'chaps': ['7'],
        'filename': 'DLC_Глава_07_Цитадель_Рейму.md',
        'title': 'Сюжет Цитадели: Глава 7 — Красная Рейму Хакурей и Мариса'
    },
    {
        'chaps': ['9'],
        'filename': 'DLC_Глава_09_Мир_Снов_Дореми.md',
        'title': 'Сюжет Мира Снов: Глава 9 — Дореми Свит и Синяя Рейму'
    },
    {
        'chaps': ['7001'],
        'filename': 'DLC_Глава_7001_Реванш_Рейму.md',
        'title': 'Реванш: Глава 7001 — Синяя Рейму Хакурей'
    },
    {
        'chaps': ['107', '108', '110', '120'],
        'filename': 'DLC_Поезд_107_108_110_120.md',
        'title': 'Кроличий Поезд: Главы 107, 108, 110, 120 (Сюжетные события)'
    },
    {
        'chaps': ['None'],
        'filename': 'DLC_Рейсен_Удонгеин.md',
        'title': 'DLC: Сюжет Рейсен Удонгеин Инаба (Посылка для героя / Новые битвы)'
    }
]

created_files = []
for cfg in CHAP_CONFIGS:
    lines = []
    lines.append(f"# {cfg['title']}")
    lines.append("")
    lines.append("> **Инструкция для редактирования:**")
    lines.append("> * Редактируйте русский перевод прямо в полях **`- **RU:** ...`**.")
    lines.append("> * Знак `^` разделяет первую и вторую строку в диалоговом окне (~55–60 символов на строку).")
    lines.append("> * Обязательно сохраняйте теги пауз `【对话暂停，...】`, анимаций и звуков `【...】`.")
    lines.append("> * Для импорта готового перевода запустите: `python Translation_Toolkit/import_dlc_editor.py`.")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    total_in_file = 0
    for ch in cfg['chaps']:
        entries = chapters_data.get(ch, [])
        if not entries:
            continue
        lines.append(f"## 🎬 Раздел: Глава {ch} ({len(entries)} реплик)")
        lines.append("")
        for e in entries:
            lines.append(f"### Строка {e['row']} [ID {e['id']}] [{e['speaker']}]")
            lines.append(f"- **CN:** `{e['cn']}`")
            lines.append(f"- **EN:** `{e['en']}`")
            lines.append(f"- **RU:** {e['en']}")
            lines.append("")
            total_in_file += 1
            
    out_path = os.path.join(EDIT_DIR, cfg['filename'])
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))
    created_files.append((cfg['filename'], total_in_file))

# Также экспортируем CfgCommunication в отдельный Markdown файл
comm_path = os.path.join(WORK_DIR, "07_Боевая_рация_CfgCommunication.xlsx")
if os.path.exists(comm_path):
    wb_c = openpyxl.load_workbook(comm_path, data_only=True)
    ws_c = wb_c.active
    comm_lines = []
    comm_lines.append("# Радиопереговоры Дайёсей и Нитори в бою (CfgCommunication)")
    comm_lines.append("")
    comm_lines.append("> Реплики, произносимые через рацию во время погони на поезде и битв с боссами.")
    comm_lines.append("")
    comm_lines.append("---")
    comm_lines.append("")
    c_count = 0
    for r in range(2, ws_c.max_row + 1):
        cid = ws_c.cell(row=r, column=1).value
        speaker = ws_c.cell(row=r, column=4).value
        cn = ws_c.cell(row=r, column=6).value
        en = ws_c.cell(row=r, column=7).value
        sp_title = "Дайёсей" if "DD" in str(speaker) else ("Нитори" if "河童" in str(speaker) else str(speaker))
        comm_lines.append(f"### Строка {r} [ID {cid}] [{sp_title}]")
        comm_lines.append(f"- **CN:** `{cn}`")
        comm_lines.append(f"- **EN:** `{en}`")
        comm_lines.append(f"- **RU:** {en}")
        comm_lines.append("")
        c_count += 1
    comm_md_path = os.path.join(EDIT_DIR, "DLC_Боевая_рация_Дайёсей_Нитори.md")
    with open(comm_md_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(comm_lines))
    created_files.append(("DLC_Боевая_рация_Дайёсей_Нитори.md", c_count))

print("Созданы Markdown файлы для удобного редактирования:")
for fname, cnt in created_files:
    print(f"  + {fname:50} ({cnt} строк)")
