import os
import re
import sys
import argparse
import openpyxl

sys.stdout.reconfigure(encoding='utf-8')

parser = argparse.ArgumentParser(description="Импорт отредактированных боевых реплик и выборов из MD в Excel (файлы 02 и 06)")
parser.add_argument("--file", type=str, default="all", help="Имя конкретного md файла или all для проверки всех файлов 02_* и DLC_Реплики_*")
args = parser.parse_args()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work")
EDIT_DIR = os.path.join(WORK_DIR, "edit")
DONE_DIR = os.path.join(EDIT_DIR, "done")

f_02 = os.path.join(WORK_DIR, "02_Боевые_реплики_и_выборы.xlsx")
f_06 = os.path.join(WORK_DIR, "06_Реплики_и_выборы_DLC.xlsx")

wb_02 = openpyxl.load_workbook(f_02) if os.path.exists(f_02) else None
ws_02 = wb_02["DialogueBubble"] if wb_02 else None

wb_06 = openpyxl.load_workbook(f_06) if os.path.exists(f_06) else None
ws_06 = wb_06["DialogueBubble"] if wb_06 else None

# Создаем индексы ID -> row
id_to_row_02 = {}
if ws_02:
    for r in range(4, ws_02.max_row + 1):
        rid = ws_02.cell(r, 1).value
        if rid:
            id_to_row_02[str(rid).strip()] = r

id_to_row_06 = {}
if ws_06:
    for r in range(4, ws_06.max_row + 1):
        rid = ws_06.cell(r, 1).value
        if rid:
            id_to_row_06[str(rid).strip()] = r

# Парсер Markdown блоков
entry_re = re.compile(
    r'### Строка\s+(\d+)(?:\s+\[ID\s+([^\]]+)\])?[^\n]*\n'
    r'(?:- \*\*CN:\*\*[^\n]*\n)?'
    r'(?:- \*\*EN:\*\*[^\n]*\n)?'
    r'- \*\*RU:\*\*\s*(.*?)(?=\n### Строка|\n## |\Z)',
    re.DOTALL
)

opt_re = re.compile(
    r'- \*\*Вариант ([A-D]):\*\*\n'
    r'(?:\s+- \*\*CN:\*\*[^\n]*\n)?'
    r'(?:\s+- \*\*EN:\*\*[^\n]*\n)?'
    r'\s+- \*\*RU:\*\*\s*(.*)',
    re.UNICODE
)

OPT_COLS = {
    'A': 16,
    'B': 21,
    'C': 26,
    'D': 31
}

md_files = []
if args.file != 'all':
    target_f = args.file if args.file.endswith('.md') else f"{args.file}.md"
    p1 = os.path.join(EDIT_DIR, target_f)
    p2 = os.path.join(DONE_DIR, target_f)
    if os.path.exists(p1):
        md_files.append(p1)
    elif os.path.exists(p2):
        md_files.append(p2)
    else:
        md_files.append(p1)
else:
    # Ищем файлы как в edit/, так и в edit/done/
    seen_names = set()
    for d in [EDIT_DIR, DONE_DIR]:
        if os.path.exists(d):
            for f in sorted(os.listdir(d)):
                if (f.startswith("02_") or f.startswith("DLC_Реплики_")) and f.endswith(".md"):
                    if f not in seen_names:
                        seen_names.add(f)
                        md_files.append(os.path.join(d, f))

total_02_updated = 0
total_06_updated = 0
total_02_opts = 0
total_06_opts = 0

print("=" * 65)
print("  Touhou Hero of Ice Fairy - Импорт боевых реплик и выборов из MD")
print("=" * 65)

for fpath in sorted(md_files):
    if not os.path.exists(fpath):
        print(f"[!] Файл не найден: {fpath}")
        continue
        
    fname = os.path.basename(fpath)
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read().replace('\r\n', '\n')
        
    is_02 = fname.startswith("02_")
    is_06 = fname.startswith("DLC_Реплики_")
    target_ws = ws_02 if is_02 else (ws_06 if is_06 else None)
    id_map = id_to_row_02 if is_02 else id_to_row_06
    
    if not target_ws:
        continue
        
    file_main_updated = 0
    file_opt_updated = 0
    for match in entry_re.finditer(content):
        row_str = match.group(1)
        id_str = match.group(2)
        body = match.group(3)
        
        # Определяем целевую строку в Excel
        target_r = None
        if id_str and id_str.strip() in id_map:
            target_r = id_map[id_str.strip()]
        elif row_str.isdigit():
            target_r = int(row_str)
            
        if not target_r or target_r > target_ws.max_row:
            continue
            
        # RU текст реплики (до начала блока опций выбора)
        lines_before_opts = []
        for bline in body.splitlines():
            if bline.strip().startswith("- **Вариант"):
                break
            lines_before_opts.append(bline)
        main_ru = "\n".join(lines_before_opts).strip()
        
        if main_ru:
            target_ws.cell(target_r, 10).value = main_ru
            file_main_updated += 1
            if is_02:
                total_02_updated += 1
            else:
                total_06_updated += 1
                
        # Проверяем опции выбора (A, B, C, D)
        for opt_match in opt_re.finditer(body):
            opt_letter = opt_match.group(1)
            opt_ru = opt_match.group(2).strip()
            col = OPT_COLS.get(opt_letter)
            if col and opt_ru:
                target_ws.cell(target_r, col).value = opt_ru
                file_opt_updated += 1
                if is_02:
                    total_02_opts += 1
                else:
                    total_06_opts += 1
                    
    print(f"[+] {fname:52} : {file_main_updated} реплик, {file_opt_updated} выборов")

if (total_02_updated > 0 or total_02_opts > 0) and wb_02:
    wb_02.save(f_02)
    print(f"[OK] Сохранено в {os.path.basename(f_02)}: {total_02_updated} реплик, {total_02_opts} выборов")

if (total_06_updated > 0 or total_06_opts > 0) and wb_06:
    wb_06.save(f_06)
    print(f"[OK] Сохранено в {os.path.basename(f_06)}: {total_06_updated} реплик, {total_06_opts} выборов")

print("\nГотово!")
