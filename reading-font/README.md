# Chu Nom Reading (Alpha 10)

Standalone font for Smart Book's **book text only**. Select the generated TTF in the reader font setting; do not install it as a system font. The existing Magisk fallback module is independent and unchanged. Keep your regular fonts for translations and the interface.

The default OpenType `liga` feature renders matched Quốc Ngữ syllables as Nôm Na Tống ideographs. Text remains Quốc Ngữ for copying, selection, dictionary, translation and export. Unmatched text remains Latin. Spaces and punctuation remain in this version. Rules use full syllable boundaries, support lowercase, title case and uppercase; the CI test checks NFC and NFD shaping.

`rules.json` contains curated mappings and compound overrides, distinct from automatically imported phonetic candidates (not a complete dictionary or semantic converter). See https://chunom.org/pages/ for reference. Contextual homonyms and compound rules will be added after Smart Book rendering is verified. The prototype replaces upstream GSUB in the derivative only; upstream glyphs, cmap and GPOS remain. Native Hán-Nôm fallback retains the original upstream fonts.

## Build
Use the separate Reading font workflow artifact. It includes the TTF, generated feature source, original license, rules, and checksum. Automated HarfBuzz shaping tests do not establish device/app compatibility.

## Device test
Select the TTF for the book text; test `Tôi là người. Một nhà, trời, nước.` and selection/dictionary/highlights. Verify that translations and UI remain normal. Unknown words should still be legible.

## Alpha 5 — device vocabulary corrections

Alpha 4 device screenshot showed eight visibly unconverted syllables: chào, mọi, các, bạn, đùa, thật, phòng, đàn. The curated defaults now use sense-checked Hán Nôm dictionary choices, documented with source links in `rules.json`. Compound overrides protect common phrases including mọi người, các bạn, nói đùa, đàn ông, and một con. These are modern reading choices, not a fully historical transcription standard. Other senses remain unresolved and need contextual rules (e.g. phòng as prevention). The importer reports and asserts coverage of the screenshot vocabulary; the shaping tests verify all resulting rules and compound substitutions. Foreign names are not given conversion rules; a font alone cannot reliably distinguish homographs across languages. Smart Book Alpha 28 and the system fallback module are unchanged.

## Alpha 6 — chapter 2 coverage and spacing

The next page exposed more unconverted Vietnamese syllables. Add 35 provisional defaults and 15 compound entries from observed vocabulary, with dictionary references; regression coverage now includes a separate chapter 2 vocabulary fixture. This is not a full-page transcription or a semantic accuracy certification. The faint U+002D hyphen now has exactly the same horizontal advance as U+0020, retaining its tiny nonempty outline and 3% alpha. HarfBuzz tests check standalone and compound advances. Smart Book and the fallback fonts are unchanged.

## Alpha 7 — contextual vocabulary and compound evidence

The Alpha 6 artifact rendered `tấn công` as 殯公 because the independent phonetic defaults did not distinguish the word's sense. Override with 進攻 (the dictionary entry for tiến công explicitly gives tấn công as an alternate reading); preserve unrelated senses in tấn táng and công cộng. Add dictionary-backed compounds such as 十年, 解決, 接續, 檢林, 任務, 希望, and the historical Nôm sequence 𥪸朗 for đứng lặng. A separate set of modern composed phrases is identified as provisional. Expand coverage by 33 sense-checked defaults from the chapter 2/3 screenshots; unresolved native senses remain Latin or provisional rather than claiming that a rendered glyph proves accuracy.

The artifact includes `linguistic-evidence.json` with source URLs and senses for the new vocabulary, the verified compounds (including rechecked existing entries), and the explicitly composed compounds. Constructed context regression windows test competing senses and ordinary running text with spaces and the faint hyphen, title/uppercase, NFC/NFD, and punctuation. These checks verify glyph selection, not the linguistic accuracy of the entire book. The standalone font retains the Alpha 6 space-width hyphen; Smart Book and the fallback module are unchanged.


## Alpha 8 — remaining Chapter 3 sample vocabulary

Add eight source-checked defaults: hụt, suýt, đại, phạm, tránh, bài, sót, nhé. Protect contextual readings with 12 attested or standardized compounds (including 首犯 for thủ phạm, 古代 for cổ đại, 範圍 for phạm vi, and 牌位 for bài vị) and five explicitly provisional modern compositions, including tránh xa and bài viết. The previous rendering of xa as 車 is retained because it is attested for the sense of distance. Add 11 running-text regression windows and assert the sample foreign name Cedar Grove stays Latin. The eight-syllable fixture is checked independently of cumulative evidence counts. All previous curated rules and context tests are retained. The space-width hyphen, Smart Book and independent system fallback are unchanged. This improves the selected screenshot vocabulary, not a full historical transcription of the chapter.

## Alpha 9 — corpus-priority vocabulary and contextual corrections

Use the Alpha 8 development benchmark (modern news/treebank and three parallel classical Nôm texts) to prioritize 95 previously unresolved syllable defaults. Record reference occurrence counts and example lines for attested spellings or a dictionary source for modern readings without exact occurrences. Keep earlier curated choices intact. Add 40 independently dictionary-supported compound overrides and two provisional compositions, with 53 additional regression windows including ordinary multiword text. The defaults are meaning-limited choices: e.g. tiền 錢 (money) vs 前 in tiền đề, tài 才 (talent) vs 財 in tài chính, bán 𧸝 (sell) vs 半 in bán đảo, and bảo 𠶓 (tell) vs 保 in bảo vệ. Historical variant forms are not treated as identical to errors. The same font shaping benchmark is rerun for development comparison, not a held-out accuracy estimate. Unmapped and foreign words can still remain Latin; a font does not perform general semantic disambiguation. No changes to the Smart Book module, fallback font, or hyphen advance.

## Alpha 10 — reviewed orthography and contextual readings

Apply the evidence registry under orthographic policy v1.0 (registry revision 1.1). Prefer 別 for biết, 尼 for này, 賒 for xa (distance) and 自 for từ (from), and retain explicitly documented alternatives in the audit. Protect context-specific readings including từ bi, từ thiện, từ chức, từ điển, từ ngữ and interrogative làm sao, sao không. Add seven dictionary-backed vocabulary defaults. Registry entries are meaning-scoped, not transitive and not a general semantic disambiguator. The space-width hyphen, Smart Book and independent fallback remain unchanged.
