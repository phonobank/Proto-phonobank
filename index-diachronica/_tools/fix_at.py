"""Make live the Index rules whose only obstacle was 'not word-initial / not word-final / medial'.
DiaSim '@' = not a word boundary (per Clayton Marr): ! _#  -> __ @ ;  ! #_ -> @ __ ; medial -> @ __ @.
Each rule is run through idx_convert.convert() with '#' standing where '@' goes, then '#' -> '@'.
usage: python -I -X utf8 fix_at.py <idx dir> <idx_convert.py> <symbolDefs.csv> <scratch out> [--dry]"""
import sys, re, os, glob

IDX, CONV, SYMDEFS, SCR = sys.argv[1:5]
DRY = '--dry' in sys.argv
src = open(CONV, encoding='utf-8').read().split('# ---------- parse sections ----------')[0]
sys.argv = ['x', 'unused', SYMDEFS, SCR]
ns = {'__name__': 'idxconv'}
exec(compile(src, CONV, 'exec'), ns)
convert = ns['convert']; ns['PROTO_CAPS'] = False

NF = '"! _#" (not word-final) encoded as "__ @" (@ = not a word boundary in DiaSim), per Clayton Marr'
NI = '"! #_" (not word-initial) encoded as "@ __" (@ = not a word boundary in DiaSim), per Clayton Marr'
MD = '"medial" encoded as "@ __ @" (not word-initial and not word-final; @ = not a word boundary in DiaSim), per Clayton Marr'

# id : (rewritten rule with # where @ goes, encoding note, Index note removed from the rule or None)
T = {
 'IDX10.2.2-11':     ('k → h / _#', NF, None),
 'IDX10.2.6.3-2':    ('h → ∅ / _#', NF, '(some exceptions)'),
 'IDX10.3.10.1-4':   ('r → l / _#', NF, None),
 'IDX10.3.10.2-5':   ('r → l / _#', NF, None),
 'IDX12.2.1.4-3':    ('q qʷ → qː qʷː / #_', NI, None),
 'IDX14.3.1-17':     ('ɨ ʉ → ∅ ∅ / _#', NF, None),
 'IDX17.7.3.1-114':  ('hw → ∅ / #_', NI, None),
 'IDX34.6-11':       ('ts → dz / #_', NI, None),
 'IDX37.2.4-8':      ('k → ɡ / V[+nas]_#', NF, None),
 'IDX40.2-3':        ('h → ∅ / #_', NI, None),
 'IDX43.2-3':        ('i → j / h_#', NF, None),
 'IDX6.2.2.1.18-3':  ('aː → oː / _#', NF, None),
 'IDX6.2.2.1.6-33':  ('aː → a / _#', NF, None),
 'IDX7.14-8':        ('k → χ / #_(w){a,aː}', NI, None),
 'IDX8.3-28':        ('k → ɡ / #_', NI, None),
 # medial
 'IDX15.1-4':        ('v → m / #_#', MD, None),
 'IDX15.1-10':       ('z → ð / #_#', MD, None),
 'IDX15.2.1-1':      ('l̥ → l / #_#', MD, None),
 'IDX16.1.2-3':      ('d → l / #_#', MD, None),
 'IDX16.1.3-3':      ('d → l / #_#', MD, None),
 'IDX16.1.5-1':      ('d → r / #_#', MD, None),
 'IDX17.1.1-15':     ('sd → θ / #_#', MD, None),
 'IDX17.1.1-16':     ('sḱ → h / #_#', MD, None),
 'IDX17.1.1-17':     ('sp → f / #_#', MD, None),
 'IDX17.1.1-18':     ('st → ʃt / #_#', MD, None),
 'IDX17.1.2-15':     ('sd → θ / #_#', MD, None),
 'IDX17.1.2-16':     ('sḱ → h / #_#', MD, None),
 'IDX17.1.2-17':     ('sp → f / #_#', MD, None),
 'IDX17.1.2-18':     ('st → ʃt / #_#', MD, None),
 'IDX17.2.5-11':     ('ɡʷ → hʷ / #_#', MD, None),
 'IDX17.7.1-20':     ('m → β / #C[- voiced]_n#', MD, None),
 'IDX17.7.1-21':     ('m → ɸ / #C[+ voiced]_n#', MD, None),
 'IDX17.8.2-17':     ('tʃ → tː / #_#', MD, None),
 'IDX17.8.6-16':     ('tʃ → tː / #_#', MD, None),
 'IDX17.8.8-17':     ('tʃ → sː / #_#', MD, None),
 'IDX22.1-5':        ('dz → s / #_#', MD, None),
 'IDX22.3-1':        ('e → a / #_#', MD, None),
 'IDX22.3-4':        ('pʰ → h / #_#', MD, None),
 'IDX22.7-1':        ('e → a / #_#', MD, None),
 'IDX22.7-4':        ('pʰ t → ɸ ʔ / #_#', MD, None),
 'IDX35.1.5-6':      ('tʃʼ → tsʼ / #_#', MD, None),
 'IDX37.2.1-6':      ('t → ∅ / #_k#', MD, None),
 'IDX37.2.2-13':     ('t → ∅ / #_k#', MD, None),
 'IDX37.2.2.1-3':    ('kr → ɡj / #_#', MD, None),
 'IDX37.2.3-16':     ('t → ∅ / #_k#', MD, None),
 'IDX37.2.4.1-17':   ('tk → ɡ / #_#', MD, None),
 'IDX37.2.4.2-12':   ('t → ∅ / #_k#', MD, None),
 'IDX37.2.5-6':      ('t → ∅ / #_k#', MD, None),
 'IDX37.2.6-12':     ('tk → ɡ / #_#', MD, None),
 'IDX43.1-5':        ('{w,j} → ∅ / #_#', MD, None),
 'IDX43.2-4':        ('l h → n ∅ / #_#', MD, None),
 'IDX43.3-3':        ('t → l / #_#', MD, None),
 'IDX43.3-10':       ('l → n / #_#', MD, None),
 'IDX6.2.1.1.2-4':   ('t → r / #_#', MD, None),
 'IDX6.2.1.1.3-5':   ('t → j / #_#', MD, None),
 'IDX7.4-36':        ('{iwi,iːwi} → iː / #_#', MD, None),
 'IDX8.4-11':        ('p → b / #_#', MD, None),
}
DASH = '  [— in the Index: belongs with the preceding note]'
LINE = re.compile(r'^\$ (IDX[\d.]+-\d+) UNCONVERTED \([^)]*(?:\([^)]*\)[^)]*)*\): (.*)$')

done, errs = {}, []
for f in sorted(glob.glob(os.path.join(IDX, 'idx-*-cfr.txt'))):
    lines = open(f, encoding='utf-8').read().split('\n')
    out, changed = [], False
    for ln in lines:
        m = LINE.match(ln)
        if m and m.group(1) in T:
            rid, orig = m.group(1), m.group(2)
            rw, enc, note = T[rid]
            try:
                rs, _ = convert(rw)
            except Exception as e:
                errs.append((rid, rw, repr(e))); out.append(ln); continue
            if len(rs) != 1:
                errs.append((rid, rw, rs)); out.append(ln); continue
            r = rs[0]
            env = r.split(' / ', 1)
            if len(env) != 2 or '#' not in env[1]:
                errs.append((rid, rw, r)); out.append(ln); continue
            rule = env[0] + ' / ' + env[1].replace('#', '@')
            out.append('$ %s: %s%s' % (rid, orig, DASH if orig.startswith('— ') else ''))
            if note: out.append('$   NOTE in the Index line, removed from the rule: ' + note)
            out.append('$   ' + enc)
            out.append(rule)
            done[rid] = (os.path.basename(f), orig, rule); changed = True
        else:
            out.append(ln)
    if changed and not DRY:
        open(f, 'w', encoding='utf-8').write('\n'.join(out))
for rid, (fn, orig, rule) in done.items(): print(fn, '|', rid, '|', orig, '=>', rule)
print('converted', len(done), 'of', len(T)); print('missing', sorted(set(T) - set(done)))
for e in errs: print('ERR', e)
