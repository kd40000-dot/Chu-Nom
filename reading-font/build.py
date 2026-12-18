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
    advance = font['hmtx'][original_cmap[0x20]][0]
    assert advance > dot, 'Normal space must accommodate the faint hyphen outline'
    hyphen, layer = "nomReadingHyphen", "nomReadingHyphenInk"
    assert hyphen not in font.getGlyphOrder() and layer not in font.getGlyphOrder()
    order = font.getGlyphOrder() + [hyphen, layer]
    for glyph in (hyphen, layer):
        pen=TTGlyphPen(None)
        x=(advance-dot)//2; y=round(upem*0.28)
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
    # Tokenize compound participants into temporary unencoded syllable glyphs.
    # This preserves syllable identity (even for homographs), and reduces
    # compound matching to short contextual single substitutions.
    participants = sorted({w for phrase in compounds for w in phrase.split()})
    tokens = {}
    defaults = {}
    restore = {}
    glyph_order = font.getGlyphOrder()
    by_len = {}
    seen = {}
    def add_direct(form, dest):
        glyphs = seq(form)
        if glyphs in seen and seen[glyphs] != dest:
            raise ValueError(f"Conflicting glyph sequence: {form}")
        seen[glyphs] = dest
        by_len.setdefault(len(form), {})[glyphs] = dest
    def new_token(word, form, dest):
        token = f"nomToken{len(glyph_order)}"
        assert token not in font["glyf"]
        glyph_order.append(token)
        font["glyf"][token] = TTGlyphPen(None).glyph()
        font["hmtx"][token] = (upem, 0)
        if dest:
            defaults[token] = dest
        else:
            restore[token] = seq(form)
        return token
    for word in participants:
        forms = sorted({word, word.capitalize(), word.upper()})
        dest = seq(rules[word]) if word in rules else None
        shared = new_token(word, word, dest) if dest else None
        tokens[word] = []
        for form in forms:
            token = shared or new_token(word, form, None)
            add_direct(form, token)
            if token not in tokens[word]:
                tokens[word].append(token)
    for word, target in rules.items():
        assert ud.normalize("NFC", word) == word and len(target) == 1
        if word not in tokens:
            for form in {word, word.capitalize(), word.upper()}:
                add_direct(form, seq(target))
    assert len(glyph_order) <= 65535
    font.setGlyphOrder(glyph_order)
    fea = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "@Word = [" + " ".join(word_glyphs) + "];"]
    fea.append("@Separator = ["+seq(" ")+" "+seq("-")+"];")
    classes = {}
    for i, (word, glyphs) in enumerate(tokens.items()):
        classes[word] = f"@Token{i}"
        fea.append(classes[word]+" = ["+" ".join(glyphs)+"];")
    for n, entries in sorted(by_len.items(), reverse=True):
        fea.append(f"lookup Direct{n} useExtension {{")
        for glyphs, target in sorted(entries.items()):
            fea.append(f"sub {glyphs} by {target};")
        fea.append(f"}} Direct{n};")
    # Group alternative target mappings into a small number of reusable
    # SingleSubst lookups, instead of creating one lookup per syllable/form.
    targets = {}
    for phrase, target in compounds.items():
        assert len(phrase.split()) == len(target)
        for word, char in zip(phrase.split(),target):
            targets.setdefault(word,set()).add(char)
    choices = {word: sorted(chars) for word, chars in targets.items()}
    for k in range(max((len(v) for v in choices.values()), default=0)):
        fea.append(f"lookup Choice{k} useExtension {{")
        for word, chars in sorted(choices.items()):
            if k < len(chars):
                fea.append(f"sub {classes[word]} by {seq(chars[k])};")
        fea.append(f"}} Choice{k};")
    fea.append("feature liga {")
    for n in sorted(by_len, reverse=True):
        fea.append(f"lookup Guard{n} useExtension {{")
        fea.append("ignore sub @Word @Word';")
        fea.append("ignore sub " + " ".join(["@Word'"]*n) + " @Word;")
        fea.append(f"sub @Word' lookup Direct{n}" + " @Word'"*(n-1) + ";")
        fea.append(f"}} Guard{n};")
    # Longest expressions first. Converted tokens cease to participate in
    # subsequent matches. The actual separator glyph is never substituted.
    for n in sorted({len(p.split()) for p in compounds},reverse=True):
        fea.append(f"lookup Compound{n} useExtension {{")
        for phrase,target in sorted(compounds.items()):
            if len(phrase.split()) != n: continue
            marked = " @Separator' ".join(
                f"{classes[word]}' lookup Choice{choices[word].index(char)}"
                for word,char in zip(phrase.split(),target))
            fea.append(f"sub {marked};")
        fea.append(f"}} Compound{n};")
    if defaults:
        fea.append("lookup ResolveDefault useExtension {")
        for token,target in sorted(defaults.items()):
            fea.append(f"sub {token} by {target};")
        fea.append("} ResolveDefault;")
    # Unknown standalone syllables retain their Latin glyphs, including case.
    # Split single- and multiple-substitution types into separate lookups.
    for multi in (False,True):
        entries = [(t,g) for t,g in sorted(restore.items()) if (" " in g)==multi]
        if entries:
            name = "RestoreMultiple" if multi else "RestoreSingle"
            fea.append(f"lookup {name} useExtension {{")
            for token,glyphs in entries:
                fea.append(f"sub {token} by {glyphs};")
            fea.append(f"}} {name};")
    fea.append("} liga;")
    print(f"Compound participants: {len(tokens)}; temporary glyphs: {len(defaults)+len(restore)}; alternative lookups: {max((len(v) for v in choices.values()),default=0)}",flush=True)
    # Standalone experiment: replace upstream GSUB, keep cmap, outlines and GPOS.
    # The unmodified upstream font and Magisk fallback remain independent.
    if "GSUB" in font:
        del font["GSUB"]
    addOpenTypeFeaturesFromString(font, "\n".join(fea), tables=["GSUB"])
    name = font["name"]
    for rec in list(name.names):
        if rec.nameID in (1, 2, 3, 4, 6, 16, 17, 21, 22):
            name.removeNames(rec.nameID, rec.platformID, rec.platEncID, rec.langID)
    for nid, value in [(1,"Chu Nom Reading"),(2,"Regular"),(3,"ChuNomReading-0.10.0"),(4,"Chu Nom Reading Regular"),(6,"ChuNomReading-Regular"),(16,"Chu Nom Reading"),(17,"Regular")]:
        for platform, encoding, lang in [(3,1,0x409),(0,3,0)]:
            name.setName(value,nid,platform,encoding,lang)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    font.close()
    with TTFont(output) as generated:
        assert generated.getBestCmap() == cmap
        assert generated["glyf"][hyphen].numberOfContours > 0
        assert generated["hmtx"][hyphen][0] == advance == generated["hmtx"][cmap[0x20]][0]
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
    assert shape("Cedar Grove") == shape("Cedar Grove",False), "Foreign name regression"
    print("PASS: sample foreign name Cedar Grove remains Latin.")
    for phrase,target in compounds.items():
        for form in (phrase,phrase.capitalize(),phrase.upper(),ud.normalize("NFD",phrase)):
            for sep in (" ","-"):
                text=sep.join(form.split())
                expected=[gids[c] for c in sep.join(target)]
                assert shape(text)==expected, ("compound",text,shape(text),expected)
        assert shape("qzx"+phrase)==shape("qzx"+phrase,False) or shape("qzx"+phrase)!=[gids[c] for c in " ".join(target)], ("boundary",phrase)
    for word in set(participants)-rules.keys():
        for form in (word,word.capitalize(),word.upper()):
            assert shape(form)==shape(form,False), ("restore",form)
    # Context windows from the vocabulary review: validate competing
    # compound senses in running text, not just isolated words.
    for phrase,target in data.get("context_examples",{}).items():
        for separator in (" ","-"):
            expected=[gids[c] for c in separator.join(target)]
            for form in (phrase,phrase.capitalize(),phrase.upper(),ud.normalize("NFD",phrase)):
                text=separator.join(form.split())
                assert shape(text)==expected, ("context",text,shape(text),expected)
                assert shape("("+text+"),")==[gids["("]]+expected+[gids[")"],gids[","]], ("context punctuation",text)
    print(f"PASS: {len(data.get('context_examples',{}))} contextual regression windows in NFC/NFD, space/hyphen, case and punctuation.")
    assert shape("phụ-nữ")==[gids[c] for c in "婦-女"]
    assert shape("-")==[gids["-"]]
    def width(text):
        buf=hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); buf.language="vi"
        hb.shape(hfont,buf,{"liga":True})
        return sum(p.x_advance for p in buf.glyph_positions)
    assert width("-")==width(" ")==advance
    assert width("phụ-nữ")==width("phụ nữ")
    print(f"PASS: hyphen and space both advance {advance} font units; compound widths equal.")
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
