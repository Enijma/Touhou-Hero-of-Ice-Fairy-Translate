import openpyxl
import re
import os
import subprocess
import sys
import argparse

sys.stdout.reconfigure(encoding='utf-8')

parser = argparse.ArgumentParser(description="Импорт отредактированных DLC диалогов из MD в Excel и сборка патча")
parser.add_argument("--file", type=str, default="all", help="Имя конкретного md файла или all для проверки всех DLC файлов")
args = parser.parse_args()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work")
EDIT_DIR = os.path.join(WORK_DIR, "edit")

f_dlc_dialogue = os.path.join(WORK_DIR, "05_Диалоги_DLC_Сюжетные.xlsx")
f_dlc_comm = os.path.join(WORK_DIR, "07_Боевая_рация_CfgCommunication.xlsx")

wb_d = None
ws_d = None
if os.path.exists(f_dlc_dialogue):
    wb_d = openpyxl.load_workbook(f_dlc_dialogue)
    if "Dialogue" in wb_d.sheetnames:
        ws_d = wb_d['Dialogue']

wb_c = None
ws_c = None
if os.path.exists(f_dlc_comm):
    wb_c = openpyxl.load_workbook(f_dlc_comm)
    ws_c = wb_c.active

# Создаем индекс ID -> row для 05_Диалоги_DLC_Сюжетные.xlsx
id_to_row_d = {}
if ws_d:
    for r in range(4, ws_d.max_row + 1):
        rid = ws_d.cell(row=r, column=1).value
        if rid:
            id_to_row_d[str(rid).strip()] = r

# Создаем индекс ID -> row для 07_Боевая_рация
id_to_row_c = {}
if ws_c:
    for r in range(2, ws_c.max_row + 1):
        cid = ws_c.cell(row=r, column=1).value
        if cid:
            id_to_row_c[str(cid).strip()] = r

pattern = re.compile(
    r'### Строка\s+(\d+)\s+\[ID\s+([^\]]+)\][^\n]*\n(?:- \*\*CN:\*\*[^\n]*\n)?(?:- \*\*EN:\*\*[^\n]*\n)?- \*\*RU:\*\*\s*(.*)',
    re.UNICODE
)

DONE_DIR = os.path.join(EDIT_DIR, "done")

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
    seen_names = set()
    for d in [EDIT_DIR, DONE_DIR]:
        if os.path.exists(d):
            for f in sorted(os.listdir(d)):
                if f.startswith("DLC_") and f.endswith(".md"):
                    if f not in seen_names:
                        seen_names.add(f)
                        md_files.append(os.path.join(d, f))

total_d_updated = 0
total_c_updated = 0

print("=" * 60)
print("  Touhou Hero of Ice Fairy - Импорт DLC диалогов из MD")
print("=" * 60)

for fpath in md_files:
    if not os.path.exists(fpath):
        print(f"[!] Файл не найден: {fpath}")
        continue
        
    fname = os.path.basename(fpath)
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read().replace('\r\n', '\n')
        
    matches = pattern.findall(content)
    if not matches:
        continue
        
    is_comm = "рация" in fname.lower()
    file_updated = 0
    
    for row_str, id_str, ru_text in matches:
        ru_val = ru_text.strip()
        rid = id_str.strip()
        
        if is_comm and ws_c:
            target_r = id_to_row_c.get(rid)
            if not target_r and row_str.isdigit():
                target_r = int(row_str)
            if target_r:
                ws_c.cell(target_r, 8).value = ru_val
                file_updated += 1
                total_c_updated += 1
        elif ws_d:
            target_r = id_to_row_d.get(rid)
            if not target_r and row_str.isdigit():
                target_r = int(row_str)
            if target_r:
                ws_d.cell(target_r, 10).value = ru_val
                file_updated += 1
                total_d_updated += 1
                
    print(f"[+] {fname:50} : обновлено {file_updated} строк")

if total_d_updated > 0 and wb_d:
    wb_d.save(f_dlc_dialogue)
    print(f"[OK] Сохранено {total_d_updated} строк в {f_dlc_dialogue}")

if total_c_updated > 0 and wb_c:
    wb_c.save(f_dlc_comm)
    print(f"[OK] Сохранено {total_c_updated} строк в {f_dlc_comm}")

if total_d_updated == 0 and total_c_updated == 0:
    print("[-] Не найдено изменений для импорта.")

print("\n[+] Запуск сборки патча...")
res = subprocess.run([sys.executable, os.path.join(BASE_DIR, 'build_patch.py')], capture_output=True, text=True, encoding='utf-8')
print(res.stdout)
if res.stderr:
    print("[!] Предупреждения/Ошибки сборщика:\n", res.stderr)
