import openpyxl, re, os, subprocess, sys, argparse

sys.stdout.reconfigure(encoding='utf-8')

parser = argparse.ArgumentParser(description="Импорт отредактированных диалогов поезда из MD в Excel")
parser.add_argument("--chapter", type=str, default="all", help="Номер главы (101, 102, 103, 104, 105, 106 или all)")
args = parser.parse_args()

excel_path = 'Translation_Work/01_Сюжетные_диалоги.xlsx'

chapters = ['101', '102', '103', '104', '105', '106'] if args.chapter == 'all' else [args.chapter]

wb = openpyxl.load_workbook(excel_path)
ws = wb.active

pattern = re.compile(r'### Строка\s+(\d+)[^\n]*\n(?:- \*\*CN:\*\*[^\n]*\n)?(?:- \*\*EN:\*\*[^\n]*\n)?- \*\*RU:\*\*\s*(.*)', re.UNICODE)

total_updated = 0
for ch in chapters:
    md_path = f'Translation_Work/Поезд_{ch}_Редактирование.md'
    if not os.path.exists(md_path):
        print(f"[!] Файл не найден: {md_path}")
        continue
    
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    matches = pattern.findall(content)
    print(f"[+] Глава {ch}: распарсено {len(matches)} строк из {md_path}")
    
    for row_str, ru_text in matches:
        r = int(row_str)
        ws.cell(r, 10).value = ru_text.strip()
        total_updated += 1

wb.save(excel_path)
print(f"[OK] Всего обновлено {total_updated} строк в {excel_path}!")

# Запускаем сборку патча в бандл
res = subprocess.run([sys.executable, 'Translation_Toolkit/build_patch.py'], capture_output=True, text=True, encoding='utf-8')
print("Результат сборки патча:")
print(res.stdout)
if res.stderr:
    print("Ошибки:", res.stderr)
