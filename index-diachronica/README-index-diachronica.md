# Index Diachronica minicascades

One DiaSim minicascade per sound-change list in the **Index Diachronica** (compiled by Pogostick Man et al.,
https://chridd.nfshost.com/diachronica/ , rendered page `all`, fetched 2026-12-12; licensed
**CC BY-NC-SA 3.0** - the same licence applies to these derived files).

- `idx-<section number>-<anchor>-cfr.txt`: 714 files, one per Index section that contains sound changes
  (811 sections in total; the other 97 are family introductions or phonology tables with no changes).
- Every file's header gives the Index section number, title and URL anchor, and the Index's attribution
  **verbatim**: the contributor, then the source(s) the Index cites. As instructed, **the cited sources were
  not consulted**. The rules are exactly as given in the Index.
- `_index.json`: list of all files with title, source and target language, rule counts and attribution.
- `_validation.json`: number of rules DiaSim rejected per file.

## How each line was treated

Each Index line becomes a comment `$ IDX<section>-<n>: <original line>`, followed by either:

- **converted:** the DiaSim rule (or rules). Every file has been run through local DiaSim (gamma
  `-symbols ../symbolDefs-index-diachronica.csv -diacrit ../modifier-marks-reference.txt` - see E14, E15). A converted rule that DiaSim's parser rejects is commented out as
  `$ DIASIM-REJECTED (<error>): <rule>`.
- **unconverted:** `$ IDX<section>-<n> UNCONVERTED (<reason>): <original line>`. The line is kept verbatim and
  is not encoded.

Index notes (non-rule paragraphs between the changes) are kept as `$ NOTE (Index): ...` at their place. Each
file ends with one stage line `~<target language>`.

**Rule order = Index order.** The Index presents most lists chronologically but does not guarantee it.

## Executive decisions (conversion conventions)

- **E1. Conservative conversion.** A line is converted only if it fits a strict grammar:
  - one `→`;
  - at most one `/`;
  - lists of inputs and outputs of equal length, or one output for all inputs;
  - IPA segmentable into DiaSim symbols;
  - the class letters below;
  - `{a,b}`, `( )` (environment only), `#`, `∅`.

  These are NOT converted:
  - exceptions (`!`), because DiaSim has no negative environment;
  - uncertain items (`?`) and variants (`~`);
  - prose environments ("unstressed", "in feminine nouns");
  - variable outcomes `{a,b}` on the output side;
  - chains (`a → b → c`);
  - syllable boundaries `%` and stem boundaries `$` / `-` (DiaSim has neither, and `$` starts a comment);
  - stress marks and quotes;
  - tone and other features not in symbolDefs;
  - index numbers (V3, x1);
  - optional elements on the output side;
  - `#` inside an environment.
- **E2. Class letters** (from the Index's "Key to Abbreviations") become feature matrices:

  | Letter | Class | Matrix |
  |---|---|---|
  | C | consonant | [-syl] |
  | V | vowel | [+syl] |
  | N | nasal | [+nas,-syl] |
  | O | obstruent | [-son] |
  | R | resonant | [+son,-syl] |
  | L | liquid | [+son,+cons,-nas,-syl] |
  | S | plosive | [-son,-cont,-delrel] |
  | T | voiceless plosive | [-son,-cont,-delrel,-voi] |
  | D | voiced plosive | [-son,-cont,-delrel,+voi] |
  | F | fricative | [-son,+cont] |
  | A | affricate | [-son,-cont,+delrel] |
  | E | front vowel | [+syl,+front] |
  | B | back vowel | [+syl,+back] |
  | P | labial | [+lab,-syl] |
  | K | velar | [+cons,+hi,+back,-syl] |
  | W | semivowel | [-syl,-cons,+son] |
  | Z | continuant | [+cont,-syl] |

  - H (laryngeal), J (approximant), U (syllable), M (diphthong), Q (uvular or click) and the rest are left
    unconverted, as they are ambiguous or have no matrix.
  - `Vː` / `Ṽ` / `V̥` add [+long] / [+nas] / [-voi].
  - `X[+ voice]` etc. add the named binary features (voice, high, low, long, round, nasal, front, back,
    syllabic, sonorant, continuant, lateral, labial, coronal, consonantal, aspirated = sg, tense, and DiaSim's
    own short names).
  - `X → X[f]` with the same class letter on both sides becomes a feature change `[..] > [f]`. A change that
    only removes a feature (e.g. `Vː → V`) cannot be expressed this way and is left unconverted.
  - **Caveat:** the Index says these letters hold "unless otherwise noted". A few lists redefine them in prose.
    Check a list's NOTEs before relying on its class-letter rules.
- **E3. Starred capitals are proto-phonemes.** In lists that write proto-phonemes with starred capitals
  (Austronesian *D, *R, *N, *C, *S, *T, *Z ...), every capital letter in that list is left unconverted, because
  it may be a specific proto-phoneme rather than a class. Elsewhere `*` (reconstructed form) is dropped.
- **E4. Affricates.** An Index affricate written without a tie (`ts dz tʃ dʒ tɕ dʑ tʂ dʐ ʈʂ ɖʐ tθ dð pf bv
  tɬ dɮ kx qχ cç ɟʝ`) is read as the DiaSim tied affricate (`t͡s` ...). DiaSim cannot distinguish an affricate
  from a cluster here. Where the Index meant the cluster, this is wrong; this most likely affects lists that
  write `ts` across a morpheme or syllable boundary.
- **E5. Disjunctions and expansions:**
  - `{a,b} → x` becomes `{a;b} > {x;x}`, because DiaSim needs equal-sized disjunctions.
  - In a list, an item `{a,b}` is paired out: both a and b go to that item's output.
  - An optional element in the input, as in `k(ː) → x`, is expanded into both variants, `{kː;k} > {x;x}`.
  - A comma-separated list of alternative environments (`/ V_V, #_`) becomes one rule per environment,
    noted in the file. These rules apply in sequence, not simultaneously, so feeding between them is
    possible.
- **E6. Symbols.**
  - IPA is segmented by longest match against gamma symbolDefs.csv.
  - Modifier letters and combining marks attach to the preceding symbol (DiaSim's `-diacrit` mode
    interprets them, or rejects the rule).
  - Precomposed accented letters not in symbolDefs (ã, ẽ, é ...) are decomposed.
  - `:` is read as `ː`.
  - PIE `h1 h2 h3` become `h χ xʷ`, the convention of this folder's PIE cascades.
- **E7. What was NOT done.**
  - No lexica or tests: the Index gives no word forms.
  - No reordering.
  - No changes taken from the cited sources.
  - The "—" prefix the Index uses for lines belonging to a preceding note is kept in the comment.
- **E8. Source-language line.** Each file's first line is `$= <source language>`, the "X" of the
  Index title "X to Y", spelled as in the Index. For 16 titles not of that shape, the source is read off
  the title (e.g. "Great Vowel Shift (English)" → English; "Old English-to-Scots Vowel Shifts" →
  Old English; "Classical Latin vs. Vulgar Latin" → Classical Latin; Polder Dutch → Modern Dutch, from
  sibling section 17.7.2.2.3; Muskogean → Proto-Muskogean, from its attribution paragraph). For a
  shift named only by language (English, Dutch, Greek, Bantu) the line names the language, not a
  stage, because the Index names none. No line for 17.7.2.4 (High German Consonant Shift and Umlaut)
  or 47.1-47.3 (cross-linguistic lists): the Index names no source language there.
- **E10. Prose notes in parentheses (fixed Dec 2026).** The first conversion read notes such as
  "(sporadic)" or "(note the similarity with ...)" as optional segments. In 121 lines in 68 files, the
  note is now taken out of the rule and recorded on a `$   NOTE in the Index line, removed from the rule:`
  comment. Optional elements such as `(C)`, `(h)`, `(ʔ)` are untouched. A note that only comments on or
  hedges the rule ("conjectured", "unclear", "note the similarity ...") leaves the rule live (18 rules).
  A note that limits where or how regularly the change applies (sporadic, sometimes, rare, irregular,
  dialect or region names, "in verbs", "singleton only", exceptions) makes the rule UNCONVERTED (98),
  as do 5 lines with further prose outside the parentheses. 46.5 now has no live rule. The list of
  commentary notes is `COMMENTARY` in `_tools/fix_notes.py`.
  - Revision (Clayton Marr, Dec 2026): a note that still describes a regular development is not a
    limitation, so the rule is live. Clayton reinstated Whitesands 10.3.11.3.5-2 "(occasionally
    elsewhere as well)" and Veraa 10.3.12-6 "(usually)" by hand, and `_tools/fix_regular.py` carried
    the same reading through 10 more: "(occasionally otherwise)", "(with a few exceptions)", "(with
    some occasional exceptions)", "(sometimes blocked)", "(seems to have become a in a few instances)"
    x4, "(though aə seems to have become i in some circumstances)" x2. Where the note limits only part
    of the rule ("the latter is irregular", "the latter in polysyllables only": Catalan 35, 36, Old
    Provençal 62), the regular part is live and a comment says what was left out. Also live, per Clayton
    Marr, with the note quoted on the NOTE line and marked "(treated as functionally provisionally)": "not universal" (7.13-3),
    "possibly restricted in occurrence" (17.12.1.1.9-22), "not sure if this happened all the time or
    not" (18.2.1-5), and every "(sometimes)" (Polish 17.11.1-140, Spanish 17.12.1.1.10-42 and -60,
    Old Provençal 17.12.1.1.6-180, Early Modern English 17.7.2.1.4-6, Chibcha 23.1.1.1.2-3, Kogi
    23.1.1.1.3-9), with "sometimes" kept on the NOTE line. Still UNCONVERTED: sporadic, rare,
    irregular, intermittent, and every dialect, morphological or prose condition.
- **E11. Prose conditions outside parentheses (fixed Dec 2026).** 26 live rules (plus 1 line left over
  from E10) had prose such as "when stressed" read as segments. The Index line is kept verbatim in
  its `$ IDX...:` comment in every case.
  - "when stressed" is now encoded as stress on the vowel on both sides, e.g. Portuguese
    `a → e / _j when stressed` → `ˈa > ˈe / __ j` (per Clayton Marr). "when unstressed" is now
    the plain vowel, which in DiaSim matches only unstressed vowels; V would be `[+syl,-stres]`.
    12 rules, each with a comment saying so (`_tools/fix_prose.py`).
  - Other prose conditions are not expressible and the rules are now UNCONVERTED with the condition
    quoted (15 rules): "from a yer or a borrowing", "in onset position", "result of the preceding
    metathesis", "in noun/verb roots", "at the ends of a suffix", "if (an allophone of) ə in an
    adjacent syllable", "in even syllables". Spanish "when unstressed and not at a word boundary"
    is left unconverted because "not at a word boundary" is ambiguous there.
  - 30.1.2 Proto-Manenguba now has no live rule.
- **E9. Hand-made files from section 47.** `idx-47.1-4-Common-Romanian-to-Moldavian-cfr.txt` and
  `idx-47.1-4-Common-Romanian-to-Aromanian-cfr.txt` each hold the one change `pʲ > kʲ` (Index 47.1
  "pʲ → kʲ (some Romanian dialects, Tsakonian)"). The Index does not name the dialects; Clayton Marr
  identified them as Moldavian and Aromanian, each descended from Common Romanian (Dec 2026). These
  two files are not produced by `_tools/idx_convert.py`.
  Likewise `idx-47.1-12-Sephardic-Hebrew-to-Western-European-Sephardic-Hebrew-cfr.txt`: `ʕ > ŋ` (Index
  47.1 "ʕ → ŋ (allegedly in European Hebrew, both Sephardic and Ashkenazi ...)"). Restriction to Western
  European Sephardic Hebrew, and source stage "Sephardic Hebrew": Clayton Marr (Dec 2026). Ashkenazi
  is left out.
  Integrated into existing minicascades at Clayton Marr's request (Dec 2026), placed LAST because the
  Index gives no ordering: 47.1-1 `w > p` at the end of the Navajo file (29.1.1.1.27), and 47.1-9
  "b → #c, -nc-" at the end of the Sundanese file (10.2.4.3), read as `b > c / # __` and
  `b > n c` word-medially; and 47.1-15 "r → ɡʟ → ɣ (Hiw)", whose first step is already IDX10.3.2-10,
  so only `ɡ ʟ > ɣ` is added at the end of the Hiw file (10.3.2).
- **E12. "Not word-initial", "not word-final", "medial" (fixed Dec 2026).** DiaSim's `@` means "not a
  word boundary" (Clayton Marr), so `! _#` → `__ @`, `! #_` → `@ __`, and "medial(ly)" /
  "when medial" → `@ __ @`. 57 rules that were UNCONVERTED for this reason ALONE are now live, each
  with a `$   "..." encoded as ...` comment under its verbatim Index line: 15 with `!` + boundary
  (Chamorro, Minangkabau [its "(some exceptions)" kept on a NOTE line, read as regular per E10], Buma,
  Tanema, Temirgoy Adyghe, Colloquial Tamil, Old Norse, Quito, Proto-Ciwere-Winnebago,
  Proto-Totonacan, Hopi, Biblical Hebrew, Cypriot Arabic, Mikmaq, Proto-Mongolic) and 42 "medial".
  One is DIASIM-REJECTED for its symbol, not for `@` (`tʃʼ` in Klallam 35.1.5-6); Gheg/Tosk 17.1.x-16
  `sḱ → h` was too until E13 made it `s c > h / @ __ @`. Script: `_tools/fix_at.py` (rules generated with `convert()` from
  `_tools/idx_convert.py`, `#` written where `@` goes, then swapped). Added by hand afterwards:
  Common Anatolian 17.2-6 `h3 → ∅ / “medially”` (blocked only by the quote marks) → `xʷ > ∅ / @ __ @`.
  Left UNCONVERTED because something besides the boundary blocks them: sporadic/irregular/"maybe"
  (Standard Malay, Kiput 13, Proto-Japonic, Sumbawan, Luwian), variable outputs (Kiput 12, Chama,
  Sebastia Armenian, Proto-Mongolic 8.3-17), undefined symbols or apostrophe-ejectives (ɓ in Arawan;
  ’ in Songish, Sooke, Lummi, Saanich), an undefined class (Proto-Celtic H), exceptions that are not
  just a boundary (Makurap `! #_{p,β}e`, Tupari `! #_V[-nas]`, Old Mandarin, Proto-Mongolic 8.3-15,
  Livonian, Egyptian Arabic, Proto-Norse, Eastern Bakairi), Istanbul Armenian 17.3.3-10
  (`{aw,ow}_ ! #_` - the exception can never apply, so probably a slip), and Ura 10.3.11.2.2-11
  ("! at word boundaries", side unstated).
  Note: a disjunction in an environment is expanded by DiaSim into one sub-rule per member, applied
  in order (rules log: `k > χ / __ {i;e}` -> `k > χ / __ i`, `k > χ / __ e`). An earlier note here
  claiming that only the first member matched was wrong (only the first rulewise row had been read).
- **E13. IE palatovelars are written as proper palatals (Clayton Marr, Dec 2026).** The Index writes
  the PIE "front velars"/palatovelars as `ḱ ǵ ǵʰ` (here mostly `ɡ́`, `ɡ́ʱ`; also `k̂ ĝ` in other
  notations). In RULES they are now `c`, `ɟ`, `ɟʰ`; the aspirated one is `ɟʰ` whether the Index marks
  it with ʰ or ʱ (DiaSim has no `ɟʱ`). The verbatim `$ IDX...:` lines keep the Index's own spelling.
  Each changed rule has a `$   IE palatovelar(s) written as palatals ...` comment above it.
  All 28 affected rules were DIASIM-REJECTED lines (ḱ ɡ́ were undefined); re-tested one by one, 15 are
  now live (Gheg and Tosk 17.1.x x3 each, Proto-Italic x2, Latin, Proto-Sibellian x2, Luwian, Lycian,
  Avestan, Dacian - 16 files touched). Still rejected for other symbols: every rule that also has
  `bʱ`/`dʱ` (Proto-Slavic, Gheg, Tosk, five Armenian lists, Avestan, Dacian), Hittite 17.9 (output
  `ɡʱ`), and Gheg/Tosk `c > s / __ {u̯;u;i̯;i}` (DiaSim's disjunction + feature-matrix error). Script:
  `_tools/fix_palatovelars.py`; `_tools/idx_convert.py` now does the same mapping in `convert()`.
- **E14. Ejectives (Clayton Marr, Dec 2026).** The Index marks ejectives with ʼ (U+02BC) in 96 lists, but
  with ’ (U+2019) in the five Northern Straits Salish lists 35.1.8-35.1.12 (Klallam 35.1.5 uses ʼ).
  Both are defined as `+cg` in `extractor/modifier-marks-reference.txt`, which must be passed to DiaSim:
  `-diacrit <path>/modifier-marks-reference.txt` (`_tools/idx_validate.py` now does this). Rules keep
  the Index's own mark (’ stays ’ in the Salish files).
  - All 137 DIASIM-REJECTED rules with an ejective are now live (re-tested one by one).
  - 8 UNCONVERTED rules whose only obstacle was the ejective mark are converted: the Salish `tʃ’ → ts’`
    / `θ’` "medially" x4 (`@ __ @`, E12) and Pentlatch `ts ts’ → s ts’`; Obispeño `Sʼ → ʔ` as
    `[-son,-cont,-delrel,+cg] > ʔ`; Proto-Chadic `{t,ts}ʼ` expanded; North Omotic `k(ʼ)`, `t(ʼ)` expanded.
  - Rules with a mark-built phone (e.g. `tʼ`) in the ENVIRONMENT need a DiaSim build that includes
    Clayton Marr's SChangeFactory fix of 2026-12-16 (North Omotic 6.1.1-6, -9, -11; Egypto-Berber
    6.2.2.1.2-3; any other such rule).
  - Breathy-voiced / voiced aspirated `ʱ` (U+02B1; `bʱ dʱ ɡʱ ɡʷʱ ...`) is likewise defined in that file,
    as `+sg` (Clayton Marr, Dec 2026); `dʱ` thus has the same features as the symbolDefs row `dʰ`.
  - Script: `_tools/fix_ejectives.py`. Still UNCONVERTED for other reasons: Salish `p(’) m → tʃ(’) ŋ /
    ! _u` (exception that is not a boundary) and Saanich `ts ts’ → {θ,s} θ’` (variable outcome), plus
    the ejective rules blocked by optional/variable outputs, `~`, `?`, click letters etc.
- **E15. Extra symbols (Clayton Marr, Dec 2026).** `extractor/symbolDefs-index-diachronica.csv` = gamma
  `symbolDefs.csv` plus `k͡p` (Akan 30.2.1.1), defined as the union of k and p:
  `-syl,-son,+cons,-cont,-delrel,-lat,-nas,-strid,-voi,-sg,-cg,+ant,-cor,distr 0,+lab,+hi,-lo,+back,-front,
  -round,tense 0,-rtr,-long,-splng`. Pass it with `-symbols` (`_tools/idx_validate.py` does).
- **E16. POLICY: a disjunction inside a longer input is expanded into whole alternatives (Clayton Marr,
  Dec 2026).** DiaSim cannot parse an all-phone input in which a `{..;..}` is followed or preceded by other
  segments (`{b;v} j` -> "Mismatch between presence of disjunction opener and closer"), and `∅` padding of
  the output does not help (the input itself fails). So `{b,v}j → dʒ` is written `{b j;v j} > {d͡ʒ;d͡ʒ}`;
  with several disjunctions, every combination (`{ʔ;h} {s;r} > s` -> `{ʔ s;ʔ r;h s;h r} > {s;s;s;s}`).
  Each output is repeated per alternative. Script: `_tools/fix_expand_disj.py`.
  Related convention (Clayton Marr): where input and output differ in their number of SYNTAGMATIC
  positions (a disjunction counts as one position), the output is padded with `∅` to match.
- **E17. POLICY: a disjunction in the input that contains a feature matrix is split into one rule per member,
  in member order (Clayton Marr, Dec 2026).** DiaSim refuses such inputs ("use multiple rules"). The first
  disjunct becomes the first rule, the second the second, and so on, with the shared environment repeated -
  "the closest thing to inferring an order"; the Index's authors chose the disjunction, so possible
  interactions between members are not second-guessed. E.g. Proto-Chamic `{[+son,-syl];q} > {r;h}` ->
  `[+son,-syl] > r` + `q > h`; Middle Indo-Aryan `C(C) → ∅ / C_#` -> `[-syl] [-syl] > ∅ / [-syl] __ #` +
  `[-syl] > ∅ / [-syl] __ #`. A member whose own rule still fails in DiaSim (undefined symbol) stays as its
  own DIASIM-REJECTED line. Script: `_tools/split_c_rules.py --force`.
- **E18. POLICY: a path `a → b → c [/ env]` is broken into one rule per step, in order, each with the line's
  environment (Clayton Marr, Dec 2026).** E.g. `j → dʒ → ʒ / #_` -> `j > d͡ʒ / # __` + `d͡ʒ > ʒ / # __`. (Taken
  literally the second step also affects any earlier d͡ʒ in that position; that is the accepted reading.) 80 path
  lines converted (169 rules; 2 Tolomako steps rejected for undefined n̼ t̼). Lines stay UNCONVERTED when a step
  has another obstacle, when an arrow sits inside parentheses (`ew (→ øj) → yj`), or when a note limits where the
  change applies (E10; e.g. Old Provençal `(in the south and northwest)`). A note that does not restrict the rule
  goes to a comment (Miami-Illinois 7.13-6). Input disjunctions inside a longer input are expanded per E16
  (Latin `{t t;d t} > {t͡s t;t͡s t}`). Script: `_tools/fix_paths.py`.
- **E19. Stress (Clayton Marr, Dec 2026).** The Index marks primary stress with `”` before the stressed vowel or
  its syllable (`”V`, `C”oC`, `”je`). It is converted as `+prim` on that vowel: a class becomes a matrix
  (`”V` -> `[+syl,+prim]`, `”E` -> `[+syl,+front,+prim]`), a specific vowel its stressed form (`”a` -> `ˈa`; `ˈ` =
  `+stres,+prim` in the marks file); onset consonants between `”` and the vowel are skipped. `V → ”V` becomes
  `[+syl] > [+prim]`. Secondary stress would be `+stres` only, but the Index never marks it. 78 lines converted
  (84 rules, all live); lines with `“...”` prose stay UNCONVERTED, and lines still blocked by something else had
  their reason updated to the real obstacle. In the Siouan lists `kx` is a cluster (`k x`), not the E3 affricate
  `k͡x`. Converter: `_tools/idx_convert.py`; script: `_tools/fix_stress.py`.

## Totals

- 9,201 changes in 714 lists.
- 4,805 converted. DiaSim rejected 354 of these, in 198 files. The causes are:
  - modifier-mark combinations not in its tables;
  - its unsupported "disjunction + feature matrix" input;
  - contradictory matrices.

  That leaves **4,451 rules (48%) as live DiaSim rules**. The rejected ones stay in the files as
  DIASIM-REJECTED comments. The error messages show `?` for non-ASCII symbols; this is a console-encoding
  artefact, and the rule itself is printed next to the message.
- 4,396 kept as UNCONVERTED comments with the reason.
- 54 lists have no convertible line (e.g. all prose, or all proto-phoneme capitals). Their files still
  record the list and its attribution.
