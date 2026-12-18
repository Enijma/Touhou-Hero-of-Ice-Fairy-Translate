import os
import sys
import json
import re

sys.stdout.reconfigure(encoding='utf-8')

transcript_path = r'C:\Users\Kvinly\.gemini\antigravity-ide\brain\76587336-e85e-47e2-8451-d13cbb83e26f\.system_generated\logs\transcript_full.jsonl'

raw_chunks = []
with open(transcript_path, 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if i in [9, 11, 13, 15]:
            data = json.loads(line)
            raw_chunks.append(data.get('content', ''))

full_original = ''
for chunk in raw_chunks:
    for l in chunk.splitlines():
        m = re.match(r'^\s*\d+:\s?(.*)$', l)
        if m:
            full_original += m.group(1) + '\n'

entry_pattern = re.compile(
    r'### Строка\s+(\d+)[^\n]*\n- \*\*CN:\*\*\s*`([^`]*)`\n- \*\*EN:\*\*\s*`([^`]*)`\n- \*\*RU:\*\*\s*(.*?)(?=\n### Строка|\n## |\Z)',
    re.DOTALL
)
opt_pattern = re.compile(
    r'- \*\*Вариант ([A-D]):\*\*\n\s+- \*\*CN:\*\*\s*`([^`]*)`\n\s+- \*\*EN:\*\*\s*`([^`]*)`\n\s+- \*\*RU:\*\*\s*(.*)',
    re.UNICODE
)

original_data = {}
for m in entry_pattern.finditer(full_original):
    row = int(m.group(1))
    cn = m.group(2)
    en = m.group(3)
    body = m.group(4)
    opts = {}
    for om in opt_pattern.finditer(body):
        letter = om.group(1)
        opt_cn = om.group(2)
        opt_en = om.group(3)
        opts[letter] = {'cn': opt_cn, 'en': opt_en}
    original_data[row] = {'cn': cn, 'en': en, 'opts': opts}

print(f"Extracted original EN texts for {len(original_data)} rows.")

# Save original_data as json for update_dlc_04_file.py
out_json = os.path.join(os.path.dirname(__file__), "dlc_04_original_en.json")
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(original_data, f, ensure_ascii=False, indent=2)

print(f"Saved to {out_json}")
