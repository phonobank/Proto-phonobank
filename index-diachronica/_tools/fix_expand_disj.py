"""Expand a disjunction inside a longer all-phone input into whole alternatives (Clayton Marr, Dec 2026):
{b;v} j > d͡ʒ  ->  {b j;v j} > {d͡ʒ;d͡ʒ}. Several disjunctions -> every combination. Applies to DIASIM-REJECTED
lines whose input mixes a {..;..} with other segments and whose output has no disjunction; each result is
tested alone in DiaSim and made live (bare) if it parses.
usage: python -I -X utf8 fix_expand_disj.py <idx dir> <DiaSim dir> <marks> <symbols> <scratch>"""
import sys, os, re, glob, itertools, subprocess
IDX, DS, M, SY, SCR = sys.argv[1:6]; os.makedirs(SCR, exist_ok=True)
LEX = os.path.join(SCR, 'lex.txt'); open(LEX, 'w', encoding='utf-8').write('a\n')
REJ = re.compile(r'^\$ DIASIM-REJECTED \((.*)\): (.*)$')
n = [0]
def ok(rule):
    n[0] += 1; c = os.path.join(SCR, 'x%d.txt' % n[0]); open(c, 'w', encoding='utf-8').write(rule + '\n~X\n')
    p = subprocess.run(['java', '-Dfile.encoding=UTF-8', '-cp', 'bin', 'DiachronicSimulator', '-lex', LEX, '-rules', c,
                        '-out', c[:-4] + '_o', '-diacrit', M, '-symbols', SY], cwd=DS, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
    out = p.stdout + p.stderr
    if 'Thank you for using DiaSim' in out and 'Exception' not in out: return None
    m = re.search(r'Exception in thread "main" [\w.]+: ([^\n]*)', out); return (m.group(1) if m else 'error')[:120]
def expand(rule):
    inp, rest = rule.split(' > ', 1)
    out, env = (rest.split(' / ', 1) + [None])[:2]
    toks = inp.split(' ')
    if len(toks) < 2 or not any(t.startswith('{') for t in toks) or '{' in out or '[' in inp: return None
    if not all((t.startswith('{') and t.endswith('}')) or '{' not in t for t in toks): return None
    opts = [t[1:-1].split(';') if t.startswith('{') else [t] for t in toks]
    alts = [' '.join(c) for c in itertools.product(*opts)]
    r = '{%s} > {%s}' % (';'.join(alts), ';'.join([out] * len(alts)))
    return r + (' / ' + env if env else '')
for f in sorted(glob.glob(os.path.join(IDX, 'idx-*-cfr.txt'))):
    L = open(f, encoding='utf-8').read().split('\n'); ch = False
    for i, l in enumerate(L):
        m = REJ.match(l)
        if not m: continue
        r = expand(m.group(2))
        if not r: continue
        err = ok(r)
        if err is None: L[i] = r; ch = True; print('LIVE', os.path.basename(f), '|', m.group(2), '=>', r)
        else: print('FAIL', os.path.basename(f), '|', r, '|', err)
    if ch: open(f, 'w', encoding='utf-8').write('\n'.join(L))
