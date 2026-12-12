import json, glob, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
paths = sys.argv[1:] or sorted(glob.glob('ml-track/notebooks/*.ipynb') + glob.glob('ml-track/work/notebooks/*.ipynb'))
for f in paths:
    nb = json.load(open(f, encoding='utf-8'))
    print('===', f, 'cells', len(nb['cells']))
    for i, c in enumerate(nb['cells']):
        src = ''.join(c.get('source', [])).strip()
        if src:
            print(f"--[{i} {c['cell_type']}]", src[:900].replace('\n', ' | '))
