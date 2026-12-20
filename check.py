"""Kiểm bản dịch strings/*.json so với en.json: đủ khoá, đủ phần tử, giữ chỗ thay {…}, thẻ HTML và đường link."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

S = Path(__file__).parent / 'strings'
en = json.loads((S / 'en.json').read_text())
marks = lambda s: Counter(re.findall(r'\{\w+\}|</?\w+[^>]*>', s))
bad = 0
for f in sorted(S.glob('*.json')):
    if f.name.startswith('_') or f.name == 'en.json':
        continue
    d = json.loads(f.read_text())
    errs = []
    if set(d) != set(en):
        errs.append(f'khoá khác: thiếu {set(en) - set(d)}, thừa {set(d) - set(en)}')
    for k, v in en.items():
        w = d.get(k)
        pairs = list(zip(v, w)) if isinstance(v, list) and isinstance(w, list) else [(v, w)]
        if isinstance(v, list) and (not isinstance(w, list) or len(w) != len(v)):
            errs.append(f'{k}: số phần tử khác')
            continue
        for i, (a, b) in enumerate(pairs):
            if not isinstance(b, str):
                errs.append(f'{k}[{i}]: không phải chữ')
            elif marks(a) != marks(b):
                errs.append(f'{k}[{i}]: chỗ thay hoặc thẻ khác: {dict(marks(a) - marks(b))} / {dict(marks(b) - marks(a))}')
            elif f.name != 'vi.json' and len(a) > 25 and a == b:
                errs.append(f'{k}[{i}]: chưa dịch')
    print(f.name, 'ổn' if not errs else '\n  ' + '\n  '.join(errs))
    bad += len(errs)
sys.exit(1 if bad else 0)
