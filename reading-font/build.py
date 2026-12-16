"""Build the standalone Smart Book reading font from Nôm Na Tống."""
import argparse
import json
import unicodedata as ud
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import uharfbuzz as hb

def build(source, rules_path, output):
    rules = json.loads(Path(rules_path).read_text(encoding="utf-8"))["rules"]
    font = TTFont(source)
    cmap = font.getBestCmap()
    alphabet = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
    alphabet.update(chr(cp) for cp in cmap if ud.category(chr(cp))[0] in "LMN" and "LATIN" in ud.name(chr(cp), ""))
    alphabet.update(chr(cp) for cp in cmap if ud.category(chr(cp)).startswith("M"))
    alphabet.update(c for word in rules for c in word + word.upper())
    required = alphabet | set(" .,!?-") | set(rules.values())
    missing = sorted(c for c in required if ord(c) not in cmap)
    if missing:
        raise ValueError("Missing source characters: " + ", ".join(f"{c} U+{ord(c):04X}" for c in missing))
    def seq(text):
        return " ".join(cmap[ord(c)] for c in text)
    word_glyphs = sorted({cmap[ord(c)] for c in alphabet})
    # One direct substitution lookup and one boundary guard per syllable length.
    # This avoids thousands of independently scanned lookups on every text run.
    by_len = {}
    seen = {}
    for word, target in rules.items():
        assert ud.normalize("NFC", word) == word and len(target) == 1
        for form in {word, word.capitalize(), word.upper()}:
            glyphs = seq(form)
            if glyphs in seen and seen[glyphs] != seq(target):
                raise ValueError(f"Conflicting glyph sequence: {form}")
            seen[glyphs] = seq(target)
            by_len.setdefault(len(form), {})[glyphs] = seq(target)
    fea = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "@Word = [" + " ".join(word_glyphs) + "];"]
    for n, entries in sorted(by_len.items(), reverse=True):
        fea.append(f"lookup Direct{n} useExtension {{")
        for glyphs, target in sorted(entries.items()):
            fea.append(f"sub {glyphs} by {target};")
        fea.append(f"}} Direct{n};")
    fea.append("feature liga {")
    for n in sorted(by_len, reverse=True):
        fea.append(f"lookup Guard{n} useExtension {{")
        fea.append("ignore sub @Word @Word';")
        fea.append("ignore sub " + " ".join(["@Word'"]*n) + " @Word;")
        fea.append(f"sub @Word' lookup Direct{n}" + " @Word'"*(n-1) + ";")
        fea.append(f"}} Guard{n};")
    fea.append("} liga;")
    # Standalone experiment: replace upstream GSUB, keep cmap, outlines and GPOS.
    # The unmodified upstream font and Magisk fallback remain independent.
    if "GSUB" in font:
        del font["GSUB"]
    addOpenTypeFeaturesFromString(font, "\n".join(fea), tables=["GSUB"])
    name = font["name"]
    for rec in list(name.names):
        if rec.nameID in (1, 2, 3, 4, 6, 16, 17, 21, 22):
            name.removeNames(rec.nameID, rec.platformID, rec.platEncID, rec.langID)
    for nid, value in [(1,"Chu Nom Reading"),(2,"Regular"),(3,"ChuNomReading-0.2.0"),(4,"Chu Nom Reading Regular"),(6,"ChuNomReading-Regular"),(16,"Chu Nom Reading"),(17,"Regular")]:
        for platform, encoding, lang in [(3,1,0x409),(0,3,0)]:
            name.setName(value,nid,platform,encoding,lang)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    font.close()
    with TTFont(output) as generated:
        assert generated.getBestCmap() == cmap
        gids = {c: generated.getGlyphID(g) for c,g in ((chr(cp),glyph) for cp,glyph in cmap.items())}
    face = hb.Face(output.read_bytes())
    hfont = hb.Font(face)
    def shape(text, enabled=True):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        buf.language = "vi"
        hb.shape(hfont, buf, {"liga":enabled})
        return [g.codepoint for g in buf.glyph_infos]
    for word,target in rules.items():
        for form in (word,word.capitalize(),word.upper(),ud.normalize("NFD",word)):
            assert shape(form) == [gids[target]], (form,shape(form),gids[target])
        for form in ("qzx"+word,word+"qzx"):
            assert shape(form) == shape(form,False), ("boundary",form,shape(form))
        assert shape(word,False) != [gids[target]], ("disabled",word)
        assert shape(target) == [gids[target]]
    assert shape("người, trời!") == [gids[c] for c in "𠊛, 𡗶!"]
    assert shape("người-trời") == [gids[c] for c in "𠊛-𡗶"]
    assert shape("123") == [gids[c] for c in "123"]
    print(f"PASS: {len(rules)} rules; NFC/NFD, title/uppercase, boundaries, punctuation, native glyphs, unchanged cmap, liga off.")
    output.with_suffix(".fea").write_text("\n".join(fea)+"\n",encoding="utf-8")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("rules")
    p.add_argument("output")
    a = p.parse_args()
    build(a.source,a.rules,a.output)
