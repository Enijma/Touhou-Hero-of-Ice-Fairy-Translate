import openpyxl, re, os, subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')

md_path = r'Translation_Work/edit/Глава_01_Редактирование.md'
excel_path = r'Translation_Work/01_Сюжетные_диалоги.xlsx'

if not os.path.exists(md_path):
    # Fallback to done if already moved
    md_path = r'Translation_Work/edit/done/Глава_01_Редактирование.md'

with open(md_path, 'r', encoding='utf-8') as f:
    content = f.read()

pattern = re.compile(r'### Строка\s+(\d+)[^\n]*\n(?:- \*\*CN:\*\*[^\n]*\n)?(?:- \*\*EN:\*\*[^\n]*\n)?- \*\*RU:\*\*\s*(.*)', re.UNICODE)
matches = pattern.findall(content)

print(f"Найдено строк для импорта Главы 1: {len(matches)}")
if not matches:
    print("Ошибка: не удалось распарсить строки!")
    sys.exit(1)

wb = openpyxl.load_workbook(excel_path)
ws = wb['Dialogue']

updated_count = 0
for row_str, ru_text in matches:
    r = int(row_str)
    ru_text = ru_text.strip()
    ws.cell(r, 10).value = ru_text  # Столбец J (10)
    updated_count += 1

wb.save(excel_path)
print(f"Успешно обновлено {updated_count} строк в {excel_path}!")

# Запускаем сборку патча в бандл и установку в игру
res = subprocess.run([sys.executable, 'Translation_Toolkit/build_patch.py'], capture_output=True, text=True, encoding='utf-8')
print("Результат сборки патча:")
print(res.stdout)
if res.stderr:
    print("Ошибки:", res.stderr)
