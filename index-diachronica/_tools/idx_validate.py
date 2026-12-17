"""Run every minicascade through DiaSim's parser; comment out rejected rules (bisection) until each file parses.
usage: python -I -X utf8 idx_validate.py <dir> <workers>"""
import sys, os, subprocess, glob, re, concurrent.futures as cf, json
D, W = sys.argv[1], int(sys.argv[2])
S = os.path.dirname(os.path.abspath(__file__))
DIASIM = r'C:\Users\clayton\Desktop\Research\DiaSim'
# modifier marks incl. ejective ʼ ’ = +cg (README E14); passed to -diacrit
MARKS = os.path.join(os.path.dirname(os.path.dirname(S)), 'modifier-marks-reference.txt')
# gamma symbolDefs.csv + k͡p (README E15); passed to -symbols
SYMBOLS = os.path.join(os.path.dirname(os.path.dirname(S)), 'symbolDefs-index-diachronica.csv')
LEX = os.path.join(S, 'idx_triv_lex.txt')
open(LEX, 'w', encoding='utf-8').write('a\n')
RUNS = os.path.join(S, 'runs', 'idxv')
os.makedirs(RUNS, exist_ok=True)
cnt = [0]

def ok(text, tag):
    import uuid
    p = os.path.join(RUNS, '%s_%s.txt' % (tag, uuid.uuid4().hex[:10]))
    open(p, 'w', encoding='utf-8').write(text)
    r = subprocess.run(['java', '-Dfile.encoding=UTF-8', '-cp', 'bin', 'DiachronicSimulator', '-lex', LEX,
                        '-rules', p, '-out', p[:-4] + '_o', '-diacrit', MARKS, '-symbols', SYMBOLS], cwd=DIASIM, capture_output=True,
                       text=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL, timeout=300)
    out = r.stdout + r.stderr
    if 'Exception' in out or 'Error' in out:
        m = re.search(r'(?:Exception|Error)[^:\n]*:([^\n]*)', out)
        return False, (m.group(1).strip() if m else 'error')[:120]
    return True, ''

def check(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    tag = re.sub(r'[^A-Za-z0-9]', '_', os.path.basename(path))[:60]
    rejected = 0
    while True:
        good, msg = ok('\n'.join(lines), tag)
        if good: break
        ri = [i for i, l in enumerate(lines) if l.strip() and not l.startswith('$') and not l.startswith('~')]
        if not ri: break
        lo, hi = 1, len(ri)   # smallest prefix length that fails
        while lo < hi:
            mid = (lo + hi) // 2
            pre = [l for l in lines[:ri[mid-1]+1] if not l.startswith('~')]
            g, _ = ok('\n'.join(pre), tag)
            if g: lo = mid + 1
            else: hi = mid
        bad = ri[lo-1]
        _, m2 = ok('\n'.join([l for l in lines[:bad+1] if not l.startswith('~')]), tag)
        lines[bad] = '$ DIASIM-REJECTED (%s): %s' % (m2 or msg, lines[bad])
        rejected += 1
    open(path, 'w', encoding='utf-8').write('\n'.join(lines))
    return os.path.basename(path), rejected

files = sorted(glob.glob(os.path.join(D, 'idx-*-cfr.txt')))
res = {}
with cf.ThreadPoolExecutor(W) as ex:
    for name, rej in ex.map(check, files):
        res[name] = rej
json.dump(res, open(os.path.join(D, '_validation.json'), 'w'), indent=1)
print('files', len(res), 'rejected rules', sum(res.values()), 'files with rejections', sum(1 for v in res.values() if v))
