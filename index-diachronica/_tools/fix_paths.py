"""Index path lines `a → b → c [/ env]` (Clayton Marr, Dec 2026; README E18): one rule per step, in order, each with
the line's environment:  j → dʒ → ʒ / #_  ->  j > d͡ʒ / # __  +  d͡ʒ > ʒ / # __ .
Lines whose steps have unbalanced brackets (an arrow inside parentheses, e.g. `ew (→ øj) → yj`) are skipped.
Only UNCONVERTED lines with reason "not exactly one arrow (chain or prose)" whose every step converts cleanly with
idx_convert.convert(); each rule is tested alone in DiaSim and kept as its own DIASIM-REJECTED line if it fails.
usage: python -I -X utf8 fix_paths.py <idx dir> <DiaSim dir> <marks> <symbols> <scratch> [--apply]"""
import sys, os, re, glob, subprocess
IDX, DS, M, SY, SCR = sys.argv[1:6]; APPLY = '--apply' in sys.argv; os.makedirs(SCR, exist_ok=True)
CONV = os.path.join(IDX, '_tools', 'idx_convert.py')
src = open(CONV, encoding='utf-8').read().split('# ---------- parse sections ----------')[0]
sys.argv = ['x', 'unused', SY, os.path.join(SCR, 'conv')]
ns = {'__name__': 'idxconv'}; exec(compile(src, CONV, 'exec'), ns); ns['PROTO_CAPS'] = False
convert = ns['convert']
LEX = os.path.join(SCR, 'lex.txt'); open(LEX, 'w', encoding='utf-8').write('a\n')
n = [0]
def ok(rule):
    n[0] += 1; c = os.path.join(SCR, 'p%d.txt' % n[0]); open(c, 'w', encoding='utf-8').write(rule + '\n~X\n')
    p = subprocess.run(['java', '-Dfile.encoding=UTF-8', '-cp', 'bin', 'DiachronicSimulator', '-lex', LEX, '-rules', c,
                        '-out', c[:-4] + '_o', '-diacrit', M, '-symbols', SY], cwd=DS, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
    o = p.stdout + p.stderr
    if 'Thank you for using DiaSim' in o and 'Exception' not in o: return None
    m = re.search(r'Exception in thread "main" [\w.]+: ([^\n]*)', o); return (m.group(1) if m else 'error')[:120]
UNC = re.compile(r'^\$ (IDX[\d.]+-\d+) UNCONVERTED \(not exactly one arrow \(chain or prose\)\): (.*)$')
NOTE_OK = {'IDX7.13-6'}   # notes that do not restrict the rule -> comment line (as Laze 36.3.1.1-12)
EXPAND = {'{t;d} t > t͡s t': '{t t;d t} > {t͡s t;t͡s t}', '{d;k} w > ɡʷ': '{d w;k w} > {ɡʷ;ɡʷ}'}   # E16
DASH = '  [— in the Index: belongs with the preceding note]'
stats = {'converted': 0, 'skipped': 0, 'rules': 0, 'rejected': 0}
for f in sorted(glob.glob(os.path.join(IDX, 'idx-*-cfr.txt'))):
    L = open(f, encoding='utf-8').read().split('\n'); out = []; ch = False; fn = os.path.basename(f)[4:-8]
    for l in L:
        m = UNC.match(l)
        if not m: out.append(l); continue
        rid, orig = m.groups(); body = orig.strip()
        dash = body.startswith('—'); body = body.lstrip('— ').strip()
        note = None; mn = re.search(r'\s*\(([^()]*[a-z]{3,}[^()]*)\)\s*$', body)
        if mn:
            if rid not in NOTE_OK:   # a note limiting where/how the change applies: stays UNCONVERTED (E10)
                out.append(l); stats['skipped'] += 1; print('SKIP-NOTE', fn, rid, '|', orig); continue
            note = mn.group(1); body = body[:mn.start()].strip()
        core, env = (body.split(' / ', 1) + [None])[:2] if ' / ' in body else ((body.split('/', 1) + [None])[:2] if '/' in body else (body, None))
        stages = [s.strip() for s in core.split('→')]
        bal = lambda x: all(x.count(o) == x.count(c) for o, c in ('()', '[]', '{}'))
        if len(stages) < 3 or any(not s for s in stages) or not all(bal(s) for s in stages) or (env and not bal(env)):
            out.append(l); stats['skipped'] += 1; print('SKIP', fn, rid, '|', orig); continue
        rules = []
        try:
            for a, b in zip(stages, stages[1:]):
                rs, _ = convert('%s → %s%s' % (a, b, (' / ' + env) if env else ''))
                rules += [EXPAND.get(r, r) for r in rs]
        except Exception as e:
            out.append(l); stats['skipped'] += 1; print('SKIP', fn, rid, '|', orig, '|', e); continue
        lines = []
        for r in rules:
            e = ok(r); lines.append(r if e is None else '$ DIASIM-REJECTED (%s): %s' % (e, r))
            stats['rules'] += 1; stats['rejected'] += e is not None
        out += ['$ %s: %s%s' % (rid, orig, DASH if dash else '')] + (['$   NOTE in the Index line, removed from the rule: (%s)' % note] if note else []) + lines; ch = True; stats['converted'] += 1
        print('CONV', fn, rid, '|', orig, '=>', ' || '.join(lines))
    if ch and APPLY: open(f, 'w', encoding='utf-8').write('\n'.join(out))
print(stats)
