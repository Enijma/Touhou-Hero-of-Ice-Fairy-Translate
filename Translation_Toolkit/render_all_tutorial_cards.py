import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work", "05_Обучающие_карточки_PNG")
EN_DIR = os.path.join(WORK_DIR, "EN")
RU_DIR = os.path.join(WORK_DIR, "РУССКИЙ_ПЕРЕВОД")

os.makedirs(RU_DIR, exist_ok=True)

# Colors
BG_COLOR = (49, 49, 49, 255)
WHITE = (255, 255, 255, 255)
YELLOW = (214, 200, 140, 255)
PINK = (235, 140, 160, 255)

# Fonts
FONT_TITLE = ImageFont.truetype("C:/Windows/Fonts/Action Man Cyr.ttf", 120)
FONT_TITLE_SMALL = ImageFont.truetype("C:/Windows/Fonts/Action Man Cyr.ttf", 100)
FONT_CTRL = ImageFont.truetype("C:/Windows/Fonts/calibrib.ttf", 44)
FONT_DESC = ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", 46)
FONT_DESC_SMALL = ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", 42)
FONT_HUD = ImageFont.truetype("C:/Windows/Fonts/calibrib.ttf", 46)

def clear_standard_areas(draw: ImageDraw.ImageDraw, clear_title=True, clear_desc=True, max_desc_x=2460):
    if clear_title:
        # Title area above white dividing line
        draw.rectangle([40, 1080, 2460, 1308], fill=BG_COLOR)
    if clear_desc:
        # Description area below white dividing line
        draw.rectangle([40, 1322, max_desc_x, 1850], fill=BG_COLOR)

def draw_title(draw: ImageDraw.ImageDraw, text: str, x=85, y=1145, font=FONT_TITLE, color=WHITE):
    draw.text((x, y), text, font=font, fill=color)

def draw_desc_lines(draw: ImageDraw.ImageDraw, lines: list, start_x=85, start_y=1380, line_spacing=85, font=FONT_DESC, color=YELLOW):
    for i, line in enumerate(lines):
        draw.text((start_x, start_y + i * line_spacing), line, font=font, fill=color)

def draw_controls(draw: ImageDraw.ImageDraw, rows: list, col_label_x=85, col_dash_x=430, col_key_x=500, font=FONT_CTRL, color=WHITE):
    """
    rows: list of tuples (label, y, key)
    """
    for label, y, key in rows:
        if label:
            draw.text((col_label_x, y), label, font=font, fill=color)
            draw.text((col_dash_x, y), "-", font=font, fill=color)
        draw.text((col_key_x, y), key, font=font, fill=color)

def process_card(name: str):
    src_path = os.path.join(EN_DIR, name)
    out_path = os.path.join(RU_DIR, name)
    
    if not os.path.exists(src_path):
        print(f"[ПРОПУСК] Исходный файл не найден: {src_path}")
        return
        
    img = Image.open(src_path).copy()
    draw = ImageDraw.Draw(img)
    
    # -------------------------------------------------------------
    # 1. DLC2购买提示.png
    # -------------------------------------------------------------
    if name == "DLC2购买提示.png":
        clear_standard_areas(draw)
        draw_title(draw, "Вышло DLC 2!", x=85, y=1145)
        lines = [
            "Ледяная Героиня отправилась на поиски Легендарного сокровища,",
            "но неожиданно оказалась втянута в восстание лунных кроликов...",
            "DLC 2 включает новых персонажей, новые битвы и новые предметы!"
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1375, line_spacing=90)

    # -------------------------------------------------------------
    # 2. 教程_HUD介绍.png (HUD Overview)
    # -------------------------------------------------------------
    elif name == "教程_HUD介绍.png":
        # Keep screenshot and white line intact, only clear below y=1322
        clear_standard_areas(draw, clear_title=False, clear_desc=True)
        # 3 columns of 3 rows
        y_rows = [1380, 1490, 1600]
        # Col 1
        draw.text((160, y_rows[0]), "① Снежинки ОЗ (HP)", font=FONT_HUD, fill=WHITE)
        draw.text((160, y_rows[1]), "② Выносливость", font=FONT_HUD, fill=WHITE)
        draw.text((160, y_rows[2]), "③ Уровень Храбрости", font=FONT_HUD, fill=WHITE)
        # Col 2
        draw.text((960, y_rows[0]), "④ Спелл-карты", font=FONT_HUD, fill=WHITE)
        draw.text((960, y_rows[1]), "⑤ ОЗ Босса", font=FONT_HUD, fill=WHITE)
        draw.text((960, y_rows[2]), "⑥ Фаза боя", font=FONT_HUD, fill=WHITE)
        # Col 3
        draw.text((1700, y_rows[0]), "⑦ Название этапа", font=FONT_HUD, fill=WHITE)
        draw.text((1700, y_rows[1]), "⑧ Предметы", font=FONT_HUD, fill=WHITE)
        draw.text((1700, y_rows[2]), "⑨ Бака", font=FONT_HUD, fill=WHITE)

    # -------------------------------------------------------------
    # 3. 教程_临时测试结语.png (Denouement)
    # -------------------------------------------------------------
    elif name == "教程_临时测试结语.png":
        clear_standard_areas(draw)
        draw_title(draw, "Эпилог", x=85, y=1145)
        lines = [
            "Спасибо за игру!",
            "Вы дошли до конца основного сюжета игры.",
            "Приключения Сырно продолжатся — следите за новыми обновлениями!"
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1375, line_spacing=90)

    # -------------------------------------------------------------
    # 4. 教程_兔子列车.png (Bunny Train)
    # -------------------------------------------------------------
    elif name == "教程_兔子列车.png":
        clear_standard_areas(draw)
        draw_title(draw, "Кроличий Поезд", x=85, y=1145)
        lines = [
            "Кроличий Поезд — безопасное место для отдыха.",
            "После каждой тяжёлой битвы героиня возвращается в поезд.",
            "Здесь можно свободно пользоваться всеми удобствами."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1375, line_spacing=90)

    # -------------------------------------------------------------
    # 5. 教程_冰雪飞行1.png (Snow Flight - Ground) - Already pilot-approved
    # -------------------------------------------------------------
    elif name == "教程_冰雪飞行1.png":
        clear_standard_areas(draw)
        draw_title(draw, "Ледяной Полёт", x=85, y=1145)
        y_rows = [1370, 1475, 1580]
        controls = [
            ("МЫШЬ", y_rows[0], "W + ПКМ (ЗАЖАТЬ)"),
            ("КЛАВИАТУРА", y_rows[1], "W + SHIFT (ЗАЖАТЬ)"),
            ("ГЕЙМПАД", y_rows[2], "↑ + RT (ЗАЖАТЬ)")
        ]
        draw_controls(draw, controls)
        draw.text((1200, y_rows[0]), "Герой неуязвим во время полёта", font=FONT_DESC, fill=YELLOW)
        draw.text((1200, y_rows[1]), "Полёт непрерывно тратит выносливость", font=FONT_DESC, fill=YELLOW)
        draw.text((1200, y_rows[2]), "Свободное управление направлением полёта", font=FONT_DESC, fill=YELLOW)

    # -------------------------------------------------------------
    # 6. 教程_冰雪飞行2.png (Snow Flight - Air Dash)
    # -------------------------------------------------------------
    elif name == "教程_冰雪飞行2.png":
        clear_standard_areas(draw)
        draw_title(draw, "Ледяной Полёт", x=85, y=1145)
        # Line 1 with highlighted "Рывка"
        y1 = 1400
        part1 = "Герой может взлететь, нажав кнопку "
        part_hl = "Рывка"
        part2 = " в воздухе"
        
        draw.text((85, y1), part1, font=FONT_DESC, fill=YELLOW)
        bbox1 = FONT_DESC.getbbox(part1)
        w1 = bbox1[2] - bbox1[0]
        
        draw.text((85 + w1, y1), part_hl, font=FONT_DESC, fill=PINK)
        bbox_hl = FONT_DESC.getbbox(part_hl)
        w_hl = bbox_hl[2] - bbox_hl[0]
        
        draw.text((85 + w1 + w_hl, y1), part2, font=FONT_DESC, fill=YELLOW)
        
        # Line 2
        y2 = 1515
        draw.text((85, y2), "Чтобы снова взлететь, герой должен сначала коснуться земли", font=FONT_DESC, fill=YELLOW)

    # -------------------------------------------------------------
    # 7. 教程_冲刺.png (Dash)
    # -------------------------------------------------------------
    elif name == "教程_冲刺.png":
        clear_standard_areas(draw)
        draw_title(draw, "Рывок", x=85, y=1145)
        y_rows = [1370, 1475, 1580]
        controls = [
            ("МЫШЬ", y_rows[0], "ПКМ (РЕКОМЕНДУЕТСЯ)"),
            ("КЛАВИАТУРА", y_rows[1], "SHIFT"),
            ("ГЕЙМПАД", y_rows[2], "RT")
        ]
        draw_controls(draw, controls, col_label_x=85, col_dash_x=430, col_key_x=500)
        draw.text((1200, y_rows[0]), "Рывок расходует выносливость", font=FONT_DESC, fill=YELLOW)
        draw.text((1200, y_rows[1]), "Герой неуязвим во время рывка", font=FONT_DESC, fill=YELLOW)
        draw.text((1200, y_rows[2]), "Зажмите кнопку для более длинного рывка", font=FONT_DESC, fill=YELLOW)

    # -------------------------------------------------------------
    # 8. 教程_切换符卡.png (Switch Spell Cards)
    # -------------------------------------------------------------
    elif name == "教程_切换符卡.png":
        clear_standard_areas(draw)
        draw_title(draw, "Смена Спелл-карт", x=85, y=1145)
        y_rows_ctrl = [1410, 1530]
        controls = [
            ("КЛАВИАТУРА", y_rows_ctrl[0], "Q"),
            ("ГЕЙМПАД", y_rows_ctrl[1], "LB")
        ]
        draw_controls(draw, controls, col_label_x=85, col_dash_x=430, col_key_x=500)
        
        y_rows_desc = [1370, 1475, 1580]
        draw.text((1200, y_rows_desc[0]), "Можно брать с собой до трёх спелл-карт", font=FONT_DESC, fill=YELLOW)
        draw.text((1200, y_rows_desc[1]), "Расход ресурсов зависит от спелл-карты", font=FONT_DESC, fill=YELLOW)
        draw.text((1200, y_rows_desc[2]), "Общее время перезарядки для всех карт", font=FONT_DESC, fill=YELLOW)

    # -------------------------------------------------------------
    # 9. 教程_前情提要A.png (Recap A)
    # -------------------------------------------------------------
    elif name == "教程_前情提要A.png":
        clear_standard_areas(draw)
        draw_title(draw, "Краткое Содержание", x=85, y=1145)
        lines = [
            "Победив великую тэнгу Аю Шамеймару,",
            "наша героиня и её друзья попали в неуправляемый вихрь,",
            "который забросил их на вершину Цитадели Хакурей."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1375, line_spacing=90)

    # -------------------------------------------------------------
    # 10. 教程_前情提要B.png (Recap B)
    # -------------------------------------------------------------
    elif name == "教程_前情提要B.png":
        clear_standard_areas(draw)
        draw_title(draw, "Краткое Содержание", x=85, y=1145)
        lines = [
            "Когда героиня пришла в себя после жёсткой посадки поезда,",
            "она вышла наружу и, к своему удивлению,",
            "увидела прямо перед собой Алтарь Хакурей."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1375, line_spacing=90)

    # -------------------------------------------------------------
    # 11. 教程_勇气等级.png (Courage Level)
    # -------------------------------------------------------------
    elif name == "教程_勇气等级.png":
        clear_standard_areas(draw)
        draw_title(draw, "Уровень Храбрости", x=85, y=1145)
        lines = [
            "Герой получает Храбрость при каждом попадании по врагу.",
            "Накопив достаточно Храбрости, вы повысите Уровень Храбрости.",
            "Чем выше Уровень Храбрости, тем больше урона наносит герой."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1375, line_spacing=90)

    # -------------------------------------------------------------
    # 12. 教程_吧台.png (Bar)
    # -------------------------------------------------------------
    elif name == "教程_吧台.png":
        clear_standard_areas(draw)
        draw_title(draw, "Барная Стойка", x=85, y=1145)
        lines = [
            "Рейсен поможет героине подготовить снаряжение.",
            "У барной стойки можно свободно менять свою боевую сборку."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1400, line_spacing=95)

    # -------------------------------------------------------------
    # 13. 教程_图鉴.png (Catalogue)
    # -------------------------------------------------------------
    elif name == "教程_图鉴.png":
        clear_standard_areas(draw)
        draw_title(draw, "Справочник", x=85, y=1145)
        draw.text((85, 1365), "Герой может просматривать данные об игре в Справочнике:", font=FONT_DESC, fill=YELLOW)
        # 2 columns of 2 rows
        r1_y = 1475
        r2_y = 1585
        draw.text((85, r1_y), "1. [Предметы] — Снаряжение и карты", font=FONT_DESC_SMALL, fill=YELLOW)
        draw.text((85, r2_y), "3. [Данные игрока] — Статистика игры", font=FONT_DESC_SMALL, fill=YELLOW)
        draw.text((1250, r1_y), "2. [Персонажи] — Арт и биографии", font=FONT_DESC_SMALL, fill=YELLOW)
        draw.text((1250, r2_y), "4. [Этапы] — Прогресс уровней", font=FONT_DESC_SMALL, fill=YELLOW)

    # -------------------------------------------------------------
    # 14. 教程_地图仪.png (Navigation Terminal)
    # -------------------------------------------------------------
    elif name == "教程_地图仪.png":
        clear_standard_areas(draw)
        draw_title(draw, "Навигатор", x=85, y=1145)
        lines = [
            "Навигатор находится в кабине машиниста Кроличьего Поезда.",
            "С его помощью герой может выбрать следующий пункт назначения."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1400, line_spacing=95)

    # -------------------------------------------------------------
    # 15. 教程_射击.png (Shoot)
    # -------------------------------------------------------------
    elif name == "教程_射击.png":
        clear_standard_areas(draw)
        draw_title(draw, "Стрельба", x=85, y=1145)
        y_rows = [1420, 1530]
        controls = [
            ("МЫШЬ", y_rows[0], "ЛКМ (ЗАЖАТЬ)"),
            ("ГЕЙМПАД", y_rows[1], "ПРАВЫЙ СТИК")
        ]
        draw_controls(draw, controls, col_label_x=85, col_dash_x=430, col_key_x=500)
        draw.text((1200, 1475), "Стреляйте в Босса, чтобы снизить его ОЗ", font=FONT_DESC, fill=YELLOW)

    # -------------------------------------------------------------
    # 16. 教程_帮助模式A.png (Assist Mode A)
    # -------------------------------------------------------------
    elif name == "教程_帮助模式A.png":
        clear_standard_areas(draw)
        draw_title(draw, "Режим Помощи", x=85, y=1145)
        lines = [
            "В Режиме помощи герой обретает невероятную силу.",
            "Сила Режима помощи возрастает с каждым поражением героя."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1400, line_spacing=95)

    # -------------------------------------------------------------
    # 17. 教程_帮助模式B.png (Assist Mode B)
    # -------------------------------------------------------------
    elif name == "教程_帮助模式B.png":
        clear_standard_areas(draw)
        draw_title(draw, "Режим Помощи", x=85, y=1145)
        lines = [
            "Включение Режима помощи влияет на оценку за прохождение этапа.",
            "Оценку можно исправить, пройдя этап без Режима помощи."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1400, line_spacing=95)

    # -------------------------------------------------------------
    # 18. 教程_帮助模式C.png (Assist Mode C)
    # -------------------------------------------------------------
    elif name == "教程_帮助模式C.png":
        clear_standard_areas(draw)
        draw_title(draw, "Режим Помощи", x=85, y=1145)
        lines = [
            "Режим помощи можно включить или выключить",
            "в главном меню на экране выбора файла сохранения,",
            "а также в меню паузы во время игры."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1375, line_spacing=90)

    # -------------------------------------------------------------
    # 19. 教程_床.png (Bed)
    # -------------------------------------------------------------
    elif name == "教程_床.png":
        clear_standard_areas(draw)
        draw_title(draw, "Кровать", x=85, y=1145)
        lines = [
            "Теперь герой может отдохнуть на кровати, чтобы",
            "снова бросить вызов Дореми Свит, повелительнице снов."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1400, line_spacing=95)

    # -------------------------------------------------------------
    # 20. 教程_战斗配置界面介绍.png (Loadout)
    # -------------------------------------------------------------
    elif name == "教程_战斗配置界面介绍.png":
        clear_standard_areas(draw)
        draw_title(draw, "Боевая Сборка", x=85, y=1145)
        lines = [
            "Герой может свободно экипировать спелл-карты и предметы.",
            "Но можно взять только один атакующий предмет.",
            "Суммарная стоимость предметов не может превышать лимит."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1375, line_spacing=90)

    # -------------------------------------------------------------
    # 21. 教程_挑战关卡A.png (Challenge Stages A)
    # -------------------------------------------------------------
    elif name == "教程_挑战关卡A.png":
        # Notice user instruction: DO NOT TOUCH UPPER HALF (e.g. Fresh Clothes)
        # Only clear below y=1080 on the dark grey area!
        clear_standard_areas(draw)
        draw_title(draw, "Испытания", x=85, y=1145)
        lines = [
            "Открылись более сложные уровни-испытания.",
            "Герой может перейти к ним через навигатор."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1400, line_spacing=95)

    # -------------------------------------------------------------
    # 22. 教程_挑战关卡B.png (Challenge Stages B)
    # -------------------------------------------------------------
    elif name == "教程_挑战关卡B.png":
        clear_standard_areas(draw)
        draw_title(draw, "Испытания", x=85, y=1145)
        lines = [
            "Побеждённые боссы возвращаются сильнее, чем когда-либо.",
            "Боссы используют новые атаки, и битвы будут намного сложнее.",
            "(В испытаниях совершенно новый сюжет, отличный от основной игры)"
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1375, line_spacing=90)

    # -------------------------------------------------------------
    # 23. 教程_涂鸦墙.png (Doodle Board)
    # -------------------------------------------------------------
    elif name == "教程_涂鸦墙.png":
        clear_standard_areas(draw)
        draw_title(draw, "Доска Воспоминаний", x=85, y=1145)
        lines = [
            "Побеждённые боссы будут нарисованы на доске воспоминаний.",
            "Чем больше боссов повержено, тем полнее становится рисунок."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1400, line_spacing=95)

    # -------------------------------------------------------------
    # 24. 教程_留声机.png (Phonograph)
    # -------------------------------------------------------------
    elif name == "教程_留声机.png":
        clear_standard_areas(draw)
        draw_title(draw, "Патефон", x=85, y=1145)
        lines = [
            "Герой может слушать музыку игры у патефона.",
            "Новые треки открываются по мере прохождения сюжета."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1400, line_spacing=95)

    # -------------------------------------------------------------
    # 25. 教程_移动.png (Move & Jump)
    # -------------------------------------------------------------
    elif name == "教程_移动.png":
        clear_standard_areas(draw)
        # Left Title & Controls
        draw_title(draw, "Перемещение", x=200, y=1145)
        y_rows = [1410, 1530]
        controls_left = [
            ("КЛАВИАТУРА", y_rows[0], "WASD"),
            ("ГЕЙМПАД", y_rows[1], "ЛЕВЫЙ СТИК")
        ]
        draw_controls(draw, controls_left, col_label_x=85, col_dash_x=430, col_key_x=500)
        
        # Right Title & Controls
        draw_title(draw, "Прыжок", x=1550, y=1145)
        controls_right = [
            ("КЛАВИАТУРА", y_rows[0], "ПРОБЕЛ"),
            ("ГЕЙМПАД", y_rows[1], "LT")
        ]
        draw_controls(draw, controls_right, col_label_x=1350, col_dash_x=1680, col_key_x=1750)
        draw.text((1350, 1630), "Удерживайте прыжок в воздухе для парения", font=FONT_DESC, fill=YELLOW)

    # -------------------------------------------------------------
    # 26. 教程_练习模式.png (Practice Mode)
    # -------------------------------------------------------------
    elif name == "教程_练习模式.png":
        clear_standard_areas(draw)
        draw_title(draw, "Режим Тренировки", x=85, y=1145)
        lines = [
            "Герой может тренировать любые фазы побеждённых боссов.",
            "Нажмите на имя босса, чтобы открыть список боссов.",
            "Нажмите кнопку испытаний для переключения режима босса."
        ]
        draw_desc_lines(draw, lines, start_x=85, start_y=1375, line_spacing=90)

    # -------------------------------------------------------------
    # 27. 教程_释放符卡.png (Using Spell Card)
    # -------------------------------------------------------------
    elif name == "教程_释放符卡.png":
        # Clear title area
        draw.rectangle([40, 1080, 2460, 1308], fill=BG_COLOR)
        # Clear text area cleanly around crystals and READY badge
        draw.rectangle([40, 1322, 2040, 1520], fill=BG_COLOR)
        draw.rectangle([40, 1520, 2160, 1850], fill=BG_COLOR)
        draw_title(draw, "Активация Спелл-карт", x=85, y=1145)
        y_rows_ctrl = [1365, 1445, 1555, 1635]
        controls = [
            ("КЛАВИАТУРА", y_rows_ctrl[0], "Q (ЛЕВАЯ СПЕЛЛ-КАРТА)"),
            ("", y_rows_ctrl[1], "E (ПРАВАЯ СПЕЛЛ-КАРТА)"),
            ("ГЕЙМПАД", y_rows_ctrl[2], "LB (ЛЕВАЯ СПЕЛЛ-КАРТА)"),
            ("", y_rows_ctrl[3], "RB (ПРАВАЯ СПЕЛЛ-КАРТА)")
        ]
        draw_controls(draw, controls, col_label_x=85, col_dash_x=430, col_key_x=500)
        
        y_rows_desc = [1370, 1450, 1590]
        draw.text((1240, y_rows_desc[0]), "Уровень Храбрости тратится", font=FONT_DESC, fill=YELLOW)
        draw.text((1240, y_rows_desc[1]), "на активацию спелл-карт", font=FONT_DESC, fill=YELLOW)
        draw.text((1240, y_rows_desc[2]), "Надпись READY, когда готова", font=FONT_DESC, fill=YELLOW)

    img.save(out_path)
    print(f"[OK] Готово: {name}")

def main():
    print("=" * 65)
    print("  Генерация русских обучающих карточек (все 27 штук)")
    print("=" * 65)
    
    files = sorted([f for f in os.listdir(EN_DIR) if f.lower().endswith(".png")])
    for f in files:
        process_card(f)
        
    print("\nВсе карточки успешно сгенерированы в РУССКИЙ_ПЕРЕВОД/!")

if __name__ == "__main__":
    main()
