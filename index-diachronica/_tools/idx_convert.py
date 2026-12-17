"""Convert the Index Diachronica (rendered 'all' page) into DiaSim minicascades.
usage: python -I -X utf8 idx_convert.py <all.html> <symbolDefs.csv> <outdir>
Conservative: a line is converted only if it fits a strict grammar; everything else is kept
verbatim as a flagged comment."""
import sys, re, html, os, json, unicodedata

ALL, SYMDEFS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)

# Source language for the "$= <source>" first line, for sections whose title is not "X to Y".
# Read off the title (or a sibling section); sections naming no source (17.7.2.4, 47.1-3) get no line.
SRC_OVR = {
    '17.7.2.1.15': 'North Frisian', '17.7.2.2.4': 'Dutch', '46.3': 'Dutch',
    '46.4': 'Modern Dutch',  # sibling 17.7.2.2.3 "Modern Dutch to Polder Dutch Vowel Shift"
    '17.12.1.1.1': 'Classical Latin', '28': 'Proto-Muskogean', '46.1': 'Bantu',
    '46.2': 'English', '46.7': 'English', '46.12': 'English', '46.18': 'English', '46.19': 'English',
    '46.5': 'Old English', '46.8': 'Greek', '46.14': 'Pre-Slavic', '46.16': 'Proto-Lolo-Burmese',
}

# ---------- symbol inventory ----------
SYMS = set(); SYL = {}
for i, line in enumerate(open(SYMDEFS, encoding='utf-8')):
    if i == 0: continue
    s = line.split(',')[0].strip()
    if s and s[0] not in 'ˈˌ': SYMS.add(s); SYL[s] = line.split(',')[1].strip()
MAXLEN = max(len(s) for s in SYMS)
TIE = '͡'
def is_mod(ch):
    return unicodedata.category(ch) in ('Mn', 'Lm', 'Sk') and ch not in 'ˈˌ'

CLASSES = {
 'C': '[-syl]', 'V': '[+syl]', 'N': '[+nas,-syl]', 'O': '[-son]', 'R': '[+son,-syl]',
 'L': '[+son,+cons,-nas,-syl]', 'S': '[-son,-cont,-delrel]', 'T': '[-son,-cont,-delrel,-voi]',
 'D': '[-son,-cont,-delrel,+voi]', 'F': '[-son,+cont]', 'A': '[-son,-cont,+delrel]',
 'E': '[+syl,+front]', 'B': '[+syl,+back]', 'P': '[+lab,-syl]', 'K': '[+cons,+hi,+back,-syl]',
 'W': '[-syl,-cons,+son]', 'Z': '[+cont,-syl]',
}
AFFR = {('t','s'):'t͡s',('d','z'):'d͡z',('t','ʃ'):'t͡ʃ',('d','ʒ'):'d͡ʒ',('t','ɕ'):'t͡ɕ',('d','ʑ'):'d͡ʑ',
        ('t','ʂ'):'t͡ʂ',('d','ʐ'):'d͡ʐ',('t','θ'):'t͡θ',('d','ð'):'d͡ð',('p','f'):'p͡f',('b','v'):'b͡v',
        ('c','ç'):'c͡ç',('ɟ','ʝ'):'ɟ͡ʝ',('c','ɕ'):'c͡ɕ',('ɟ','ʑ'):'ɟ͡ʑ',('p','ɸ'):'p͡ɸ',('b','β'):'b͡β',
        ('k','x'):'k͡x',('q','χ'):'q͡χ',('ʈ','ʂ'):'ʈ͡ʂ',('ɖ','ʐ'):'ɖ͡ʐ',('t','ɬ'):'t͡ɬ',('d','ɮ'):'d͡ɮ'}
AFFR = {k: v for k, v in AFFR.items() if v in SYMS}

class Fail(Exception): pass

def seg_ipa(s):
    """greedy longest-match segmentation of an IPA string with no spaces"""
    out = []; i = 0
    s = s.replace('͜', TIE).replace(':', 'ː')
    while i < len(s):
        ch = s[i]
        if is_mod(ch) and ch != TIE:
            if not out: raise Fail('modifier without base: ' + ch)
            out[-1] += ch; i += 1; continue
        if ch == TIE:
            if not out or i + 1 >= len(s): raise Fail('stray tie')
            out[-1] += TIE + s[i+1]; i += 2; continue
        for L in range(min(MAXLEN, len(s) - i), 0, -1):
            cand = s[i:i+L]
            if cand in SYMS:
                out.append(cand); i += L; break
        else:
            dec = unicodedata.normalize('NFD', ch)
            if dec != ch and dec[0] in SYMS:
                out.append(dec[0])
                for m in dec[1:]:
                    out[-1] += m
                i += 1; continue
            raise Fail('unknown character %r' % ch)
    # affricates written without a tie (E3)
    res = []
    for tok in out:
        if res:
            prev = res[-1]
            base_prev, base_tok = prev, tok[0]
            if (base_prev, base_tok) in AFFR:
                res[-1] = AFFR[(base_prev, base_tok)] + tok[1:]; continue
        res.append(tok)
    return res

def is_vowel_tok(t):
    if t.startswith('['): return '+syl' in t[1:-1].split(',')
    return SYL.get(t[0] if t[0] in SYL else t.split('\u0361')[0][:1], '') == '+' or SYL.get(t, '') == '+'
def is_cons_tok(t):
    if t.startswith('['): return '-syl' in t[1:-1].split(',')
    return t[:1] in SYL and SYL[t[:1]] == '-'

def seg_item(s, env=False):
    """an item: sequence of IPA, class letters, {a,b} disjunctions, ( ) optional groups (env only), #.
    ” = primary stress (Clayton Marr, Dec 2026; README E19): +prim on the next vowel, skipping onset consonants;
    class -> [..,+prim], specific vowel -> its ˈ form (ˈ = +stres,+prim in the marks file). The Index has no
    secondary-stress mark (secondary would be +stres only)."""
    toks = []; i = 0; stress_at = []
    while i < len(s):
        ch = s[i]
        if ch == '”':
            if i + 1 < len(s) and s[i+1] in '{(': raise Fail('stress mark before a disjunction or optional group')
            stress_at.append(len(toks)); i += 1; continue
        if ch == '#': toks.append('#'); i += 1
        elif ch in CLASSES:
            m = CLASSES[ch][1:-1]; i += 1
            while i < len(s) and s[i] in 'ː̥̃':
                m += {'ː': ',+long', '\u0303': ',+nas', '\u0325': ',-voi'}[s[i]]; i += 1
            if i < len(s) and s[i] == '[':
                j = s.find(']', i); m += ',' + feats(s[i+1:j]); i = j + 1
            toks.append('[' + m + ']')
        elif ch == '{':
            j = s.find('}', i)
            if j < 0 or '{' in s[i+1:j]: raise Fail('nested or unclosed braces')
            alts = s[i+1:j].split(',')
            if any(a == '' for a in alts): raise Fail('empty alternative')
            subs = []
            for a in alts:
                if a == '∅': subs.append('∅'); continue
                subs.append(' '.join(seg_item(a, env)))
            toks.append('{' + ';'.join(subs) + '}'); i = j + 1
        elif ch == '(':
            if not env: raise Fail('optional element outside the environment')
            j = s.find(')', i)
            if j < 0 or '(' in s[i+1:j]: raise Fail('nested or unclosed parentheses')
            toks.append('( ' + ' '.join(seg_item(s[i+1:j], env)) + ' )'); i = j + 1
        elif ch.isascii() and ch.isupper(): raise Fail('class letter %s has no fixed definition' % ch)
        elif ch.isascii() and ch.isdigit(): raise Fail('index digit')
        elif ch == '[':
            j = s.find(']', i)
            if not toks or toks[-1].startswith(('[', '{', '(', '#')): raise Fail('feature bracket without a phone')
            raise Fail('feature bracket on a specific phone')
        elif ch == ']': raise Fail('feature bracket')
        else:
            j = i
            while j < len(s) and s[j] not in '#{}()”' and not (s[j].isascii() and (s[j].isupper() or s[j].isdigit())) and s[j] not in '[]':
                j += 1
            toks.extend(seg_ipa(s[i:j])); i = j
    for k in stress_at:
        while k < len(toks) and is_cons_tok(toks[k]): k += 1
        if k >= len(toks) or not is_vowel_tok(toks[k]): raise Fail('stress mark not followed by a vowel')
        t = toks[k]
        toks[k] = t[:-1] + ',+prim]' if t.startswith('[') else 'ˈ' + t
    return toks

BAD = ['"', '“', '’', '‘', '!', '?', '~', '…', '%', '$', '=', '.', ';', '〈', '〉', '@', '&', '<', '>', '←']
FEAT = {'voice':'voi','voiced':'voi','high':'hi','low':'lo','long':'long','round':'round','rounded':'round',
        'nasal':'nas','front':'front','back':'back','syllabic':'syl','sonorant':'son','continuant':'cont',
        'lateral':'lat','labial':'lab','coronal':'cor','consonantal':'cons','aspirated':'sg','spread glottis':'sg',
        'constricted glottis':'cg','tense':'tense','delayed release':'delrel','anterior':'ant','distributed':'distr'}
for _f in ['voi','hi','lo','nas','syl','son','cont','lat','lab','cor','cons','sg','cg','delrel','ant','distr','round','front','back','long']: FEAT[_f] = _f
def feats(inner):
    out = []
    for f in inner.split(','):
        f = f.strip()
        mm = re.match(r'([+-])\s*(.+)$', f)
        if not mm or mm.group(2).strip() not in FEAT: raise Fail('feature not mapped: [%s]' % inner)
        out.append(mm.group(1) + FEAT[mm.group(2).strip()])
    return ','.join(out)

PROTO_CAPS = False
def convert(rule):
    r = rule.strip()
    if PROTO_CAPS and re.search(r'[A-Z]', r.split('/')[0] + (r.split('/')[1] if '/' in r else '')):
        raise Fail('capital letter in a list that uses starred capitals as proto-phonemes (e.g. *D, *R) - not a class')
    dash = False
    if r.startswith('—'): dash = True; r = r[1:].strip()
    r = r.replace('*', '')
    # IE palatovelars -> proper palatals (Clayton Marr, Dec 2026; README E13): ḱ k̂ -> c, ǵ ɡ́ ĝ -> ɟ, + ʰ/ʱ -> ɟʰ
    r = unicodedata.normalize('NFD', r)
    r = re.sub(r'[gɡ][́̂][ʰʱ]', 'ɟʰ', r)
    r = re.sub(r'[gɡ][́̂]', 'ɟ', r)
    r = re.sub(r'k[́̂]', 'c', r)
    r = unicodedata.normalize('NFC', r)
    r = r.replace('h1', 'h').replace('h2', 'χ').replace('h3', 'xʷ')
    for b in BAD:
        if b in r: raise Fail('contains %r' % b)
    if re.search(r'[+-]', re.sub(r'\[[^\]]*\]', '', r)): raise Fail("contains '+'/'-' outside feature brackets")
    if r.count('→') != 1: raise Fail('not exactly one arrow (chain or prose)')
    if r.count('/') > 1: raise Fail('more than one slash')
    lr, env = (r.split('/') + [None])[:2]
    if '→' not in lr: raise Fail('slash before the arrow')
    lhs, rhs = [x.strip() for x in lr.split('→')]
    if not lhs or not rhs: raise Fail('empty side')
    L, R = lhs.split(), rhs.split()
    if any(re.search(r'[a-z]{3,}', x) and not all(c in 'abcdefhijklmnopqrstuvwxyz' for c in x) for x in L + R):
        pass
    if len(R) != len(L) and len(R) != 1: raise Fail('unequal numbers of inputs and outputs')
    if len(R) == 1 and len(L) > 1: R = R * len(L)
    # D: a list item that is a plain {a,b} disjunction is paired out
    if len(L) > 1:
        L2, R2 = [], []
        for li, ri in zip(L, R):
            mm = re.fullmatch(r'\{([^{}]*)\}', li)
            if mm:
                for a in mm.group(1).split(','): L2.append(a); R2.append(ri)
            else: L2.append(li); R2.append(ri)
        L, R = L2, R2
    # C: one optional group in an input item -> both variants
    L2, R2 = [], []
    for li, ri in zip(L, R):
        mm = re.fullmatch(r'([^()]*)\(([^()]*)\)([^()]*)', li)
        if mm and '{' not in li:
            L2 += [mm.group(1)+mm.group(2)+mm.group(3), mm.group(1)+mm.group(3)]; R2 += [ri, ri]
        else: L2.append(li); R2.append(ri)
    L, R = L2, R2
    Lt, Rt = [], []
    for li, ri in zip(L, R):
        if li == '∅': lt = ['∅']
        else: lt = seg_item(li)
        if ri == '∅': rt = ['∅']
        else:
            if '{' in ri: raise Fail('variable outcome {..} in output')
            if '(' in ri: raise Fail('optional element in output')
            rt = seg_item(ri)
            if any(t.startswith('[') for t in rt):
                # X[f] -> X[g] (same class letter, one segment each side): a feature change
                l0, r0 = li.lstrip('”'), ri.lstrip('”')
                if len(rt) == 1 and len(lt) == 1 and lt[0].startswith('[') and l0[:1] == r0[:1] and l0[:1] in CLASSES:
                    base = set(lt[0][1:-1].split(','))
                    extra = [f for f in rt[0][1:-1].split(',') if f not in base and f not in CLASSES[l0[0]][1:-1].split(',')]
                    if not extra: raise Fail('class letter in output (feature removal not expressible)')
                    rt = ['[' + ','.join(extra) + ']']
                else: raise Fail('class letter in output')
        if len(L) > 1 and any(t.startswith('{') for t in lt): raise Fail('braces inside a list item')
        Lt.append(' '.join(lt)); Rt.append(' '.join(rt))
    if len(L) > 1 and any(x.startswith('{') for x in Lt) is False: pass
    if len(Lt) == 1 and re.fullmatch(r'\{[^{}]*\}', Lt[0]) and not Rt[0].startswith('{'):
        k = Lt[0].count(';') + 1          # DiaSim needs equal-sized disjunctions (E5)
        Rt[0] = '{' + ';'.join([Rt[0]] * k) + '}'
    if len(Lt) == 1: core = '%s > %s' % (Lt[0], Rt[0])
    else: core = '{%s} > {%s}' % (';'.join(Lt), ';'.join(Rt))
    envs = []
    if env is not None:
        env = env.strip()
        if not env: raise Fail('empty environment')
        # split top-level commas into alternative environments
        parts, depth, cur = [], 0, ''
        for ch in env:
            if ch in '{(': depth += 1
            if ch in '})': depth -= 1
            if ch == ',' and depth == 0: parts.append(cur); cur = ''
            else: cur += ch
        parts.append(cur)
        for p in parts:
            p = p.replace(' ', '')
            if p.count('_') != 1: raise Fail('environment without exactly one _')
            a, b = p.split('_')
            at, bt = seg_item(a, True), seg_item(b, True)
            if '#' in at[1:] or '#' in bt[:-1]: raise Fail('# inside the environment')
            envs.append(' '.join(at + ['__'] + bt).strip())
    rules = [core] if not envs else ['%s / %s' % (core, e) for e in envs]
    return rules, dash

# ---------- parse sections ----------
t = open(ALL, encoding='utf-8', errors='replace').read()
sec_re = re.compile(r'<section class="showtarget" id="([^"]*)">\s*<h2>([^<]*)</h2>(.*?)(?=<section class="showtarget"|\Z)', re.S)
def txt(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()
index = []
stats = {'sections': 0, 'files': 0, 'rules': 0, 'converted': 0, 'unconverted': 0, 'reasons': {}}
for sid, head, body in sec_re.findall(t):
    stats['sections'] += 1
    m = re.match(r'([\d.]+)\s+(.*)', head.strip())
    num, title = (m.group(1), m.group(2)) if m else ('', head.strip())
    title = html.unescape(title)
    paras = re.split(r'(?=<p[ >])', body)
    attrib, items = None, []
    for p in paras:
        if not p.startswith('<p'): continue
        is_rule = p.startswith('<p class="schg"')
        s = txt(p)
        if not s: continue
        if is_rule: items.append(('rule', s))
        elif attrib is None and not items: attrib = s
        else: items.append(('note', s))
    if not any(k == 'rule' for k, _ in items): continue
    stats['files'] += 1
    target = title.split(' to ', 1)[1] if ' to ' in title else title
    source = SRC_OVR.get(num.rstrip('.')) or (title.split(' to ', 1)[0] if ' to ' in title else '')
    slug = re.sub(r'[^A-Za-z0-9.-]+', '_', unicodedata.normalize('NFKD', sid).encode('ascii', 'ignore').decode()) or 'x'
    fname = 'idx-%s-%s-cfr.txt' % (num.rstrip('.'), slug)
    PROTO_CAPS = any(re.search(r'\*[A-Z]', s) for k, s in items if k == 'rule')
    lines, n, conv = [], 0, 0
    for kind, s in items:
        if kind == 'note':
            lines.append('$ NOTE (Index): ' + s); continue
        n += 1; stats['rules'] += 1
        rid = 'IDX%s-%d' % (num.rstrip('.'), n)
        try:
            rules, dash = convert(s)
            lines.append('$ %s: %s%s' % (rid, s, '  [— in the Index: belongs with the preceding note]' if dash else ''))
            if len(rules) > 1:
                lines.append('$   (alternative environments split into %d rules, E4)' % len(rules))
            lines.extend(rules); conv += 1; stats['converted'] += 1
        except Fail as e:
            reason = str(e)
            key = re.sub(r"'.*'", "'x'", reason)
            stats['reasons'][key] = stats['reasons'].get(key, 0) + 1
            lines.append('$ %s UNCONVERTED (%s): %s' % (rid, reason, s)); stats['unconverted'] += 1
    head_lines = (['$= ' + source] if source else []) + [
        '$ ' + fname,
        '$ DiaSim minicascade: %s' % title,
        '$ Extracted from: Index Diachronica, section %s "%s" - https://chridd.nfshost.com/diachronica/all#%s' % (num.rstrip('.'), title, sid),
        '$   (compiled by Pogostick Man et al.; licensed CC BY-NC-SA 3.0; page fetched 2026-12-12).',
        '$ Index attribution (contributor, then the source(s) the Index cites; NOT consulted for this file):',
        '$   ' + (attrib or '(no attribution given in the Index)'),
        '$ Conversion conventions and executive decisions: README-index-diachronica.md in this folder.',
        '$ Rules: %d in the Index; %d converted to DiaSim rules; %d kept as UNCONVERTED comments.' % (n, conv, n - conv),
        '$ Order = the Index order (the Index does not always claim chronological order).',
        '$',
    ]
    stage = re.sub(r'[^A-Za-z0-9-]+', '-', unicodedata.normalize('NFKD', target).encode('ascii','ignore').decode()).strip('-') or 'Target'
    open(os.path.join(OUT, fname), 'w', encoding='utf-8').write('\n'.join(head_lines + lines + ['', '~' + stage, '']))
    index.append({'file': fname, 'num': num.rstrip('.'), 'title': title, 'id': sid, 'source_lang': source,
                  'target': target, 'rules': n, 'converted': conv, 'attribution': attrib})
json.dump({'stats': stats, 'index': index}, open(os.path.join(OUT, '_index.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(stats, ensure_ascii=False, indent=1))
