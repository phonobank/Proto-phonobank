"""Group C (DiaSim: no disjunction + feature matrix in the INPUT): split a rule into one rule per disjunct, in the
original order, when the members cannot interact (Clayton Marr, Dec 2026; README E17). Conservative test, per
ordered pair of members (i before j):
  - bleeding: input_i and input_j can match overlapping material (some alignment with all overlapping positions
    compatible);
  - feeding: a segment of output_i (for matrix outputs: input_i's matrix overridden by the output) is compatible
    with a segment of input_j or of the shared environment; a deletion (∅ output) counts as feeding whenever
    there is an environment or another member has a multi-segment input.
Any such pair -> left alone (reported as INTERACT). Otherwise the split rules are tested in DiaSim and written
(bare) only if all parse.
--force (Clayton Marr, Dec 2026; the standing policy): split EVERY such rule in member order - first disjunct = first
rule, and so on ("the closest thing to inferring an order"), skipping the interaction test. Members whose own rule
still fails in DiaSim are kept as individual DIASIM-REJECTED lines; rules with leftover prose are skipped.
usage: python -I -X utf8 split_c_rules.py <idx dir> <DiaSim dir> <marks> <symbols> <scratch> [--apply] [--force]"""
import sys, os, re, glob, subprocess, unicodedata
IDX, DS, M, SY, SCR = sys.argv[1:6]; APPLY = '--apply' in sys.argv; FORCE = '--force' in sys.argv; os.makedirs(SCR, exist_ok=True)
FEATS = None; PH = {}
for i, l in enumerate(open(SY, encoding='utf-8')):
    r = l.rstrip('\n').split(',')
    if i == 0: FEATS = r[1:]; continue
    PH[r[0]] = {f: v for f, v in zip(FEATS, r[1:]) if v in '+-'}
MARK = {}
for l in open(M, encoding='utf-8'):
    if l.startswith('$') or '=' not in l: continue
    k, v = l.split('=', 1); k = k.strip() or k[:1]; v = v.split('$')[0].strip()
    MARK[k] = {x[1:]: x[0] for x in v.split(',') if x and x[0] in '+-'}
def phone(s):
    s = unicodedata.normalize('NFC', s)
    for n in range(len(s), 0, -1):
        if s[:n] in PH:
            d = dict(PH[s[:n]]); rest = s[n:]
            while rest:
                for k in sorted(MARK, key=len, reverse=True):
                    if rest.startswith(k): d.update(MARK[k]); rest = rest[len(k):]; break
                else: return None
            return d
    return None
def seg(t):   # -> feature dict (partial for matrices), '#', '@', or None (unknown)
    if t in ('#', '@'): return t
    if t.startswith('[') and t.endswith(']'):
        return {x[1:]: x[0] for x in t[1:-1].split(',') if x and x[0] in '+-'}
    return phone(t)
def compat(a, b):
    if a is None or b is None: return True          # unknown -> assume interaction
    if isinstance(a, str) or isinstance(b, str): return a == b
    return all(b.get(f, v) == v for f, v in a.items())
def toks(s): return [t for t in s.split(' ') if t and t not in ('(', ')')]
def overlap(A, B):
    for off in range(-len(B) + 1, len(A)):
        if all(compat(A[k], B[k - off]) for k in range(max(0, off), min(len(A), off + len(B)))): return True
    return False
def split_disj(s):
    s = s.strip(); assert s.startswith('{') and s.endswith('}'); out, d, cur = [], 0, ''
    for ch in s[1:-1]:
        if ch in '[{': d += 1
        if ch in ']}': d -= 1
        if ch == ';' and d == 0: out.append(cur); cur = ''
        else: cur += ch
    return out + [cur]
REJ = re.compile(r'^\$ DIASIM-REJECTED \((As of August 2023[^)]*)\): (.*)$')
n = [0]
def ok(rule):
    n[0] += 1; c = os.path.join(SCR, 's%d.txt' % n[0]); open(c, 'w', encoding='utf-8').write(rule + '\n~X\n')
    p = subprocess.run(['java', '-Dfile.encoding=UTF-8', '-cp', 'bin', 'DiachronicSimulator', '-lex', os.path.join(SCR, 'lex.txt'),
                        '-rules', c, '-out', c[:-4] + '_o', '-diacrit', M, '-symbols', SY], cwd=DS, capture_output=True,
                       text=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
    o = p.stdout + p.stderr
    if 'Thank you for using DiaSim' in o and 'Exception' not in o: return None
    m = re.search(r'Exception in thread "main" [\w.]+: ([^\n]*)', o); return (m.group(1) if m else 'error')[:100]
open(os.path.join(SCR, 'lex.txt'), 'w', encoding='utf-8').write('a\n')
for f in sorted(glob.glob(os.path.join(IDX, 'idx-*-cfr.txt'))):
    L = open(f, encoding='utf-8').read().split('\n'); ch = False; fn = os.path.basename(f)[4:-8]
    for i, l in enumerate(L):
        m = REJ.match(l)
        if not m: continue
        rule = m.group(2); inp, rest = rule.split(' > ', 1)
        out, env = (rest.split(' / ', 1) + [None])[:2]
        ins, outs = split_disj(inp), split_disj(out)
        if len(ins) != len(outs): print('SKIP-SHAPE', fn, '|', rule); continue
        I = [[seg(t) for t in toks(x)] for x in ins]
        ENV = [seg(t) for t in toks(re.sub(r'[{};]', ' ', env))] if env else []
        def res(k):
            o = outs[k].strip()
            if o == '∅': return []
            if o.startswith('[') and len(I[k]) == 1 and isinstance(I[k][0], dict):
                d = dict(I[k][0]); d.update(seg(o)); return [d]
            return [seg(t) for t in toks(o)]
        why = []
        for a in range(len(ins)):
            for b in range(len(ins)):
                if a == b: continue
                if a < b and overlap(I[a], I[b]): why.append('inputs overlap: %s / %s' % (ins[a], ins[b]))
                R = res(a)
                if outs[a].strip() == '∅' and (env or any(len(x) > 1 for x in I)): why.append('deletion %s may feed' % ins[a])
                if any(compat(r, s) for r in R for s in I[b]): why.append('output of %s may feed input %s' % (ins[a], ins[b]))
            if any(compat(r, s) for r in res(a) for s in ENV if not isinstance(s, str)): why.append('output of %s may feed the environment' % ins[a])
        if re.search(r'\( [a-z] [a-z] ', rule): print('SKIP-PROSE', fn, '|', rule); continue
        if why and not FORCE:
            print('INTERACT', fn, '|', rule, '|', '; '.join(sorted(set(why)))[:200]); continue
        new = ['%s > %s%s' % (x.strip(), y.strip(), (' / ' + env) if env else '') for x, y in zip(ins, outs)]
        errs = [ok(r) for r in new]
        if any(errs) and not FORCE: print('SPLIT-FAILS', fn, '|', new, '|', [e for e in errs if e]); continue
        lines = [r if e is None else '$ DIASIM-REJECTED (%s): %s' % (e, r) for r, e in zip(new, errs)]
        print('SPLIT', fn, '|', rule, '=>', ' || '.join(lines))
        if APPLY: L[i] = '\n'.join(lines); ch = True
    if ch: open(f, 'w', encoding='utf-8').write('\n'.join(L))
