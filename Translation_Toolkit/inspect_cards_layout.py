import asyncio
import os
import sys
import winocr
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')

async def inspect_cards(folder_path, prefix):
    print(f"=== {prefix} ===")
    for f in sorted(os.listdir(folder_path)):
        if not f.endswith('.png'): continue
        p = os.path.join(folder_path, f)
        img = Image.open(p)
        title_crop = img.crop((40, 1080, 2460, 1310))
        desc_crop = img.crop((40, 1315, 2460, 1900))
        res_t = await winocr.recognize_pil(title_crop, lang='en')
        res_d = await winocr.recognize_pil(desc_crop, lang='en')
        t_text = ' '.join(l.text for l in res_t.lines)
        print(f"[{f}]")
        print(f"  TITLE: {t_text}")
        print(f"  DESC: {' // '.join(l.text for l in res_d.lines)}")
        print()

async def main():
    await inspect_cards(r"Translation_Work\08_Обучающие_карточки_Ракета_PNG\EN", "08_РАКЕТА")
    await inspect_cards(r"Translation_Work\07_Окна_механик_DLC_PNG\EN", "07_DLC")

asyncio.run(main())
