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
  symbolDefs, `-diacrit`). A converted rule that DiaSim's parser rejects is commented out as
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
- **E9. Hand-made files from section 47.** `idx-47.1-4-Common-Romanian-to-Moldavian-cfr.txt` and
  `idx-47.1-4-Common-Romanian-to-Aromanian-cfr.txt` each hold the one change `pʲ > kʲ` (Index 47.1
  "pʲ → kʲ (some Romanian dialects, Tsakonian)"). The Index does not name the dialects; Clayton Marr
  identified them as Moldavian and Aromanian, each descended from Common Romanian (Dec 2026). These
  two files are not produced by `_tools/idx_convert.py`.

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
