import os, sys, re, openpyxl

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work")
MD_PATH = os.path.join(WORK_DIR, "edit", "04_Комиксы_и_Музыка.md")
EXCEL_PATH = os.path.join(WORK_DIR, "04_Комиксы_и_Музыка.xlsx")

if not os.path.exists(MD_PATH):
    print(f"[-] Файл не найден: {MD_PATH}")
    sys.exit(1)

print(f"[*] Чтение файла редактора: {MD_PATH}")
with open(MD_PATH, 'r', encoding='utf-8') as f:
    lines = f.readlines()

comic_ru = {}
music_ru = {}

current_type = None
current_id = None

for line in lines:
    line_clean = line.strip()
    
    # Check header
    # Example: ### [COMIC] Строка 2 [ID 1] [漫画页2] (Длит: 3,5.5)
    # Example: ### [MUSIC] Строка 2 [ID 1] [晴天BGM] (Тип 0)
    m_head = re.match(r"^###\s*\[(COMIC|MUSIC)\]\s*Строка\s*\d+\s*\[ID\s*([^\]]+)\]", line_clean)
    if m_head:
        current_type = m_head.group(1)
        current_id = m_head.group(2).strip()
        continue
    
    if current_type and current_id and line_clean.startswith("- **RU:**"):
        ru_val = line_clean[len("- **RU:**"):].strip()
        if ru_val.startswith("`") and ru_val.endswith("`") and len(ru_val) >= 2:
            ru_val = ru_val[1:-1]
        
        if current_type == "COMIC":
            comic_ru[current_id] = ru_val
        elif current_type == "MUSIC":
            music_ru[current_id] = ru_val
        
        current_type = None
        current_id = None

print(f"[+] Распарсено из MD: {len(comic_ru)} комиксов, {len(music_ru)} названий музыки")

wb = openpyxl.load_workbook(EXCEL_PATH)
c_count = 0
if "CfgComic" in wb.sheetnames:
    ws_c = wb["CfgComic"]
    for r in range(2, ws_c.max_row + 1):
        cid_val = ws_c.cell(r, 1).value
        if cid_val is not None:
            cid = str(cid_val).strip()
            if cid in comic_ru:
                ws_c.cell(r, 5).value = comic_ru[cid]
                c_count += 1

m_count = 0
if "CfgMusicAppreciate" in wb.sheetnames:
    ws_m = wb["CfgMusicAppreciate"]
    for r in range(2, ws_m.max_row + 1):
        mid_val = ws_m.cell(r, 1).value
        if mid_val is not None:
            mid = str(mid_val).strip()
            if mid in music_ru:
                ws_m.cell(r, 7).value = music_ru[mid]
                m_count += 1

wb.save(EXCEL_PATH)
print(f"[+] Успешно импортировано в {EXCEL_PATH}: {c_count} комиксов, {m_count} названий музыки")
