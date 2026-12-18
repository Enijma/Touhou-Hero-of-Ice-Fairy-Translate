import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))

DIR_07 = os.path.join(GAME_ROOT, "Translation_Work", "07_Окна_механик_DLC_PNG")
DIR_08 = os.path.join(GAME_ROOT, "Translation_Work", "08_Обучающие_карточки_Ракета_PNG")
DIR_09 = os.path.join(GAME_ROOT, "Translation_Work", "09_Остальные_картинки_PNG")

for d in [DIR_07, DIR_08, DIR_09]:
    os.makedirs(os.path.join(d, "РУССКИЙ_ПЕРЕВОД"), exist_ok=True)

# Colors
BG_COLOR = (49, 49, 49, 255)
WHITE = (255, 255, 255, 255)
YELLOW = (255, 239, 165, 255)
CYAN = (156, 231, 247, 255)
PINK = (235, 140, 160, 255)
PURPLE = (253, 162, 222, 255)
GREEN = (156, 247, 181, 255)
ORANGE = (247, 186, 160, 255)

# Fonts
FONT_TITLE = ImageFont.truetype("C:/Windows/Fonts/Action Man Cyr.ttf", 115)
FONT_TITLE_CTRL = ImageFont.truetype("C:/Windows/Fonts/Action Man Cyr.ttf", 95)
FONT_CTRL = ImageFont.truetype("C:/Windows/Fonts/calibrib.ttf", 46)
FONT_CTRL_LABEL = ImageFont.truetype("C:/Windows/Fonts/calibrib.ttf", 42)
FONT_DESC = ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", 45)
FONT_HUD = ImageFont.truetype("C:/Windows/Fonts/calibrib.ttf", 48)
FONT_COIN = ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", 38)
FONT_SCROLL = ImageFont.truetype("C:/Windows/Fonts/Action Man Cyr.ttf", 75)

def clear_standard_areas(draw: ImageDraw.ImageDraw, clear_title=True, clear_desc=True, max_desc_x=2460):
    if clear_title:
        draw.rectangle([40, 1080, 2460, 1308], fill=BG_COLOR)
    if clear_desc:
        draw.rectangle([40, 1322, max_desc_x, 1850], fill=BG_COLOR)

def clear_control_card_areas(draw: ImageDraw.ImageDraw):
    # For control cards where white line is at y=1182
    draw.rectangle([40, 980, 2460, 1178], fill=BG_COLOR)
    draw.rectangle([40, 1188, 2460, 1850], fill=BG_COLOR)

def draw_title(draw: ImageDraw.ImageDraw, text: str, x=85, y=1145, font=FONT_TITLE, color=WHITE):
    draw.text((x, y), text, font=font, fill=color)

def draw_desc_lines(draw: ImageDraw.ImageDraw, lines: list, start_x=85, start_y=1380, line_spacing=85, font=FONT_DESC, color=YELLOW):
    for i, line in enumerate(lines):
        draw.text((start_x, start_y + i * line_spacing), line, font=font, fill=color)

def draw_desc_segments(draw: ImageDraw.ImageDraw, lines_of_segments: list, start_x=85, start_y=1380, line_spacing=90, font=FONT_DESC):
    for i, seg_list in enumerate(lines_of_segments):
        cur_x = start_x
        y = start_y + i * line_spacing
        for text, color in seg_list:
            draw.text((cur_x, y), text, font=font, fill=color)
            cur_x += draw.textlength(text, font=font)

# ==============================================================================
# 1. КАРТОЧКИ РАКЕТЫ КАППЫ (08)
# ==============================================================================
def render_rocket_card(name: str):
    src = os.path.join(DIR_08, "EN", name)
    dst = os.path.join(DIR_08, "РУССКИЙ_ПЕРЕВОД", name)
    if not os.path.exists(src): return
    img = Image.open(src).copy()
    draw = ImageDraw.Draw(img)

    if name == "小火箭教程1 游戏目标.png":
        clear_standard_areas(draw)
        draw_title(draw, "Цель игры")
        draw_desc_segments(draw, [
            [("Чтобы отыскать «Абсолютный огурец», скрытый в центре Млечного Пути,", YELLOW)],
            [("вам, величайшему исследователю капп, предстоит прыгать по планетам", YELLOW)],
            [("на своей ракете и исследовать галактику, пока не кончится ", YELLOW), ("топливо", GREEN), (".", YELLOW)]
        ], start_x=85, start_y=1380, line_spacing=90)

    elif name == "小火箭教程2 HUD.png":
        clear_standard_areas(draw, clear_title=False, clear_desc=True)
        draw.text((160, 1400), "① Панель инфо", font=FONT_HUD, fill=WHITE)
        draw.text((880, 1400), "② Ракета", font=FONT_HUD, fill=WHITE)
        draw.text((1600, 1400), "③ Планета", font=FONT_HUD, fill=WHITE)
        draw.text((160, 1540), "④ Препятствие", font=FONT_HUD, fill=WHITE)
        draw.text((880, 1540), "⑤ Пройденная дистанция", font=FONT_HUD, fill=WHITE)

    elif name == "小火箭教程3 HUD.png":
        clear_standard_areas(draw, clear_title=False, clear_desc=True)
        draw.text((160, 1400), "① Шкала топлива", font=FONT_HUD, fill=WHITE)
        draw.text((880, 1400), "② Шкала азота", font=FONT_HUD, fill=WHITE)
        draw.text((1600, 1400), "③ Множитель очков", font=FONT_HUD, fill=WHITE)
        draw.text((160, 1540), "④ Прогресс множителя", font=FONT_HUD, fill=WHITE)
        draw.text((880, 1540), "⑤ Текущие очки", font=FONT_HUD, fill=WHITE)

    elif name == "小火箭教程4 基础操作.png":
        clear_control_card_areas(draw)
        draw.text((85, 1025), "Запуск", font=FONT_TITLE_CTRL, fill=WHITE)
        draw.text((1350, 1025), "Смена курса", font=FONT_TITLE_CTRL, fill=WHITE)
        # Controls Left
        draw.text((85, 1245), "КЛАВИАТУРА", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1245), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1245), "Пробел,  ЛКМ", font=FONT_CTRL, fill=WHITE)
        draw.text((85, 1345), "ГЕЙМПАД", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1345), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1345), "A,  RT", font=FONT_CTRL, fill=WHITE)
        # Controls Right
        draw.text((1350, 1245), "КЛАВИАТУРА", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((1685, 1245), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((1745, 1245), "S,  ПКМ", font=FONT_CTRL, fill=WHITE)
        draw.text((1350, 1345), "ГЕЙМПАД", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((1685, 1345), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((1745, 1345), "↓,  LT", font=FONT_CTRL, fill=WHITE)
        # Desc
        draw_desc_segments(draw, [
            [("Полёт непрерывно расходует ", YELLOW), ("топливо", GREEN), (".", YELLOW)],
            [("Ракета движется в направлении своего носа.", YELLOW)]
        ], start_x=85, start_y=1480, line_spacing=85)

    elif name == "小火箭教程5 蓄力.png":
        clear_control_card_areas(draw)
        draw.text((85, 1025), "Зарядка", font=FONT_TITLE_CTRL, fill=WHITE)
        draw.text((85, 1245), "КЛАВИАТУРА", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1245), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1245), "Пробел (УДЕРЖ.),  ЛКМ (УДЕРЖ.)", font=FONT_CTRL, fill=WHITE)
        draw.text((85, 1345), "ГЕЙМПАД", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1345), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1345), "A (УДЕРЖ.),  RT (УДЕРЖ.)", font=FONT_CTRL, fill=WHITE)
        draw_desc_segments(draw, [
            [("Снижает скорость вращения ракеты вокруг планеты для точного прицела.", YELLOW)],
            [("Зарядка расходует ", YELLOW), ("азот", CYAN), (". Если ", YELLOW), ("азот", CYAN), (" иссякнет, будет тратиться ", YELLOW), ("топливо", GREEN), (".", YELLOW)]
        ], start_x=85, start_y=1480, line_spacing=85)

    elif name == "小火箭教程6 蓄力取消.png":
        clear_control_card_areas(draw)
        draw.text((85, 1025), "Отмена зарядки", font=FONT_TITLE_CTRL, fill=WHITE)
        draw.text((85, 1245), "КЛАВИАТУРА", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1245), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1245), "S,  ПКМ", font=FONT_CTRL, fill=WHITE)
        draw.text((85, 1345), "ГЕЙМПАД", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1345), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1345), "B,  LT", font=FONT_CTRL, fill=WHITE)
        draw_desc_segments(draw, [
            [("Прерывает зарядку и возвращает обычную скорость вращения по орбите.", YELLOW)]
        ], start_x=85, start_y=1480, line_spacing=85)

    elif name == "小火箭教程7 调整航向.png":
        clear_control_card_areas(draw)
        draw.text((85, 1025), "Подруливание", font=FONT_TITLE_CTRL, fill=WHITE)
        draw.text((85, 1245), "КЛАВИАТУРА", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1245), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1245), "A / D (УДЕРЖ.),  ЛКМ / ПКМ (УДЕРЖ.)", font=FONT_CTRL, fill=WHITE)
        draw.text((85, 1345), "ГЕЙМПАД", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1345), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1345), "← / → (УДЕРЖ.)", font=FONT_CTRL, fill=WHITE)
        draw_desc_segments(draw, [
            [("Во время полёта ракета может наклоняться влево или вправо.", YELLOW)],
            [("Подруливание тратит ", YELLOW), ("азот", CYAN), (". Если ", YELLOW), ("азот", CYAN), (" иссякнет, будет тратиться ", YELLOW), ("топливо", GREEN), (".", YELLOW)]
        ], start_x=85, start_y=1480, line_spacing=85)

    elif name == "小火箭教程8 加速与减速.png":
        clear_control_card_areas(draw)
        draw.text((85, 1025), "Разгон и торможение", font=FONT_TITLE_CTRL, fill=WHITE)
        draw.text((85, 1245), "КЛАВИАТУРА", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1245), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1245), "W / S (УДЕРЖ.)", font=FONT_CTRL, fill=WHITE)
        draw.text((85, 1345), "ГЕЙМПАД", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1345), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1345), "↑ / ↓ (УДЕРЖ.)", font=FONT_CTRL, fill=WHITE)
        draw_desc_segments(draw, [
            [("В полёте ракета может ускоряться или замедляться.", YELLOW)],
            [("Разгон и торможение расходуют ", YELLOW), ("азот", CYAN), (". Когда ", YELLOW), ("азот", CYAN), (" закончится, тратится ", YELLOW), ("топливо", GREEN), (".", YELLOW)]
        ], start_x=85, start_y=1480, line_spacing=85)

    elif name == "小火箭教程9 探测.png":
        clear_control_card_areas(draw)
        draw.text((85, 1025), "Сканирование", font=FONT_TITLE_CTRL, fill=WHITE)
        draw.text((85, 1245), "КЛАВИАТУРА", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1245), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1245), "W (УДЕРЖ.)", font=FONT_CTRL, fill=WHITE)
        draw.text((85, 1345), "ГЕЙМПАД", font=FONT_CTRL_LABEL, fill=WHITE)
        draw.text((420, 1345), "-", font=FONT_CTRL, fill=WHITE)
        draw.text((480, 1345), "↑ (УДЕРЖ.)", font=FONT_CTRL, fill=WHITE)
        draw_desc_segments(draw, [
            [("Находясь на орбите планеты, ракета может осмотреть пространство впереди.", YELLOW)]
        ], start_x=85, start_y=1480, line_spacing=85)

    elif name == "小火箭教程10 科技.png":
        clear_standard_areas(draw)
        draw_title(draw, "Технологии")
        draw_desc_segments(draw, [
            [("Космический центр капп награждает вас золотом за дальность полёта.", YELLOW)],
            [("Золото можно потратить на открытие и улучшение технологий ракеты.", YELLOW)],
            [("Каждая исследованная технология даёт уникальные преимущества.", YELLOW)]
        ], start_x=85, start_y=1380, line_spacing=90)

    elif name == "小火箭教程11 虫洞.png":
        clear_control_card_areas(draw)
        draw.text((85, 1025), "Фаза наград", font=FONT_TITLE, fill=WHITE)
        draw_desc_segments(draw, [
            [("Червоточина ведёт в подпространство с бесчисленными энерго-планетами.", YELLOW)],
            [("Уничтожайте энерго-планеты, чтобы поглотить их подпространственную энергию.", YELLOW)],
            [("Оранжевые", ORANGE), (" планеты содержат больше энергии, чем ", YELLOW), ("фиолетовые", PURPLE), (" планеты.", YELLOW)]
        ], start_x=85, start_y=1260, line_spacing=115)

    img.save(dst)
    print(f"[РАКЕТА] Успешно сгенерирован: {name}")

# ==============================================================================
# 2. КАРТОЧКИ ОКНА МЕХАНИК DLC И РЕЖИМА ГЕРОЯ (07)
# ==============================================================================
def render_dlc_card(name: str):
    src = os.path.join(DIR_07, "EN", name)
    dst = os.path.join(DIR_07, "РУССКИЙ_ПЕРЕВОД", name)
    if not os.path.exists(src): return
    img = Image.open(src).copy()
    draw = ImageDraw.Draw(img)

    if name == "恋恋购买提示_en.png":
        clear_standard_areas(draw)
        draw_title(draw, 'Вышло DLC "Rose Idol"!', font=FONT_TITLE_CTRL)
        draw_desc_segments(draw, [
            [("Ледяная Героиня неожиданно получает золотой билет,", YELLOW)],
            [("даже не подозревая, что это начало опасного приключения...", YELLOW)],
            [("DLC включает ", YELLOW), ("новых персонажей", GREEN), (", ", YELLOW), ("новые битвы", PINK), (", ", YELLOW), ("новые предметы", CYAN), ("!", YELLOW)]
        ])

    elif name == "提示_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Режим Героя")
        draw_desc_segments(draw, [
            [("Режим Героя включает множество ", YELLOW), ("[новых предметов]", CYAN), (", которых нет в сюжете.", YELLOW)],
            [("Используйте всё доступное снаряжение, чтобы одолеть волны ", YELLOW), ("[врагов]", PINK), (".", YELLOW)],
            [("Возможно, вам даже удастся раскрыть ", YELLOW), ("[тайну]", PURPLE), (" в глубинах Отеля кроликов...", YELLOW)]
        ])

    elif name == "教程弹窗_勇者模式_兔子商店_en.png":
        clear_standard_areas(draw, max_desc_x=2020)
        draw.rectangle([1880, 1570, 2460, 1750], fill=BG_COLOR)
        draw_title(draw, "Кроличья Лавка")
        draw_desc_segments(draw, [
            [("Управляющая отелем открыла ", YELLOW), ("Кроличью Лавку", CYAN), (" на каждом этаже.", YELLOW)],
            [("Героиня может тратить ", YELLOW), ("Золотые Монеты", PINK), (" на покупку предметов.", YELLOW)]
        ])
        draw.text((1938, 1585), "Золотые Монеты", font=FONT_COIN, fill=PINK)

    elif name == "教程弹窗_勇者模式_冒险结算_en.png":
        clear_standard_areas(draw, max_desc_x=2110)
        draw.rectangle([1880, 1570, 2460, 1750], fill=BG_COLOR)
        draw_title(draw, "Итоги приключения")
        draw_desc_segments(draw, [
            [("В конце приключения героиня получает ", YELLOW), ("Фиолетовые Монеты", PURPLE), (".", YELLOW)],
            [("Все оставшиеся ", YELLOW), ("Золотые Монеты", PINK), (" конвертируются в ", YELLOW), ("Фиолетовые Монеты", PURPLE), (".", YELLOW)],
            [("Предметы и спелл-карты сохранить нельзя!", YELLOW)]
        ])
        draw.text((1996, 1585), "Фиолетовые Монеты", font=FONT_COIN, fill=PURPLE)

    elif name == "教程弹窗_勇者模式_升级与解锁_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Прокачка и разблокировка", font=FONT_TITLE_CTRL)
        draw_desc_segments(draw, [
            [("Перед каждым походом не забывайте навещать Управляющую отелем.", YELLOW)],
            [("Героиня может тратить ", YELLOW), ("Фиолетовые Монеты", PURPLE), (" на расширение стартовой сумки.", YELLOW)],
            [("Также открываются новые стартовые предметы для будущих походов.", YELLOW)]
        ])

    elif name == "教程弹窗_勇者模式_奖励领取_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Выбор наград")
        draw_desc_segments(draw, [
            [("После каждого боя героиня может выбрать одну из трёх наград.", YELLOW)],
            [("Если приглянулись все три — можно забрать их все!", YELLOW)],
            [("(Однако будьте осторожны: жадность навлекает жуткие проклятия.)", PURPLE)]
        ])

    elif name == "教程弹窗_勇者模式_战斗重启机会_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Попытки")
        draw_desc_segments(draw, [
            [("В Режиме Героя необходимы «", YELLOW), ("Попытки", CYAN), ("» для перезапуска боя.", YELLOW)],
            [("По умолчанию на старте каждого похода даётся одна ", YELLOW), ("Попытка", CYAN), (".", YELLOW)],
            [("Попытка расходуется автоматически при ", YELLOW), ("поражении", PINK), (".", YELLOW)]
        ])

    elif name == "教程弹窗_勇者模式_故事_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Сюжет")
        draw_desc_segments(draw, [
            [("Ледяная Героиня загадочным образом попадает в странный ", YELLOW), ("Отель кроликов", CYAN), (".", YELLOW)],
            [("Знакомая на вид ", YELLOW), ("Управляющая отелем", PURPLE), (" просит её подняться наверх,", YELLOW)],
            [("чтобы исследовать загадочно исчезнувший верхний этаж здания.", YELLOW)]
        ])

    elif name == "教程弹窗_勇者模式_新的探索_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Новые исследования")
        draw_desc_segments(draw, [
            [("Героиня успешно завершила приключение!", YELLOW)],
            [("Теперь можно начать новый поход ", YELLOW), ("и проникнуть в запретную зону!", PINK)],
            [("(Бои станут сложнее, но и Фиолетовых Монет будет выдаваться больше)", CYAN)]
        ])

    elif name == "教程弹窗_勇者模式_更新公告A_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Режим Героя")
        draw_desc_segments(draw, [
            [("В Touhou Hero of Ice Fairy стал доступен совершенно новый ", YELLOW), ("Режим Героя", CYAN), ("!", YELLOW)],
            [("Новый режим в жанре ", YELLOW), ("RogueLite", CYAN), (" с упором на случайность и синергии предметов!", YELLOW)],
            [("Отправляйтесь в захватывающее roguelite-приключение с Ледяной Героиней!", YELLOW)]
        ])

    elif name == "教程弹窗_勇者模式_更新公告B_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Режим Героя")
        draw_desc_segments(draw, [
            [("Режим Героя", CYAN), (" — наша первая проба пера в жанре roguelite.", YELLOW)],
            [("Мы продолжим развивать и обновлять его в будущем!", YELLOW)],
            [("Присылайте отзывы и предложения на почту ", YELLOW), ("728434587@QQ.COM", PINK), (". Спасибо!", YELLOW)]
        ])

    elif name == "教程弹窗_勇者模式_电梯_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Лифты")
        draw_desc_segments(draw, [
            [("Все этажи Отеля кроликов изолированы друг от друга.", YELLOW)],
            [("Единственный способ попасть на следующий этаж — подняться на лифте.", YELLOW)],
            [("Лифты старые, ", YELLOW), ("поэтому могут поднимать героиню только на один этаж вверх.", PINK)]
        ])

    elif name == "教程弹窗_勇者模式_符卡变化_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Спелл-карты")
        draw_desc_segments(draw, [
            [("В Режиме Героя у каждой спелл-карты есть ограниченное число зарядов.", YELLOW)],
            [("Оставшиеся заряды спелл-карты сохраняются между битвами.", YELLOW)],
            [("(Когда заряды спелл-карты иссякнут, она исчезнет.)", PINK)]
        ])

    elif name == "教程弹窗_勇者模式_酒店设施_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Удобства отеля")
        draw_desc_segments(draw, [
            [("Различные ", YELLOW), ("удобства", PURPLE), (" случайно появляются на этажах Отеля кроликов.", YELLOW)],
            [("У разных ", YELLOW), ("удобств", PURPLE), (" свои уникальные функции.", YELLOW)],
            [("(Например: сервировочная тележка сверху восстанавливает HP героини.)", CYAN)]
        ])

    elif name == "熏香教程_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Благовония")
        draw_desc_segments(draw, [
            [("Благовония", CYAN), (" дают героине различные полезные бонусы.", YELLOW)],
            [("Героиня может купить благовония на следующий поход за ", YELLOW), ("Фиолетовые Монеты", PURPLE), (".", YELLOW)],
            [("Благовония действуют только один поход; затем их нужно покупать снова.", YELLOW)]
        ])

    elif name == "过载教程_en.png":
        clear_standard_areas(draw)
        draw_title(draw, "Перегрузка")
        draw_desc_segments(draw, [
            [("Превышение лимита стоимости предметов называется ", YELLOW), ("Перегрузкой", PINK), (" (макс. 2 ед.).", YELLOW)],
            [("При получении удара во время перегрузки есть шанс получить ", YELLOW), ("двойной урон", PURPLE), (".", YELLOW)],
            [("Чем сильнее перегрузка, тем выше вероятность этого эффекта.", YELLOW)]
        ])

    img.save(dst)
    print(f"[DLC/РЕЖИМ ГЕРОЯ] Успешно сгенерирован: {name}")

# Run generation
for f in sorted(os.listdir(os.path.join(DIR_08, "EN"))):
    if f.endswith('.png'): render_rocket_card(f)

for f in sorted(os.listdir(os.path.join(DIR_07, "EN"))):
    if f.endswith('.png'): render_dlc_card(f)

print("=" * 60)
print("Генерация всех карточек завершена успешно!")
print("=" * 60)
