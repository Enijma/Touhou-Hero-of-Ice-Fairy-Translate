import openpyxl, sys

sys.stdout.reconfigure(encoding='utf-8')

excel_path = r'Translation_Work\04_Комиксы_и_Музыка.xlsx'
wb = openpyxl.load_workbook(excel_path, data_only=True)

md_out = r'Translation_Work\edit\04_Комиксы_и_Музыка.md'

with open(md_out, 'w', encoding='utf-8') as f:
    f.write("# Редактор: Комиксы и Музыка (04_Комиксы_и_Музыка.xlsx)\n\n")
    f.write("> **Инструкция для редактирования:**\n")
    f.write("> * Редактируйте русский перевод прямо в строках **`- **RU:** ...`**.\n")
    f.write("> * В комиксах знак `^` разделяет кадры комикса, а `@` разделяет строки внутри одного кадра.\n")
    f.write("> * Цифры в начале кадров комиксов (1, 2, 3, 4, 10 и т.д.) определяют цвет текста персонажа. Не удаляйте их!\n")
    f.write("> * Строки, которые в оригинале были чисто на китайском (ID 4, 5, 7, 8, 9, 10, 11, 12, 13, 14), оставлены на китайском.\n")
    f.write("> * Названия музыкальных треков оставлены на английском, как в оригинале.\n")
    f.write("> * Для импорта готового перевода обратно в Excel запустите: `python Translation_Toolkit/import_comic_music_editor.py`.\n\n")
    f.write("---\n\n")

    # 1. CfgComic
    f.write("## 🎨 Часть 1: Кадры манги и комиксов (CfgComic)\n\n")
    ws_c = wb['CfgComic']
    for r in range(2, ws_c.max_row + 1):
        cid = ws_c.cell(r, 1).value
        if cid is None or str(cid).strip() == "" or str(cid).strip().lower() == "none":
            continue
        cid_str = str(cid).strip()
        pref = ws_c.cell(r, 8).value or ""
        dur = ws_c.cell(r, 7).value or ""
        cn = ws_c.cell(r, 3).value or ""
        en = ws_c.cell(r, 4).value or ""
        ru = ws_c.cell(r, 5).value or ""

        f.write(f"### [COMIC] Строка {r} [ID {cid_str}] [{pref}] (Длит: {dur})\n")
        f.write(f"- **CN:** `{cn}`\n")
        f.write(f"- **EN:** `{en}`\n")
        f.write(f"- **RU:** {ru}\n\n")

    # 2. CfgMusicAppreciate
    f.write("---\n\n")
    f.write("## 🎵 Часть 2: Саундтрек и Музыка (CfgMusicAppreciate)\n\n")
    ws_m = wb['CfgMusicAppreciate']
    for r in range(2, ws_m.max_row + 1):
        mid = ws_m.cell(r, 1).value
        if mid is None or str(mid).strip() == "" or str(mid).strip().lower() == "none":
            continue
        mid_str = str(mid).strip()
        bgm = ws_m.cell(r, 2).value or ""
        mtype = ws_m.cell(r, 3).value or ""
        cn = ws_m.cell(r, 5).value or ""
        en = ws_m.cell(r, 6).value or ""
        ru = ws_m.cell(r, 7).value or ""

        f.write(f"### [MUSIC] Строка {r} [ID {mid_str}] [{bgm}] (Тип {mtype})\n")
        f.write(f"- **CN:** `{cn}`\n")
        f.write(f"- **EN:** `{en}`\n")
        f.write(f"- **RU:** {ru}\n\n")

print(f"[+] Сгенерирован чистый файл редактора: {md_out}")
