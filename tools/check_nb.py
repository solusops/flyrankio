import json, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
for f in sys.argv[1:]:
    nb = json.load(open(f, encoding='utf-8'))
    errs, txts = [], []
    for i, c in enumerate(nb['cells']):
        for o in c.get('outputs', []):
            if o.get('output_type') == 'error':
                errs.append((i, o.get('ename'), (o.get('evalue') or '')[:200]))
            if o.get('output_type') == 'stream':
                txts.append((i, ''.join(o.get('text', []))[:500]))
    print(f"== {f}: errors={errs}")
    for i, t in txts:
        t = t.strip()
        if t:
            print(f"  cell[{i}] {t[:400]!r}")
