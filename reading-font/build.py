"""Build the standalone Smart Book reading font from Nôm Na Tống."""
import argparse
import json
import unicodedata as ud
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import uharfbuzz as hb
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL

def build(source, rules_path, output):
    data = json.loads(Path(rules_path).read_text(encoding="utf-8"))
    rules = data["rules"]
    compounds = data.get("compounds", {})
    font = TTFont(source)
    original_cmap = dict(font.getBestCmap())
    # Keep an actual U+002D glyph, with a nonzero outline and advance.
    # At 24px/em its dot is ~0.5 px; a color-capable renderer uses 3% alpha.
    # Monochrome renderers use the same tiny, nonempty outline.
    assert "glyf" in font and "COLR" not in font and "CPAL" not in font
    upem = font["head"].unitsPerEm
    dot = max(1, round(upem/48))
    advance = max(dot+1, round(upem/32))
    hyphen, layer = "nomReadingHyphen", "nomReadingHyphenInk"
    assert hyphen not in font.getGlyphOrder() and layer not in font.getGlyphOrder()
    order = font.getGlyphOrder() + [hyphen, layer]
    for glyph in (hyphen, layer):
        pen=TTGlyphPen(None)
        x=1; y=round(upem*0.28)
        pen.moveTo((x,y)); pen.lineTo((x+dot,y)); pen.lineTo((x+dot,y+dot)); pen.lineTo((x,y+dot)); pen.closePath()
        font["glyf"][glyph]=pen.glyph()
        font["hmtx"][glyph]=(advance,x)
    font.setGlyphOrder(order)
    for table in font["cmap"].tables:
        if table.isUnicode() and hasattr(table,"cmap") and 0x2d in table.cmap:
            table.cmap[0x2d]=hyphen
    font["COLR"]=buildCOLR({hyphen:[(layer,0)]},version=0,glyphMap=font.getReverseGlyphMap())
    font["CPAL"]=buildCPAL([[(0.5,0.5,0.5,0.03)]])
    cmap = font.getBestCmap()
    assert {cp:g for cp,g in cmap.items() if cp!=0x2d} == {cp:g for cp,g in original_cmap.items() if cp!=0x2d}

    alphabet = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
    alphabet.update(chr(cp) for cp in cmap if ud.category(chr(cp))[0] in "LMN" and "LATIN" in ud.name(chr(cp), ""))
    alphabet.update(chr(cp) for cp in cmap if ud.category(chr(cp)).startswith("M"))
    alphabet.update(c for word in list(rules)+list(compounds) for c in word + word.upper() if c!=" ")
    required = alphabet | set(" .,!?-") | set(rules.values()) | set("".join(compounds.values()))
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
    # Compound rules run before the generic syllable rules. Every syllable is
    # substituted independently, retaining the intervening space or real hyphen
    # and its own shaping cluster. Both separators match the same rule.
    fea.append("@Separator = ["+seq(" ")+" "+seq("-")+"];")
    compound_lookups = {}
    patterns = {}
    for phrase, target in sorted(compounds.items()):
        words=phrase.split()
        assert len(words)==len(target)
        for form in sorted({phrase,phrase.capitalize(),phrase.upper(),phrase.title()}):
            parts=[]
            for i,(word,char) in enumerate(zip(form.split(),target)):
                if i: parts.append("@Separator")
                gs=seq(word).split()
                key=(tuple(gs),seq(char))
                if key not in compound_lookups:
                    name=f"CWord{len(compound_lookups)}"
                    compound_lookups[key]=name
                    fea.append(f"lookup {name} useExtension {{ sub {' '.join(gs)} by {seq(char)}; }} {name};")
                parts.extend([g+"'" + (f" lookup {compound_lookups[key]}" if j==0 else "") for j,g in enumerate(gs)])
            marked=" ".join(p if p!="@Separator" else p+"'" for p in parts)
            plain=" ".join(p.split(" lookup ")[0] for p in marked.split(" @Separator' ")) if False else None
            guard=" ".join((p.split(" lookup ")[0] if p!="@Separator" else p+"'") for p in parts)
            patterns.setdefault(len(words),{})[guard]=marked
    fea.append("feature liga {")
    for n, entries in sorted(patterns.items(), reverse=True):
        fea.append(f"lookup Compound{n} useExtension {{")
        for guard,marked in sorted(entries.items(),key=lambda kv:(-len(kv[0]),kv[0])):
            fea.append(f"ignore sub @Word {guard}, {guard} @Word;")
            fea.append(f"sub {marked};")
        fea.append(f"}} Compound{n};")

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
    for nid, value in [(1,"Chu Nom Reading"),(2,"Regular"),(3,"ChuNomReading-0.3.0"),(4,"Chu Nom Reading Regular"),(6,"ChuNomReading-Regular"),(16,"Chu Nom Reading"),(17,"Regular")]:
        for platform, encoding, lang in [(3,1,0x409),(0,3,0)]:
            name.setName(value,nid,platform,encoding,lang)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    font.close()
    with TTFont(output) as generated:
        assert generated.getBestCmap() == cmap
        assert generated["glyf"][hyphen].numberOfContours > 0
        assert generated["hmtx"][hyphen][0] == advance
        assert 0 < generated["CPAL"].palettes[0][0].alpha < 16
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
    for phrase,target in compounds.items():
        for form in (phrase,phrase.capitalize(),phrase.upper(),ud.normalize("NFD",phrase)):
            for sep in (" ","-"):
                text=sep.join(form.split())
                expected=[gids[c] for c in sep.join(target)]
                assert shape(text)==expected, ("compound",text,shape(text),expected)
        assert shape("qzx"+phrase)==shape("qzx"+phrase,False) or shape("qzx"+phrase)!=[gids[c] for c in " ".join(target)], ("boundary",phrase)
    assert shape("phụ-nữ")==[gids[c] for c in "婦-女"]
    assert shape("-")==[gids["-"]]
    print(f"PASS: {len(compounds)} compound mappings with spaces/hyphens, nonempty low-alpha hyphen.")
    print(f"PASS: {len(rules)} rules; NFC/NFD, title/uppercase, boundaries, punctuation, native glyphs, unchanged cmap, liga off.")
    output.with_suffix(".fea").write_text("\n".join(fea)+"\n",encoding="utf-8")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("rules")
    p.add_argument("output")
    a = p.parse_args()
    build(a.source,a.rules,a.output)
