# Chu Nom Reading (Alpha 6)

Standalone font for Smart Book's **book text only**. Select the generated TTF in the reader font setting; do not install it as a system font. The existing Magisk fallback module is independent and unchanged. Keep your regular fonts for translations and the interface.

The default OpenType `liga` feature renders matched Quốc Ngữ syllables as Nôm Na Tống ideographs. Text remains Quốc Ngữ for copying, selection, dictionary, translation and export. Unmatched text remains Latin. Spaces and punctuation remain in this version. Rules use full syllable boundaries, support lowercase, title case and uppercase; the CI test checks NFC and NFD shaping.

`rules.json` contains 25 initial attested mappings (not a complete dictionary or semantic converter). See https://chunom.org/pages/ for reference. Contextual homonyms and compound rules will be added after Smart Book rendering is verified. The prototype replaces upstream GSUB in the derivative only; upstream glyphs, cmap and GPOS remain. Native Hán-Nôm fallback retains the original upstream fonts.

## Build
Use the separate Reading font workflow artifact. It includes the TTF, generated feature source, original license, rules, and checksum. Automated HarfBuzz shaping tests do not establish device/app compatibility.

## Device test
Select the TTF for the book text; test `Tôi là người. Một nhà, trời, nước.` and selection/dictionary/highlights. Verify that translations and UI remain normal. Unknown words should still be legible.

## Alpha 5 — device vocabulary corrections

Alpha 4 device screenshot showed eight visibly unconverted syllables: chào, mọi, các, bạn, đùa, thật, phòng, đàn. The curated defaults now use sense-checked Hán Nôm dictionary choices, documented with source links in `rules.json`. Compound overrides protect common phrases including mọi người, các bạn, nói đùa, đàn ông, and một con. These are modern reading choices, not a fully historical transcription standard. Other senses remain unresolved and need contextual rules (e.g. phòng as prevention). The importer reports and asserts coverage of the screenshot vocabulary; the shaping tests verify all resulting rules and compound substitutions. Foreign names are not given conversion rules; a font alone cannot reliably distinguish homographs across languages. Smart Book Alpha 28 and the system fallback module are unchanged.

## Alpha 6 — chapter 2 coverage and spacing

The next page exposed more unconverted Vietnamese syllables. Add 35 provisional defaults and 15 compound entries from observed vocabulary, with dictionary references; regression coverage now includes a separate chapter 2 vocabulary fixture. This is not a full-page transcription or a semantic accuracy certification. The faint U+002D hyphen now has exactly the same horizontal advance as U+0020, retaining its tiny nonempty outline and 3% alpha. HarfBuzz tests check standalone and compound advances. Smart Book and the fallback fonts are unchanged.
