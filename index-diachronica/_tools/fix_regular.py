import sys, os, re, glob
CONV, SYM, D = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(CONV, encoding='utf-8').read().split('# ---------- parse sections')[0]
sys.argv = ['x', 'unused', SYM, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runs', 'fixreg_out')]
G = {'__name__': 'conv'}; exec(src, G)
# Notes that still describe a regular development (exceptions, or extra occurrences elsewhere): convert in full.
FULL = ['IDX17.7.2.3-6', 'IDX16.1.1-7', 'IDX16.1.2-8', 'IDX16.1.3-8', 'IDX16.1.4-7', 'IDX16.1.5-3',
        'IDX17.7.2.3-18', 'IDX17.7.2.1.10-31', 'IDX15.2.6-16', 'IDX15.2.8-16']
# Notes that limit only part of the rule: the regular part only.
PART = {
 'IDX17.12.1.1.2-35': ('p b → b w: "the latter" (b → w) is irregular', ['p > b / [+syl] __ l [+syl]']),
 'IDX17.12.1.1.2-36': ('{kl,ɡl} → ʎ: "the latter" (ɡl) is irregular', ['k l > ʎ / [+syl] __ [+syl]']),
 'IDX17.12.1.1.6-62': ('_s{C,#}: "the latter" (_s#) in polysyllables only', ['k > ∅ / __ s [-syl]']),
}
done = []
for f in sorted(glob.glob(os.path.join(D, 'idx-*-cfr.txt'))):
    L = open(f, encoding='utf-8').read().split('\n'); out = []; ch = False
    G['PROTO_CAPS'] = any(re.search(r'\*[A-Z]', l) for l in L if l.startswith('$ IDX'))
    for l in L:
        m = re.match(r'\$ (IDX[0-9.]+-\d+) UNCONVERTED \(Index note limits where or how regularly the change applies\): (.*)$', l)
        if m and m.group(1) in FULL:
            rules, _ = G['convert'](m.group(2))
            if len(rules) > 1: out.append('$   (alternative environments split into %d rules, E4)' % len(rules))
            out += rules; ch = True; done.append((m.group(1), rules)); continue
        if m and m.group(1) in PART:
            why, rules = PART[m.group(1)]
            out.append('$   (only the regular part converted; left out: %s)' % why)
            out += rules; ch = True; done.append((m.group(1), rules)); continue
        out.append(l)
    if ch: open(f, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
for d in done: print(d)
print(len(done), 'of', len(FULL) + len(PART))
