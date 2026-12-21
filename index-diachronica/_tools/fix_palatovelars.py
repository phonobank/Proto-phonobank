"""IE palatovelars -> proper palatals (per Clayton Marr, Dec 2026):
  ḱ / k̂ -> c ;  ǵ ɡ́ ĝ -> ɟ ;  ǵʰ ǵʱ ɡ́ʰ ɡ́ʱ ĝʰ ... -> ɟʰ  (DiaSim has no ɟʱ).
Applied to rule text only (live rules and DIASIM-REJECTED lines); verbatim Index comments untouched.
Each changed DIASIM-REJECTED rule is re-tested alone in DiaSim; if it now parses it becomes live.
usage: python -I -X utf8 fix_palatovelars.py <idx dir> <DiaSim dir> <scratch dir>"""
import sys, re, os, glob, unicodedata, subprocess

IDX, DIASIM, SCR = sys.argv[1:4]
os.makedirs(SCR, exist_ok=True)
NOTE = '$   IE palatovelar(s) written as palatals c ɟ ɟʰ in the rule (per Clayton Marr; see README E13)'

def pal(s):
    s = unicodedata.normalize('NFD', s)
    s = re.sub(r'[gɡ][́̂][ʰʱ]', 'ɟʰ', s)
    s = re.sub(r'[gɡ][́̂]', 'ɟ', s)
    s = re.sub(r'k[́̂]', 'c', s)
    return unicodedata.normalize('NFC', s)

def test(rule, n):
    c = os.path.join(SCR, 'c%d.txt' % n); l = os.path.join(SCR, 'lex.txt')
    open(l, 'w', encoding='utf-8').write('a\n')
    open(c, 'w', encoding='utf-8').write(rule + '\n~X\n')
    p = subprocess.run(['java', '-Dfile.encoding=UTF-8', '-cp', 'bin', 'DiachronicSimulator', '-lex', l,
                        '-rules', c, '-out', os.path.join(SCR, 'o%d' % n), '-diacrit'],
                       cwd=DIASIM, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = p.stdout + p.stderr
    if 'Thank you for using DiaSim' in out: return None
    m = re.search(r'Exception in thread "main" [\w.]+: (.*)', out)
    return (m.group(1).strip() if m else 'unknown DiaSim error')

REJ = re.compile(r'^\$ DIASIM-REJECTED \((.*)\): (.*)$')
n = 0
for f in sorted(glob.glob(os.path.join(IDX, 'idx-*-cfr.txt'))):
    L = open(f, encoding='utf-8').read().split('\n'); out = []; ch = False
    for l in L:
        m = REJ.match(l)
        if not l.startswith('$') and l.strip() and pal(l) != unicodedata.normalize('NFC', l):
            out += [NOTE, pal(l)]; ch = True; print('LIVE-REMAPPED', os.path.basename(f), pal(l)); continue
        if m and pal(m.group(2)) != unicodedata.normalize('NFC', m.group(2)):
            n += 1; r = pal(m.group(2)); err = test(r, n); ch = True
            out.append(NOTE)
            if err is None:
                out.append(r); print('NOW LIVE', os.path.basename(f), '|', r)
            else:
                out.append('$ DIASIM-REJECTED (%s): %s' % (err, r)); print('STILL REJ', os.path.basename(f), '|', err, '|', r)
            continue
        out.append(l)
    if ch: open(f, 'w', encoding='utf-8').write('\n'.join(out))
