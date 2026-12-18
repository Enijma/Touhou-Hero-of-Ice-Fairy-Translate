import sys, re

sys.stdout.reconfigure(encoding='utf-8')

with open(r'Translation_Work\edit\04_Комиксы_и_Музыка.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()

current_head = ''
long_lines = []

for line in lines:
    line_clean = line.strip()
    if line_clean.startswith('### [COMIC]'):
        current_head = line_clean
    elif line_clean.startswith('- **RU:**'):
        ru_val = line_clean[len('- **RU:**'):].strip()
        frames = ru_val.split('^')
        for f_idx, frame in enumerate(frames):
            sublines = frame.split('@')
            for s_idx, sub in enumerate(sublines):
                txt = re.sub(r'^\d+', '', sub)
                if len(txt) > 36:
                    long_lines.append((current_head, f_idx + 1, s_idx + 1, len(txt), txt, frame))

print(f"Total lines > 36 characters: {len(long_lines)}")
for head, f_idx, s_idx, length, txt, full_frame in long_lines:
    print(f"\n{head} (Frame {f_idx}, Sub {s_idx}, len={length}):")
    print(f"  TXT:  {txt}")
    print(f"  FULL: {full_frame}")
