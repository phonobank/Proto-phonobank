import sys, re, os, glob
CONV, SYM, D, MODE = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
src = open(CONV, encoding='utf-8').read().split('# ---------- parse sections')[0]
sys.argv = ['x', 'unused', SYM, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runs', 'fixnotes_out')]
G = {'__name__': 'conv'}; exec(src, G)
convert, Fail = G['convert'], G['Fail']

def is_note(inner):
    # prose, not an optional segment: contains a space, or 4+ ASCII letters in a row
    return ' ' in inner.strip() or re.search(r'[A-Za-z]{4,}', inner) is not None

def strip_notes(orig):
    notes = []
    def rep(m):
        if is_note(m.group(1)): notes.append(m.group(1).strip()); return ' '
        return m.group(0)
    out = re.sub(r'\(([^()]*)\)', rep, orig)
    return re.sub(r'\s+', ' ', out).strip(), notes

COMMENTARY = {  # notes that comment on or hedge a rule without limiting where it applies -> rule stays live
 'a change thetha reconstructs in order to account for phenomena in later posts about this group of languages',
 'change seems to be ongoing', 'your guess is probably better than mine',
 'note the similarity with some varieties of Old Provençal', 'unclear', 'not widely attested',
 'probably a palatal stop', 'possibly plain velar stop', 'the second V at least can be a syllabic consonant',
 'the former is conjectured', 'conjectured', 'includes diphthongs', 'Tsakonian', 'applies across word boundaries',
 'not clear whether only short E or long also', 'not sure if this nasalizes the following vowel or not', 'short only'}
changed_files = 0; stats = {'live': 0, 'unconv_limit': 0, 'unconv_fail': 0}
for f in sorted(glob.glob(os.path.join(D, 'idx-*-cfr.txt'))):
    L = open(f, encoding='utf-8').read().split('\n')
    G['PROTO_CAPS'] = any(re.search(r'\*[A-Z]', l) for l in L if l.startswith('$ IDX'))
    out, i, touched = [], 0, False
    while i < len(L):
        l = L[i]
        m = re.match(r'\$ (IDX[0-9.]+-\d+): (.*?)(  \[— in the Index: belongs with the preceding note\])?$', l)
        if not m:
            out.append(l); i += 1; continue
        j = i + 1
        while j < len(L) and L[j].startswith('$   (alternative environments split'): j += 1
        k = j
        while k < len(L) and L[k] and not L[k].startswith(('$', '~')): k += 1
        rules = L[j:k]
        rid, orig = m.group(1), m.group(2)
        stripped, notes = strip_notes(orig)
        if not rules or not notes or not any('(' in r for r in rules):
            out.extend(L[i:k]); i = k; continue
        touched = True
        out.append(l)
        out.append('$   NOTE in the Index line, removed from the rule: ' + ' | '.join('(%s)' % n for n in notes))
        lim = [n for n in notes if n not in COMMENTARY]
        try:
            if re.search(r'[a-z]{4,}', re.sub(r'\[[^\]]*\]', '', stripped)): raise Fail('prose outside parentheses')
            new, _ = convert(stripped)
            if lim:
                out.append('$ %s UNCONVERTED (Index note limits where or how regularly the change applies): %s' % (rid, stripped))
                stats['unconv_limit'] += 1; res = 'LIMIT'
            else:
                if len(new) > 1: out.append('$   (alternative environments split into %d rules, E4)' % len(new))
                out.extend(new); stats['live'] += 1; res = 'LIVE ' + ' || '.join(new)
        except Fail as e:
            out.append('$ %s UNCONVERTED (%s): %s' % (rid, e, stripped)); stats['unconv_fail'] += 1; res = 'FAIL ' + str(e)
        if MODE == 'dry': print(os.path.basename(f), rid, '|', orig, '=>', res)
        i = k
    if touched:
        changed_files += 1
        if MODE == 'write': open(f, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print('files', changed_files, stats)
