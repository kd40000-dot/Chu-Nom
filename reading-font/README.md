# Chu Nom Reading (alpha 1)

Standalone font for Smart Book's **book text only**. Select the generated TTF in the reader font setting; do not install it as a system font. The existing Magisk fallback module is independent and unchanged. Keep your regular fonts for translations and the interface.

The default OpenType `liga` feature renders matched Quốc Ngữ syllables as Nôm Na Tống ideographs. Text remains Quốc Ngữ for copying, selection, dictionary, translation and export. Unmatched text remains Latin. Spaces and punctuation remain in this version. Rules use full syllable boundaries, support lowercase, title case and uppercase; the CI test checks NFC and NFD shaping.

`rules.json` contains 25 initial attested mappings (not a complete dictionary or semantic converter). See https://chunom.org/pages/ for reference. Contextual homonyms and compound rules will be added after Smart Book rendering is verified. The prototype replaces upstream GSUB in the derivative only; upstream glyphs, cmap and GPOS remain. Native Hán-Nôm fallback retains the original upstream fonts.

## Build
Use the separate Reading font workflow artifact. It includes the TTF, generated feature source, original license, rules, and checksum. Automated HarfBuzz shaping tests do not establish device/app compatibility.

## Device test
Select the TTF for the book text; test `Tôi là người. Một nhà, trời, nước.` and selection/dictionary/highlights. Verify that translations and UI remain normal. Unknown words should still be legible.
