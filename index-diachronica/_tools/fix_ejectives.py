"""Ejectives, now that DiaSim is run with  -diacrit <extractor>/modifier-marks-reference.txt
(which defines ʼ U+02BC and ’ U+2019 as +cg; Clayton Marr, Dec 2026). README E14.
A: every DIASIM-REJECTED line containing ʼ or ’ is re-tested alone; if it parses it becomes live.
B: UNCONVERTED lines whose only obstacle was the ejective mark are converted (table T).
usage: python -I -X utf8 fix_ejectives.py <idx dir> <DiaSim dir> <marks file> <scratch dir>"""
import sys, re, os, glob, subprocess

IDX, DIASIM, MARKS, SCR = sys.argv[1:5]
os.makedirs(SCR, exist_ok=True)
CONV = os.path.join(IDX, '_tools', 'idx_convert.py')
src = open(CONV, encoding='utf-8').read().split('# ---------- parse sections ----------')[0]
sys.argv = ['x', 'unused', os.path.join(DIASIM, 'symbolDefs.csv'), os.path.join(SCR, 'conv')]
ns = {'__name__': 'idxconv'}; exec(compile(src, CONV, 'exec'), ns); ns['PROTO_CAPS'] = False
convert = ns['convert']

NOTE_A = '$   ejective mark now defined (+cg) via -diacrit modifier-marks-reference.txt; rule re-tested and live (README E14)'
NOTE_B = '$   ejective mark defined (+cg) via -diacrit modifier-marks-reference.txt (README E14)'
MED = '$   "medially" encoded as "@ __ @" (not word-initial and not word-final; @ = not a word boundary in DiaSim), per Clayton Marr'
n = [0]
def test(rule):
    n[0] += 1; c = os.path.join(SCR, 'c%d.txt' % n[0]); l = os.path.join(SCR, 'lex.txt')
    open(l, 'w', encoding='utf-8').write('a\n'); open(c, 'w', encoding='utf-8').write(rule + '\n~X\n')
    p = subprocess.run(['java', '-Dfile.encoding=UTF-8', '-cp', 'bin', 'DiachronicSimulator', '-lex', l, '-rules', c,
                        '-out', os.path.join(SCR, 'o%d' % n[0]), '-diacrit', MARKS], cwd=DIASIM,
                       capture_output=True, text=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
    out = p.stdout + p.stderr
    if 'Thank you for using DiaSim' in out and 'Exception' not in out: return None
    m = re.search(r'Exception in thread "main" [\w.]+: ([^\n]*)', out)
    return (m.group(1).strip() if m else 'error')[:120]

def conv(rw, at=False, curly=False):
    rs, _ = convert(rw); assert len(rs) == 1, rs; r = rs[0]
    if at:
        a, b = r.split(' / ', 1); r = a + ' / ' + b.replace('#', '@')
    if curly: r = r.replace('ʼ', '’')
    return r

# id : (rule, extra comment lines)
T = {
 'IDX35.1.12-1':  (lambda: conv('ts tsʼ → s tsʼ', curly=True), []),
 'IDX35.1.8-7':   (lambda: conv('tʃʼ → tsʼ / #_#', at=True, curly=True), [MED]),
 'IDX35.1.10-7':  (lambda: conv('tʃʼ → tsʼ / #_#', at=True, curly=True), [MED]),
 'IDX35.1.11-7':  (lambda: conv('tʃʼ → tsʼ / #_#', at=True, curly=True), [MED]),
 'IDX35.1.9-8':   (lambda: conv('tʃʼ → θʼ / #_#', at=True, curly=True), [MED]),
 'IDX13.4-1':     (lambda: '[-son,-cont,-delrel,+cg] > ʔ', ['$   S (plosive, E2) + ʼ written as [-son,-cont,-delrel,+cg]']),
 'IDX6.1.1-9':    (lambda: conv('e o → i u / #{k,kʼ,x}_{t,tʼ,tsʼ}'), ['$   k(ʼ), t(ʼ) expanded to {k;kʼ}, {t;tʼ}']),
 'IDX6.2.2.1-3':  (lambda: conv('ts dz tʼ tsʼ tʃʼ → s z sʼ sʼ ʃʼ'), ['$   {t,ts}ʼ expanded to tʼ tsʼ (both → sʼ)']),
}
REJ = re.compile(r'^\$ DIASIM-REJECTED \((.*)\): (.*)$')
UNC = re.compile(r'^\$ (IDX[\d.]+-\d+) UNCONVERTED \([^)]*(?:\([^)]*\)[^)]*)*\): (.*)$')
live = still = b = 0
for f in sorted(glob.glob(os.path.join(IDX, 'idx-*-cfr.txt'))):
    L = open(f, encoding='utf-8').read().split('\n'); out = []; ch = False; fn = os.path.basename(f)
    for l in L:
        m = REJ.match(l); u = UNC.match(l)
        if m and ('ʼ' in m.group(2) or '’' in m.group(2)):
            err = test(m.group(2)); ch = True
            if err is None: out += [NOTE_A, m.group(2)]; live += 1; print('LIVE', fn, '|', m.group(2))
            else: out.append('$ DIASIM-REJECTED (%s): %s' % (err, m.group(2))); still += 1; print('REJ ', fn, '|', err, '|', m.group(2))
            continue
        if u and u.group(1) in T:
            mk, extra = T[u.group(1)]; r = mk(); err = test(r); ch = True; b += 1
            out += ['$ %s: %s' % (u.group(1), u.group(2)), NOTE_B] + extra
            out.append(r if err is None else '$ DIASIM-REJECTED (%s): %s' % (err, r))
            print('B   ', fn, '|', u.group(1), '|', r, '|', err or 'OK'); continue
        out.append(l)
    if ch: open(f, 'w', encoding='utf-8').write('\n'.join(out))
print('A: now live', live, 'still rejected', still, '| B converted', b, 'of', len(T))
