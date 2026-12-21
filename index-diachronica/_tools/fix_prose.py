import sys, os, re, glob
D = sys.argv[1]
STRESS_NOTE = ('$   ("when stressed"/"when unstressed" encoded on the vowel: ˈV = stressed on both sides of the rule; '
               'a plain vowel symbol matches only unstressed vowels in DiaSim, and V becomes [+syl,-stres].)')
LIVE = {
 'IDX10.2.5-9': ['w a > o / # __'],
 'IDX17.11.1-66': ['{i;ɨ} > {∅;∅} / __ j [+syl]'],
 'IDX17.12.1.1.1-1': ['{e;i} > {j;j} / [-syl] __ [+syl]'],
 'IDX17.12.1.1.2-99': ['ˈo > ˈu / __ {ɲ;n k;ŋ}'],
 'IDX17.12.1.1.5-108': ['ˈa > ˈe / __ j'],
 'IDX17.12.1.1.5-109': ['ˈo > ˈu / __ ɲ'],
 'IDX32.1.1-1': ['t > ɾ / __ {u;ẽ}'],
 'IDX32.1.1-22': ['e > a / __ {l;ʔ n}'],
 'IDX32.1.1-23': ['ˈe > ˈi / {kʲ;n t} __'],
 'IDX32.1.4-2': ['e > i / l __'],
 'IDX32.1.4-3': ['ˈe > ˈi / kʲ __'],
 'IDX6.2.2.1.7-12': ['{i;u} > {∅;∅} / [+syl] [-syl] __ [-syl] [+syl]'],
}
UNCONV = {
 'IDX17.11.1-50': 'condition "where the vowel is from a yer or a borrowing" not expressible',
 'IDX17.12.1.1.10-5': 'condition "not at a word boundary" ambiguous (the vowel is already medial in C_{r,l})',
 'IDX17.12.1.1.10-6': 'condition "not at a word boundary" ambiguous (the vowel is already medial in {r,l}_C)',
 'IDX17.7.2.1.5-11': 'condition "when in onset position" (syllabification) not expressible',
 'IDX24.1.2-2': 'condition "when this a is a result of the preceding metathesis" not expressible',
 'IDX30.1.2-5': 'condition "in noun roots" (morphological) not expressible',
 'IDX30.1.2-6': 'condition "in verb roots" (morphological) not expressible',
 'IDX42.1.1.1-2': 'condition "at the ends of a suffix" (morphological) not expressible',
 'IDX6.2.2.1.18-18': 'condition "if ə in an adjacent syllable" not expressible as a fixed context',
 'IDX6.2.2.1.18-19': 'condition "if ə in an adjacent syllable" not expressible as a fixed context',
 'IDX6.2.2.1.18-20': 'condition "if a frontal allophone of ə in an adjacent syllable" not expressible',
 'IDX6.2.2.1.18-21': 'condition "if a frontal allophone of ə in an adjacent syllable" not expressible',
 'IDX6.2.2.1.18-22': 'condition "if a backed allophone of ə in an adjacent syllable" not expressible',
 'IDX6.2.2.1.18-23': 'condition "if a backed allophone of ə in an adjacent syllable" not expressible',
 'IDX7.12-21': 'condition "in even syllables" not expressible',
}
done = set()
for f in sorted(glob.glob(os.path.join(D, 'idx-*-cfr.txt'))):
    L = open(f, encoding='utf-8').read().split('\n'); out = []; i = 0; touched = False
    while i < len(L):
        l = L[i]; m = re.match(r'\$ (IDX[0-9.]+-\d+): ', l)
        rid = m.group(1) if m else None
        if rid not in LIVE and rid not in UNCONV:
            out.append(l); i += 1; continue
        j = i + 1
        while j < len(L) and L[j].startswith('$   '): j += 1   # existing sub-comments
        k = j
        while k < len(L) and L[k] and not L[k].startswith(('$', '~')): k += 1
        old = L[j:k]
        orig = l.split(': ', 1)[1].split('  [— in the Index')[0]
        if rid in LIVE:
            # Egyptian Arabic -12 was made UNCONVERTED by the parenthesis fix; its UNCONVERTED line follows
            sub = [x for x in L[i+1:j] if 'UNCONVERTED' not in x]
            rest_unconv = k < len(L) and L[k].startswith('$ %s UNCONVERTED' % rid)
            out += [l] + sub + [STRESS_NOTE] + LIVE[rid]
            if rest_unconv: k += 1
        else:
            out += L[i:j] + ['$ %s UNCONVERTED (%s): %s' % (rid, UNCONV[rid], orig)]
        if rid in LIVE and not old and not rest_unconv: print('WARN no old rule', rid)
        done.add(rid); touched = True; i = k
    if touched: open(f, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
missing = (set(LIVE) | set(UNCONV)) - done
print('done', len(done), 'missing', sorted(missing))
