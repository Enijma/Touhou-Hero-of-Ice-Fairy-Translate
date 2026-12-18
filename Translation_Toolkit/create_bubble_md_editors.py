import os
import sys
import re
import openpyxl

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work")
EDIT_DIR = os.path.join(WORK_DIR, "edit")
os.makedirs(EDIT_DIR, exist_ok=True)

f_02_cur = os.path.join(WORK_DIR, "02_Боевые_реплики_и_выборы.xlsx")
f_02_bak = os.path.join(WORK_DIR, "backup", "02_Боевые_реплики_и_выборы.xlsx")
f_06_cur = os.path.join(WORK_DIR, "06_Реплики_и_выборы_DLC.xlsx")

# Карта русских имен персонажей
SPEAKER_NAMES = {
    '琪露诺': 'Чирно',
    'DLC2临时琪露诺': 'Чирно',
    '皮丝': 'Клаунпис',
    '魔理沙': 'Мариса',
    '老板娘_1': 'Мистия (Хозяйка)',
    '萃香': 'Суйка',
    '河童': 'Нитори (Каппа)',
    '文文': 'Ая Шамеймару',
    '解说员': 'Комментатор',
    '睡觉笨蛋1': 'Спящая Чирно',
    'DLC2过场睡觉笨蛋对话': 'Спящая Чирно',
    '因幡帝': 'Теви',
    '因幡帝_1': 'Теви',
    '因幡帝_灵梦关': 'Теви',
    'DLC2过场因幡帝对话A': 'Теви',
    'DLC2过场因幡帝对话B': 'Теви',
    '铃仙': 'Рейсен',
    '铃仙_1': 'Рейсен',
    '铃仙_2': 'Рейсен',
    '铃仙_3': 'Рейсен',
    '铃仙_灵梦关': 'Рейсен',
    '尾声铃仙': 'Рейсен',
    '勤劳兔子': 'Кролик-уборщик',
    '肥宅兔子': 'Кролик-обжора',
    '报童兔子': 'Кролик-газетчик',
    '杂鱼兔子1': 'Кролик-пассажир 1',
    '杂鱼兔子2': 'Кролик-пассажир 2',
    '杂鱼兔子3': 'Кролик-хулиган',
    '管理员': 'Управляющий аркадой',
    '银行经理': 'Управляющий банком',
    '恋恋': 'Коиси',
    '恋恋1': 'Коиси',
    '红灵梦': 'Красная Рейму',
    '蓝灵梦': 'Синяя Рейму',
    '蓝灵梦_灵梦关': 'Синяя Рейму',
    '动画哆来咪': 'Дореми Свит',
    '妹红': 'Моко',
    '妹红首次': 'Моко',
    '辉夜': 'Кагуя',
    '辉夜首次': 'Кагуя',
    '主持人': 'Ведущий (Хост)',
    '主持人_1': 'Ведущий (Хост)',
    '公主': 'Принцесса',
    '广播': 'Оповещение',
    '地图仪': 'Навигатор',
    '老板': 'Хозяин',
    '老板娘': 'Хозяйка',
    '老板的声音': 'Голос Хозяина',
    '过场老板的声音': 'Голос Хозяина',
    '围巾兔子对话': 'Кролик в шарфе',
    '头巾兔子对话': 'Кролик в бандане',
    '永远亭过场兔子对话': 'Кролик Эйентея',
    '永远亭过场喇叭兔子': 'Кролик с горном',
    'DLC2过场假兔子对话': 'Фальшивый кролик',
    'DLC2挑战兔子A对话': 'Кролик-испытатель A',
    'DLC2挑战兔子B对话': 'Кролик-испытатель B',
    'DLC2演出兔子1': 'Кролик 1',
    'DLC2演出兔子2': 'Кролик 2',
    'DLC2演出兔子3': 'Кролик 3',
    'DLC2竹林说话兔子': 'Кролик в бамбуковом лесу'
}

def clean_txt(val):
    if val is None:
        return ""
    s = str(val).strip()
    if s == "None":
        return ""
    return s

def format_entry(row_idx, rid, speaker_raw, cn, en, ru, options=None):
    spk_display = SPEAKER_NAMES.get(speaker_raw, speaker_raw or "Персонаж")
    id_part = f" [ID {rid}]" if rid else ""
    lines = [f"### Строка {row_idx}{id_part} [{spk_display}]"]
    lines.append(f"- **CN:** `{cn}`")
    lines.append(f"- **EN:** `{en}`")
    lines.append(f"- **RU:** {ru}")
    
    if options:
        for opt_label, opt_data in options:
            opt_cn = opt_data.get('cn', '')
            opt_en = opt_data.get('en', '')
            opt_ru = opt_data.get('ru', '')
            if opt_cn or opt_en or opt_ru:
                lines.append(f"- **{opt_label}:**")
                lines.append(f"  - **CN:** `{opt_cn}`")
                lines.append(f"  - **EN:** `{opt_en}`")
                lines.append(f"  - **RU:** {opt_ru}")
    lines.append("")
    return "\n".join(lines)

def make_file_header(title, file_desc=""):
    h = []
    h.append(f"# {title}")
    h.append("")
    h.append("> **Инструкция для редактирования:**")
    h.append("> * Редактируйте русский перевод прямо в строках **`- **RU:** ...`** (как для реплик, так и для вариантов выбора).")
    h.append("> * Знак `^` разделяет первую и вторую строку в диалоговом окне (~55–60 символов на строку).")
    h.append("> * Обязательно сохраняйте теги пауз `【对话暂停，...】`, анимаций, эмоций и звуков `【...】`, а также разметку `|<color=...>|`.")
    h.append("> * Перевод на русский пока не выполнен (в поле RU оставлен черновой/английский текст как шаблон).")
    h.append("> * Для импорта готового перевода обратно в Excel запустите: `python Translation_Toolkit/import_bubble_editors.py`.")
    if file_desc:
        h.append(f"> * {file_desc}")
    h.append("")
    h.append("---")
    h.append("")
    return "\n".join(h)

print("[*] Загрузка Excel файлов...")
wb_02_cur = openpyxl.load_workbook(f_02_cur, data_only=True)
ws_02_cur = wb_02_cur["DialogueBubble"]

wb_02_bak = openpyxl.load_workbook(f_02_bak, data_only=True) if os.path.exists(f_02_bak) else None
ws_02_bak = wb_02_bak["DialogueBubble"] if wb_02_bak else None

wb_06_cur = openpyxl.load_workbook(f_06_cur, data_only=True)
ws_06_cur = wb_06_cur["DialogueBubble"]

# Чтение данных 02
data_02 = {}
for r in range(4, ws_02_cur.max_row + 1):
    c9 = clean_txt(ws_02_cur.cell(r, 9).value)
    c10 = clean_txt(ws_02_cur.cell(r, 10).value)
    if not c9 and not c10:
        continue
        
    rid = clean_txt(ws_02_cur.cell(r, 1).value)
    if not rid and ws_02_bak:
        rid = clean_txt(ws_02_bak.cell(r, 1).value)
        
    spk = clean_txt(ws_02_cur.cell(r, 8).value)
    
    # EN текст берем из бэкапа, если есть, иначе из текущей ячейки (если там латиница)
    bak_c10 = clean_txt(ws_02_bak.cell(r, 10).value) if ws_02_bak else ""
    if bak_c10 and re.search(r'[a-zA-Z]', bak_c10):
        en = bak_c10
    elif c10 and re.search(r'[a-zA-Z]', c10) and not re.search(r'[\u0400-\u04FF]', c10):
        en = c10
    else:
        en = bak_c10 or c9
        
    # RU текст: если в текущем файле есть кириллица - сохраняем готовый перевод, иначе используем en как заготовку
    if c10 and re.search(r'[\u0400-\u04FF]', c10):
        ru = c10
    else:
        ru = en
        
    # Опции A, B, C, D
    options = []
    opt_cols = [
        ('Вариант A', 15, 16),
        ('Вариант B', 20, 21),
        ('Вариант C', 25, 26),
        ('Вариант D', 30, 31)
    ]
    for opt_label, col_cn, col_ru in opt_cols:
        opt_cn = clean_txt(ws_02_cur.cell(r, col_cn).value)
        opt_cur_ru = clean_txt(ws_02_cur.cell(r, col_ru).value)
        opt_bak_en = clean_txt(ws_02_bak.cell(r, col_ru).value) if ws_02_bak else ""
        
        if opt_cn:
            opt_en = opt_bak_en if (opt_bak_en and re.search(r'[a-zA-Z]', opt_bak_en)) else opt_cur_ru
            if opt_cur_ru and re.search(r'[\u0400-\u04FF]', opt_cur_ru):
                opt_ru = opt_cur_ru
            else:
                opt_ru = opt_en or opt_cn
            options.append((opt_label, {'cn': opt_cn, 'en': opt_en, 'ru': opt_ru}))
            
    data_02[r] = {
        'row': r,
        'id': rid,
        'chap': clean_txt(ws_02_cur.cell(r, 3).value),
        'sec': clean_txt(ws_02_cur.cell(r, 4).value),
        'speaker': spk,
        'cn': c9,
        'en': en,
        'ru': ru,
        'options': options
    }

print(f"[+] 02_Боевые_реплики_и_выборы.xlsx: загружено {len(data_02)} строк")

# Чтение данных 06
data_06 = {}
for r in range(4, ws_06_cur.max_row + 1):
    val_b = clean_txt(ws_06_cur.cell(r, 2).value)
    if val_b.startswith(">>>"):
        continue
    c9 = clean_txt(ws_06_cur.cell(r, 9).value)
    c10 = clean_txt(ws_06_cur.cell(r, 10).value)
    rid = clean_txt(ws_06_cur.cell(r, 1).value)
    if not rid and not c9:
        continue
        
    spk = clean_txt(ws_06_cur.cell(r, 8).value)
    en = c10
    ru = en # Перевод на русский пока не делаем - используем EN как заготовку
    
    options = []
    opt_cols = [
        ('Вариант A', 15, 16),
        ('Вариант B', 20, 21),
        ('Вариант C', 25, 26),
        ('Вариант D', 30, 31)
    ]
    for opt_label, col_cn, col_en in opt_cols:
        opt_cn = clean_txt(ws_06_cur.cell(r, col_cn).value)
        opt_en = clean_txt(ws_06_cur.cell(r, col_en).value)
        if opt_cn and opt_cn != 'None':
            opt_ru = opt_en if (opt_en and opt_en != 'None') else opt_cn
            options.append((opt_label, {'cn': opt_cn, 'en': opt_en if opt_en != 'None' else '', 'ru': opt_ru}))
            
    data_06[r] = {
        'row': r,
        'id': rid,
        'chap': clean_txt(ws_06_cur.cell(r, 3).value),
        'speaker': spk,
        'cn': c9,
        'en': en,
        'ru': ru,
        'options': options
    }

print(f"[+] 06_Реплики_и_выборы_DLC.xlsx: загружено {len(data_06)} строк")

# =========================================================================
# Конфигурация файлов для 02_Боевые_реплики_и_выборы.xlsx
# =========================================================================
FILES_CONFIG_02 = [
    {
        'filename': '02_Боевые_Главы_01_06_Боссы.md',
        'title': 'Боевые реплики: Главы 1–6 (Основные боссы)',
        'desc': 'Реплики Чирно и боссов во время боя: Клаунпис, Мариса, Мистия, Суйка, Нитори, Ая.',
        'sections': [
            {'title': 'Глава 1: Клаунпис (Берег Туманного озера)', 'rows': list(range(5, 9))},
            {'title': 'Глава 2: Мариса (Магический Лес)', 'rows': list(range(9, 17))},
            {'title': 'Глава 3: Мистия (Деревня людей / Таверна)', 'rows': list(range(17, 27))},
            {'title': 'Глава 4: Суйка (Гора ёкаев)', 'rows': list(range(27, 38))},
            {'title': 'Глава 5: Нитори (Фабрика капп)', 'rows': list(range(38, 55))},
            {'title': 'Глава 6: Ая Шамеймару (Замок тэнгу)', 'rows': list(range(55, 83))},
        ]
    },
    {
        'filename': '02_Боевые_Реванши_1001_6001.md',
        'title': 'Боевые реплики: Реванши 1001–6001 и доп. реплики',
        'desc': 'Реплики в повторных битвах с боссами и на вершине горы.',
        'sections': [
            {'title': 'Глава 1001: Реванш с Клаунпис', 'rows': list(range(83, 90))},
            {'title': 'Глава 2001: Реванш с Марисой', 'rows': list(range(90, 98))},
            {'title': 'Глава 3001: Реванш с Мистией', 'rows': list(range(98, 104))},
            {'title': 'Глава 4001: Реванш с Суйкой', 'rows': list(range(104, 112))},
            {'title': 'Глава 5001: Реванш с Нитори', 'rows': list(range(112, 129))},
            {'title': 'Глава 6001: Реванш с Аей Шамеймару', 'rows': list(range(129, 137))},
            {'title': 'Глава 789: Дополнительные реплики Чирно на вершине', 'rows': list(range(137, 145))},
        ]
    },
    {
        'filename': '02_Поезд_Поручения_51_56.md',
        'title': 'Кроличий Поезд: Поручения и просьбы кроликов (Главы 51–56)',
        'desc': 'Разговоры с кроликами в поезде: получение писем, квестов и подготовка к вылазкам.',
        'sections': [
            {'title': 'Глава 51: Кролики-пассажиры (Поручения)', 'rows': list(range(145, 155))},
            {'title': 'Глава 52: Кролик-обжора (Поручения)', 'rows': list(range(155, 166))},
            {'title': 'Глава 53: Кролик-газетчик (Письмо для героя)', 'rows': list(range(166, 179))},
            {'title': 'Глава 54: Теви (Планы и отправление)', 'rows': list(range(179, 193))},
            {'title': 'Глава 55: Рейсен (Подготовка к фабрике капп)', 'rows': list(range(193, 203))},
            {'title': 'Глава 56: Кролик-газетчик (Новости и разборки)', 'rows': list(range(203, 215))},
        ]
    },
    {
        'filename': '02_Поезд_Сюжет_101_106_и_События.md',
        'title': 'Кроличий Поезд: Сюжетные события и развилки (Главы 101–106, 9999, NPC)',
        'desc': 'Сюжетные разговоры в поезде с Теви, Рейсен и варианты ответов ("咱准备好了" / "I\'m ready").',
        'sections': [
            {'title': 'Глава 101: Прибытие в поезд и подготовка', 'rows': list(range(215, 244))},
            {'title': 'Глава 102: Обсуждение плана перед битвой', 'rows': list(range(244, 263))},
            {'title': 'Глава 103: Мысли Чирно и Рейсен', 'rows': list(range(263, 292))},
            {'title': 'Глава 104: Операция «Кроличья нора» (Готовность)', 'rows': list(range(292, 311))},
            {'title': 'Глава 105: Перед штурмом', 'rows': list(range(311, 318))},
            {'title': 'Глава 106: Отдых в поезде и обсуждение', 'rows': list(range(318, 381))},
            {'title': 'События отправления и погони (Глава 9999, NPC)', 'rows': [4] + list(range(841, 858))},
            {'title': 'Подготовка к вылазкам и аркады (Главы 1023, 102, подсказки)', 'rows': list(range(858, 873))},
        ]
    },
    {
        'filename': '02_Поезд_Кролик_Обжора_221.md',
        'title': 'Кроличий Поезд: Диалоги с Кроликом-обжорой (Глава 221)',
        'desc': 'Все реплики пухлого кролика-гурмана в лаунж-вагоне.',
        'sections': [
            {'title': 'Глава 221: Кролик-обжора (肥宅兔子 / Chubby Rabbit)', 'rows': list(range(381, 500))},
        ]
    },
    {
        'filename': '02_Поезд_Кролик_Уборщик_222.md',
        'title': 'Кроличий Поезд: Диалоги с Кроликом-уборщиком (Глава 222)',
        'desc': 'Все реплики трудолюбивого кролика с метлой.',
        'sections': [
            {'title': 'Глава 222: Кролик-уборщик (勤劳兔子 / Janitor Rabbit)', 'rows': list(range(500, 583))},
        ]
    },
    {
        'filename': '02_Поезд_Кролик_Хулиган_223.md',
        'title': 'Кроличий Поезд: Диалоги с Кроликом-хулиганом (Глава 223)',
        'desc': 'Реплики дерзкого кролика-бездельника в аркадном зале.',
        'sections': [
            {'title': 'Глава 223: Кролик-хулиган (杂鱼兔子3 / Slacker Rabbit)', 'rows': list(range(583, 656))},
        ]
    },
    {
        'filename': '02_Поезд_Кролики_Пассажиры_224.md',
        'title': 'Кроличий Поезд: Диалоги с Кроликами-пассажирами 1 и 2 (Глава 224)',
        'desc': 'Разговоры пары кроликов-пассажиров в купе поезда.',
        'sections': [
            {'title': 'Глава 224: Кролики-пассажиры 1 и 2 (杂鱼兔子1, 2)', 'rows': list(range(656, 753))},
        ]
    },
    {
        'filename': '02_Поезд_Кролик_Газетчик_Аркада_225_226.md',
        'title': 'Кроличий Поезд: Диалоги с Кроликом-газетчиком и Управляющим аркадой (Главы 225–226)',
        'desc': 'Реплики начитанного кролика с газетами и кролика-администратора аркадных автоматов.',
        'sections': [
            {'title': 'Глава 225: Кролик-газетчик (报童兔子 / Newsboy Rabbit)', 'rows': list(range(753, 837))},
            {'title': 'Глава 226: Управляющий аркадой (管理员 / Arcade Manager)', 'rows': list(range(837, 841))},
        ]
    },
]

# =========================================================================
# Конфигурация файлов для 06_Реплики_и_выборы_DLC.xlsx
# =========================================================================
FILES_CONFIG_06 = [
    {
        'filename': 'DLC_Реплики_01_Рейму_Мариса_Цитадель_07_08_7001.md',
        'title': 'DLC Реплики: Цитадель Хакурей, Мариса и Реванш Рейму (Главы 7, 8, 150–152, 7001)',
        'desc': 'Боевые реплики в Цитадели Хакурей, реплики Марисы и Красной Рейму, реванш с Рейму.',
        'sections': [
            {'title': 'Глава 7: Боевые реплики Цитадели Хакурей', 'rows': list(range(5, 35))},
            {'title': 'Глава 8: Дополнительные реплики Цитадели', 'rows': list(range(36, 47))},
            {'title': 'Глава 7001: Реванш Рейму (Боевые реплики)', 'rows': list(range(216, 232))},
            {'title': 'Главы 150, 151, 152: Реплики Марисы и Красной Рейму', 'rows': list(range(734, 748)) + [749, 751]},
        ]
    },
    {
        'filename': 'DLC_Реплики_02_Коиси_Идол_Розы_10_61_62_10001.md',
        'title': 'DLC «Идол Розы»: Боевые реплики и события Коиси Комейдзи (Главы 10, 61, 62, 10001)',
        'desc': 'Бой с Коиси, реванш, интервью с газетным кроликом и встреча после концерта.',
        'sections': [
            {'title': 'Глава 10: Боевые реплики Коиси Комейдзи', 'rows': list(range(48, 68))},
            {'title': 'Глава 10001: Реванш с Коиси Комейдзи', 'rows': list(range(233, 246))},
            {'title': 'Глава 61: Реплики Чирно и газетного кролика о Коиси', 'rows': list(range(247, 271))},
            {'title': 'Глава 62: Реплики Коиси после концерта (Золотой билет)', 'rows': list(range(272, 279))},
        ]
    },
    {
        'filename': 'DLC_Реплики_03_Дореми_Мир_Снов_11.md',
        'title': 'DLC Мир Снов: Боевые реплики Дореми Свит и события снов (Глава 11)',
        'desc': 'Боевые реплики во время битвы с Дореми Свит и кошмарные видения в Мире Снов.',
        'sections': [
            {'title': 'Глава 11: Боевые реплики и события Дореми / Сны', 'rows': list(range(69, 215))},
        ]
    },
    {
        'filename': 'DLC_Реплики_04_Моко_и_Кагуя_Главы_70_75.md',
        'title': 'DLC «Бессмертный Феникс и Лунная Принцесса»: Сюжетные реплики и выборы (Главы 70–75)',
        'desc': 'Сюжетная линия пробуждения Чирно, вопросов к кроликам, подготовки к вылазке и диалогов с Моко.',
        'sections': [
            {'title': 'Глава 70: Спящая Чирно, Теви и кролики', 'rows': list(range(280, 335))},
            {'title': 'Главы 71–72: Вопросы Чирно к кроликам', 'rows': list(range(336, 353)) + list(range(354, 372))},
            {'title': 'Глава 73: Подготовка к отправлению и напутствия', 'rows': list(range(373, 427))},
            {'title': 'Глава 74: Мысли Чирно по возвращении', 'rows': list(range(428, 441))},
            {'title': 'Глава 75: Диалог Чирно и Моко', 'rows': list(range(442, 463))},
        ]
    },
    {
        'filename': 'DLC_Реплики_05_Поезд_Сюжет_107_111.md',
        'title': 'DLC Кроличий Поезд: Сюжетные реплики и события (Главы 101, 107–111)',
        'desc': 'Сюжетные переговоры в поезде после Цитадели, перед Миром Снов, история Дайёсей и тайная дверь.',
        'sections': [
            {'title': 'Глава 107: Реплики Теви после Цитадели', 'rows': list(range(464, 467))},
            {'title': 'Глава 108: Реплики в поезде перед Миром Снов', 'rows': list(range(468, 480))},
            {'title': 'Глава 109: Реплики в поезде (Воспоминания о Дайёсей)', 'rows': list(range(481, 497)) + list(range(500, 540))},
            {'title': 'Глава 110: Реплики в поезде (Коиси, Чирно, Рейсен)', 'rows': [498] + list(range(541, 557))},
            {'title': 'Глава 111: Реплики в поезде (Открытие тайной двери)', 'rows': list(range(558, 574))},
            {'title': 'Глава 101 (Доп): Дополнительные реплики поезда', 'rows': list(range(753, 757))},
        ]
    },
    {
        'filename': 'DLC_Реплики_06_Поезд_Кролики_221_226.md',
        'title': 'DLC Кроличий Поезд: Диалоги с кроликами-NPC (Главы 221–226)',
        'desc': 'Новые диалоги со всеми кроликами-пассажирами и персоналом поезда в DLC.',
        'sections': [
            {'title': 'Глава 221: Кролик-обжора (Chubby Rabbit / 肥宅兔子)', 'rows': list(range(575, 595))},
            {'title': 'Глава 222: Кролик-уборщик (Janitor Rabbit / 勤劳兔子)', 'rows': list(range(596, 601))},
            {'title': 'Глава 223: Кролик-хулиган (Slacker / 杂鱼兔子3)', 'rows': list(range(602, 625))},
            {'title': 'Глава 224: Кролики-пассажиры (Rabbits 1 & 2 / 杂鱼兔子1, 2)', 'rows': list(range(626, 638))},
            {'title': 'Глава 225: Кролик-газетчик (Newsboy Rabbit / 报童兔子)', 'rows': list(range(639, 661))},
            {'title': 'Глава 226: Управляющий аркадой (Arcade Manager / 管理员)', 'rows': list(range(662, 676))},
        ]
    },
    {
        'filename': 'DLC_Реплики_07_Викторина_Банк_Мини-игры.md',
        'title': 'DLC События: Викторина Ведущего, Банк, Торговец и Мини-игры (Главы 888, 9999, 991–992, 2024)',
        'desc': 'Викторина с вопросами и вариантами ответов (A/B), управляющий банком, торговец льдом и мини-игры.',
        'sections': [
            {'title': 'Глава 888: Мини-игры', 'rows': list(range(677, 680))},
            {'title': 'Глава 9999: События и отправление', 'rows': list(range(681, 707))},
            {'title': 'Главы 991, 992: Особые мини-игры и события', 'rows': list(range(713, 719)) + [720, 721, 723, 725, 727, 728]},
            {'title': 'Главы None / 2024, 9959, 9969: Банк, Викторина Ведущего (вопросы и ответы), Торговец', 'rows': list(range(708, 712)) + list(range(730, 733)) + list(range(758, 842)) + [843, 845, 847, 848]},
        ]
    },
]

# Генерация файлов 02
print("\n[+] Генерация файлов для 02_Боевые_реплики_и_выборы.xlsx...")
total_generated_02 = 0
for cfg in FILES_CONFIG_02:
    out_lines = []
    out_lines.append(make_file_header(cfg['title'], cfg['desc']))
    file_rows_cnt = 0
    for sec in cfg['sections']:
        valid_rows = [r for r in sec['rows'] if r in data_02]
        if not valid_rows:
            continue
        out_lines.append(f"## 🎬 Раздел: {sec['title']} ({len(valid_rows)} реплик)")
        out_lines.append("")
        for r in valid_rows:
            item = data_02[r]
            entry_txt = format_entry(
                row_idx=item['row'],
                rid=item['id'],
                speaker_raw=item['speaker'],
                cn=item['cn'],
                en=item['en'],
                ru=item['ru'],
                options=item['options']
            )
            out_lines.append(entry_txt)
            file_rows_cnt += 1
            total_generated_02 += 1
            
    out_path = os.path.join(EDIT_DIR, cfg['filename'])
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(out_lines))
    print(f"  -> {cfg['filename']:50} ({file_rows_cnt:3d} строк)")

print(f"[OK] Всего экспортировано из файла 02: {total_generated_02} строк")

# Генерация файлов 06
print("\n[+] Генерация файлов для 06_Реплики_и_выборы_DLC.xlsx...")
total_generated_06 = 0
for cfg in FILES_CONFIG_06:
    out_lines = []
    out_lines.append(make_file_header(cfg['title'], cfg['desc']))
    file_rows_cnt = 0
    for sec in cfg['sections']:
        valid_rows = [r for r in sec['rows'] if r in data_06]
        if not valid_rows:
            continue
        out_lines.append(f"## 🎬 Раздел: {sec['title']} ({len(valid_rows)} реплик)")
        out_lines.append("")
        for r in valid_rows:
            item = data_06[r]
            entry_txt = format_entry(
                row_idx=item['row'],
                rid=item['id'],
                speaker_raw=item['speaker'],
                cn=item['cn'],
                en=item['en'],
                ru=item['ru'],
                options=item['options']
            )
            out_lines.append(entry_txt)
            file_rows_cnt += 1
            total_generated_06 += 1
            
    out_path = os.path.join(EDIT_DIR, cfg['filename'])
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(out_lines))
    print(f"  -> {cfg['filename']:50} ({file_rows_cnt:3d} строк)")

print(f"[OK] Всего экспортировано из файла 06: {total_generated_06} строк")
