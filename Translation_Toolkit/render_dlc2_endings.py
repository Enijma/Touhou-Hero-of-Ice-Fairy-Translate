import os
import sys
import re
import io
from PIL import Image, ImageFont, ImageDraw, ImageFilter
import UnityPy
from bundle_utils import find_game_paths, CatalogIndex, load_bundle_bytes, save_bundle_bytes

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAME_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
WORK_DIR = os.path.join(GAME_ROOT, "Translation_Work")
MD_CANDIDATES = [
    os.path.join(WORK_DIR, "edit", "DLC_Концовки_DLC2_Моко_и_Кагуя.md"),
    os.path.join(WORK_DIR, "edit", "done", "DLC_Концовки_DLC2_Моко_и_Кагуя.md"),
]
WORK_DIR = os.path.join(WORK_DIR, "10_Концовки_DLC2_PNG")
MD_PATH = next((p for p in MD_CANDIDATES if os.path.exists(p)), MD_CANDIDATES[0])
DIST_DIR = os.path.join(GAME_ROOT, "Dist_Patch")

FONT_PATH = "C:/Windows/Fonts/segoeprb.ttf"

ENDINGS = {
    "01_Концовка_Моко": {
        "asset_path": "Assets/AddressableAssets/SingleSprite/杂/DLC2结尾CG/妹红结尾/结局_en.png",
        "bundle": "assets-addressableassets-singlesprite-杂-dlc2结尾cg-妹红结尾_assets_all.bundle",
        "glow": (255, 145, 45),
        "intensity": 0.55,
        "max_alpha": 160,
    },
    "02_Концовка_Кагуи": {
        "asset_path": "Assets/AddressableAssets/SingleSprite/杂/DLC2结尾CG/辉夜结尾/结局_en.png",
        "bundle": "assets-addressableassets-singlesprite-杂-dlc2结尾cg-辉夜结尾_assets_all.bundle",
        "glow": (70, 160, 255),
        "intensity": 0.55,
        "max_alpha": 160,
    },
    "03_Истинная_концовка": {
        "asset_path": "Assets/AddressableAssets/SingleSprite/杂/DLC2结尾CG/真结局结尾/结局_en.png",
        "bundle": "assets-addressableassets-singlesprite-杂-dlc2结尾cg-真结局结尾_assets_all.bundle",
        "glow": (255, 224, 133),
        "intensity": 0.55,
        "max_alpha": 160,
    }
}

def parse_md(md_file: str):
    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    sections = {
        "01_Концовка_Моко": {},
        "02_Концовка_Кагуи": {},
        "03_Истинная_концовка": {}
    }
    
    cur_sec = None
    cur_id = None
    
    for line in content.splitlines():
        line_str = line.strip()
        if "Концовка 1" in line_str or "Концовка Моко" in line_str:
            cur_sec = "01_Концовка_Моко"
        elif "Концовка 2" in line_str or "Концовка Кагуи" in line_str:
            cur_sec = "02_Концовка_Кагуи"
        elif "Концовка 3" in line_str or "Истинная концовка" in line_str:
            cur_sec = "03_Истинная_концовка"
            
        m_id = re.search(r'\[ID:\s*([^\]]+)\]', line_str)
        if m_id:
            cur_id = m_id.group(1).strip()
            
        if line_str.startswith("- **RU:**") and cur_sec and cur_id:
            ru_text = line_str[len("- **RU:**"):].strip()
            # Clean backticks if any
            ru_text = ru_text.strip("`")
            sections[cur_sec][cur_id] = ru_text
            cur_id = None
            
    return sections

def render_text_image(target_w: int, target_h: int, text: str, glow_color: tuple, intensity: float = 1.0, max_alpha: int = 255) -> Image.Image:
    import numpy as np
    lines = [l.strip() for l in text.split('^')]
    
    # Adaptive font size
    font_size = 150 if len(lines) == 1 else 130
    min_size = 70
    
    while font_size >= min_size:
        font = ImageFont.truetype(FONT_PATH, font_size)
        max_line_w = max(font.getlength(l) for l in lines)
        total_text_h = len(lines) * int(font_size * 1.35)
        
        # Ensure padding inside target image
        if max_line_w <= (target_w - 70) and total_text_h <= (target_h - 40):
            break
        font_size -= 4

    font = ImageFont.truetype(FONT_PATH, font_size)
    line_spacing = int(font_size * 1.35)
    total_h = len(lines) * line_spacing
    start_y = (target_h - total_h) // 2

    # 1. Base text mask (Grayscale 0-255)
    text_mask = Image.new('L', (target_w, target_h), 0)
    mask_draw = ImageDraw.Draw(text_mask)
    for i, line in enumerate(lines):
        lw = font.getlength(line)
        lx = (target_w - lw) // 2
        ly = start_y + i * line_spacing
        mask_draw.text((lx, ly), line, font=font, fill=255)

    # 2. Multi-tier neon glow
    gw_filter = 7 if intensity < 0.8 else 9
    gw_blur = 22 if intensity < 0.8 else 24
    glow_wide = text_mask.filter(ImageFilter.MaxFilter(gw_filter)).filter(ImageFilter.GaussianBlur(gw_blur))
    glow_med = text_mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(10))
    glow_tight = text_mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(4))
    
    a_wide = np.array(glow_wide, dtype=np.float32) * (1.3 * intensity)
    a_med = np.array(glow_med, dtype=np.float32) * (1.6 * intensity)
    a_tight = np.array(glow_tight, dtype=np.float32) * (1.4 * intensity)
    
    combined_alpha = np.clip(a_wide + a_med + a_tight, 0, max_alpha).astype(np.uint8)
    
    glow_rgba = np.zeros((target_h, target_w, 4), dtype=np.uint8)
    glow_rgba[:, :, 0] = glow_color[0]
    glow_rgba[:, :, 1] = glow_color[1]
    glow_rgba[:, :, 2] = glow_color[2]
    glow_rgba[:, :, 3] = combined_alpha
    
    img = Image.fromarray(glow_rgba, 'RGBA')
    
    # 3. Draw crisp white text on top
    draw = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        lw = font.getlength(line)
        lx = (target_w - lw) // 2
        ly = start_y + i * line_spacing
        draw.text((lx, ly), line, font=font, fill=(255, 255, 255, 255))
        
    return img

def main():
    print("=" * 65)
    print("  Touhou Hero of Ice Fairy - Генерация и патчинг концовкок DLC2")
    print("=" * 65)
    
    if not os.path.exists(MD_PATH):
        print(f"[ОШИБКА] Не найден файл редактора: {MD_PATH}")
        sys.exit(1)
        
    parsed = parse_md(MD_PATH)
    
    # 1. Генерация картинок
    for sec_name, items in parsed.items():
        print(f"\n[+] Обработка: {sec_name}")
        info = ENDINGS[sec_name]
        glow_color = info["glow"]
        intensity = info.get("intensity", 1.0)
        max_alpha = info.get("max_alpha", 255)
        
        ru_dir = os.path.join(WORK_DIR, sec_name, "РУССКИЙ_ПЕРЕВОД")
        en_dir = os.path.join(WORK_DIR, sec_name, "EN")
        os.makedirs(ru_dir, exist_ok=True)
        
        for item_id, ru_text in items.items():
            en_file = os.path.join(en_dir, f"{item_id}.png")
            if not os.path.exists(en_file):
                print(f"    [!] Пропуск {item_id}: нет оригинального шаблона {en_file}")
                continue
                
            orig_img = Image.open(en_file)
            tw, th = orig_img.size
            
            rendered = render_text_image(tw, th, ru_text, glow_color, intensity=intensity, max_alpha=max_alpha)
            out_file = os.path.join(ru_dir, f"{item_id}.png")
            rendered.save(out_file)
            print(f"    -> Отрендерено: {item_id}.png ({tw}x{th}) | Текст: {ru_text}")

    # 2. Патчинг в бандлы игры и Dist_Patch
    sa_dir, data_dir_name = find_game_paths(GAME_ROOT)
    if not sa_dir or not data_dir_name:
        print("[!] Не найдена папка StreamingAssets для установки в игру.")
        return

    aa_dir = os.path.join(sa_dir, "aa")
    streaming_dir = os.path.join(aa_dir, "StandaloneWindows64")
    catalog = CatalogIndex(aa_dir) if os.path.exists(os.path.join(aa_dir, "catalog.json")) else None

    patch_streaming_dir = os.path.join(GAME_ROOT, "Dist_Patch", data_dir_name, "StreamingAssets", "aa", "StandaloneWindows64")
    os.makedirs(patch_streaming_dir, exist_ok=True)

    print("\n" + "=" * 65)
    print("  Внедрение переведённых концовок в бандлы...")
    print("=" * 65)

    for sec_name, info in ENDINGS.items():
        bname = (catalog.find_bundle_for_asset(info["asset_path"]) if catalog else None) or info["bundle"]
        src_bundle = os.path.join(streaming_dir, bname)
        if not os.path.exists(src_bundle):
            print(f"[!] Бандл не найден в игре: {src_bundle}")
            continue
            
        ru_dir = os.path.join(WORK_DIR, sec_name, "РУССКИЙ_ПЕРЕВОД")
        if not os.path.exists(ru_dir):
            continue
            
        ru_files = {f[:-4]: os.path.join(ru_dir, f) for f in os.listdir(ru_dir) if f.endswith('.png')}
        
        print(f"\n-> Патчинг бандла: {bname}")
        dec, was_encrypted = load_bundle_bytes(src_bundle)
        env = UnityPy.load(io.BytesIO(dec))
        
        modified = False
        for obj in env.objects:
            if obj.type.name == 'Texture2D':
                t = obj.read()
                tname = getattr(t, 'm_Name', getattr(t, 'name', 'unnamed'))
                if tname in ru_files:
                    img_path = ru_files[tname]
                    orig_w, orig_h = t.image.size
                    with Image.open(img_path) as im:
                        im_rgba = im.convert('RGBA')
                        if im_rgba.size != (orig_w, orig_h):
                            im_rgba = im_rgba.resize((orig_w, orig_h), Image.Resampling.LANCZOS)
                        t.image = im_rgba
                        t.save()
                        modified = True
                        print(f"   [OK] Заменена текстура: {tname} ({orig_w}x{orig_h})")
                        
        if modified:
            new_dec = env.file.save(packer='lz4')
            new_out = save_bundle_bytes(new_dec, encrypt=was_encrypted, zero_pad=True)
            
            # Запись в игру
            with open(src_bundle, 'wb') as f:
                f.write(new_out)
                
            # Запись в Dist_Patch
            dst1 = os.path.join(patch_streaming_dir, bname)
            with open(dst1, 'wb') as f:
                f.write(new_out)
                
            print(f"   -> Бандл сохранён в игру и Dist_Patch!")

    print("\n" + "=" * 65)
    print("  Готово! Все концовки DLC2 успешно переведены и встроены в игру!")
    print("=" * 65)

if __name__ == "__main__":
    main()
