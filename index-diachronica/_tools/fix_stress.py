"""Stress mark ” (Clayton Marr, Dec 2026; README E19): re-convert UNCONVERTED lines whose only reason was '”' with
the updated idx_convert (” = +prim on the next vowel). Converted lines become live rules (each tested alone in DiaSim;
failures kept as DIASIM-REJECTED); lines that still fail get their reason updated. Lines with a prose note are left.
(Former docstring of fix_paths follows for the shared helpers.)
Index path lines `a → b → c [/ env]` (Clayton Marr, Dec 2026; README E18): one rule per step, in order, each with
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
UNC = re.compile(r"^\$ (IDX[\d.]+-\d+) UNCONVERTED \(contains '”'\): (.*)$")
DASH = '  [— in the Index: belongs with the preceding note]'
stats = {'converted': 0, 'still': 0, 'note': 0, 'rules': 0, 'rejected': 0}
for f in sorted(glob.glob(os.path.join(IDX, 'idx-*-cfr.txt'))):
    txt = open(f, encoding='utf-8').read(); L = txt.split('\n'); out = []; ch = False; fn = os.path.basename(f)[4:-8]
    ns['PROTO_CAPS'] = bool(re.search(r'^\$ IDX\S+.*\*[A-Z]', txt, re.M))
    for l in L:
        m = UNC.match(l)
        if not m: out.append(l); continue
        rid, orig = m.groups()
        if re.search(r'\([^()]*[a-z]{3,}', orig) or re.search(r'k[xχ]', orig) and '→' in orig and re.search(r'[xχ]k', orig):
            out.append(l); stats['note'] += 1; print('LEAVE', fn, rid, '|', orig); continue
        try:
            rules, dash = convert(orig)
        except ns['Fail'] as e:
            out.append('$ %s UNCONVERTED (%s): %s' % (rid, e, orig)); ch = ch or out[-1] != l; stats['still'] += 1
            print('STILL', fn, rid, '|', e, '|', orig); continue
        if fn.startswith('37.2'):   # Siouan lists: kx is a cluster (cf. x → ∅ / k_), not the affricate k͡x (E3)
            rules = [r.replace('k͡x', 'k x') for r in rules]
        lines = []
        for r0 in rules:
          parts = [r0]
          if ok(r0) and '{' in r0.split(' > ')[0] and '[' in r0.split(' > ')[0]:   # E17: split in member order
            mi = re.fullmatch(r'\{(.*?)\} > \{(.*?)\}( / .*)?', r0)
            if mi: parts = ['%s > %s%s' % (a, b, mi.group(3) or '') for a, b in zip(mi.group(1).split(';'), mi.group(2).split(';'))]
          for r in parts:
            e = ok(r); lines.append(r if e is None else '$ DIASIM-REJECTED (%s): %s' % (e, r))
            stats['rules'] += 1; stats['rejected'] += e is not None
        out += ['$ %s: %s%s' % (rid, orig, DASH if dash and DASH not in orig else '')] + lines
        ch = True; stats['converted'] += 1
        print('CONV', fn, rid, '|', orig, '=>', ' || '.join(lines))
    if ch and APPLY: open(f, 'w', encoding='utf-8').write('\n'.join(out))
print(stats)
