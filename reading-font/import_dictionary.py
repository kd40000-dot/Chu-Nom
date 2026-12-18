"""Import Unicode readings, rank by exact Rime candidates, report all choices."""
import argparse, collections, json, re, unicodedata as ud, zipfile
from pathlib import Path
from fontTools.ttLib import TTFont

def telex(word):
    base = []
    tone = ""
    tones = {"\u0301":"s","\u0300":"f","\u0309":"r","\u0303":"x","\u0323":"j"}
    shapes = {"\u0302":None,"\u0306":"w","\u031b":"w"}
    for c in ud.normalize("NFD",word):
        if c in tones:
            if tone: raise ValueError(word)
            tone=tones[c]
        elif c in shapes:
            base.append(base[-1] if shapes[c] is None else shapes[c])
        elif c=="đ": base.append("dd")
        elif "a"<=c<="z": base.append(c)
        else: raise ValueError(word)
    return "".join(base)+tone

def main():
    p=argparse.ArgumentParser()
    for arg in ("font","unihan","rime","curated","out","revision"):
        p.add_argument(arg)
    a=p.parse_args()
    cmap=TTFont(a.font).getBestCmap()
    candidates=collections.defaultdict(set)
    unsupported=collections.defaultdict(set)
    with zipfile.ZipFile(a.unihan) as z:
        with z.open("Unihan_Readings.txt") as f:
            for raw in f:
                line=raw.decode("utf-8").strip()
                if not line or line.startswith("#"): continue
                cp,prop,value=line.split("\t",2)
                if prop!="kVietnamese": continue
                char=chr(int(cp[2:],16))
                for reading in value.split():
                    word=ud.normalize("NFC",reading.lower())
                    try: code=telex(word)
                    except (ValueError,IndexError): continue
                    if not re.fullmatch("[a-z]+",code): continue
                    if not all(ord(c) in cmap for c in word+word.upper()): continue
                    (candidates if ord(char) in cmap else unsupported)[word].add(char)
    by_code=collections.defaultdict(set)
    for word in candidates: by_code[telex(word)].add(word)
    weights=collections.defaultdict(dict)
    for line in Path(a.rime).read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("#"): continue
        cols=line.split("\t")
        if len(cols)<2: continue
        char,code=cols[:2]
        if len(char)!=1 or code not in by_code: continue
        # Exact candidate plus independent Unicode pronunciation; never infer a reading
        # from a tone-stripped input alias.
        try: weight=float(cols[2].strip().rstrip("%")) if len(cols)>2 else 1.0
        except ValueError: continue
        for word in by_code[code]:
            if char in candidates[word]:
                weights[word][char]=max(weight,weights[word].get(char,float("-inf")))
    curated_doc=json.loads(Path(a.curated).read_text(encoding="utf-8"))
    curated=curated_doc["rules"]
    rules={}
    audit={}
    for word,chars in sorted(candidates.items()):
        ranked=sorted(chars,key=lambda c:(-weights[word].get(c,float("-inf")),ord(c)))
        if word in curated: choice,reason=curated[word],"manual-curated"
        elif len(chars)==1 and not unsupported[word]: choice,reason=ranked[0],"unique-unihan"
        elif ranked[0] in weights[word] and (len(ranked)==1 or weights[word][ranked[0]]>weights[word].get(ranked[1],float("-inf"))):
            choice,reason=ranked[0],"rime-ranked-provisional"
        else: choice,reason=None,"unresolved"
        if choice: rules[word]=choice
        audit[word]={"chosen":choice,"reason":reason,"candidates":ranked,"rank_weights":weights[word],"unsupported":sorted(unsupported[word])}
    for word,char in curated.items():
        assert ord(char) in cmap, (word,char)
        rules[word]=char
        audit.setdefault(word,{"chosen":char,"reason":"manual-curated","candidates":[]})
    # Compound entries must have one supported Han ideograph per syllable and
    # every reading must independently match the Unicode candidates or a manual rule.
    # Include every eligible, uniquely ranked compound; retain tied candidates for review.
    compound_options=collections.defaultdict(dict)
    for line in Path(a.rime).read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("#"): continue
        cols=line.split("\t")
        if len(cols)<2: continue
        chars,code=cols[:2]
        codes=code.split()
        if not 2 <= len(codes) <= 5 or len(chars)!=len(codes): continue
        if not all(ord(c) in cmap and "CJK" in ud.name(c,"") for c in chars): continue
        readings=[]
        for ch,part in zip(chars,codes):
            valid=[w for w in by_code.get(part,()) if ch in candidates[w] or curated.get(w)==ch]
            if len(valid)!=1: break
            readings.append(valid[0])
        if len(readings)!=len(chars): continue
        word=" ".join(readings)
        try: weight=float(cols[2].strip().rstrip("%")) if len(cols)>2 else 1.0
        except ValueError: continue
        compound_options[word][chars]=max(weight,compound_options[word].get(chars,float("-inf")))
    ranked_compounds=[]
    for word,options in compound_options.items():
        ranked=sorted(options,key=lambda c:(-options[c],c))
        if len(ranked)==1 or options[ranked[0]]>options[ranked[1]]:
            ranked_compounds.append((word,ranked[0],options[ranked[0]]))
    ranked_compounds.sort(key=lambda t:(-t[2],t[0]))
    compounds={word:chars for word,chars,_ in ranked_compounds}
    manual=curated_doc.get("compounds",{})
    for word,chars in manual.items():
        assert len(word.split())==len(chars) and all(ord(c) in cmap for c in chars), (word,chars)
        compounds[word]=chars
    # Curated meanings have explicit provenance. Keep attested compounds
    # distinct from compositions assembled from attested syllable readings.
    verified=curated_doc.get("verified_compounds",{})
    composed=curated_doc.get("composed_compounds",{})
    assert not (verified.keys() & composed.keys())
    for word,evidence in verified.items():
        assert manual.get(word)==evidence["target"] and evidence["source"] and evidence["sense"], (word,evidence)
    for word,evidence in composed.items():
        assert manual.get(word)==evidence["target"] and evidence["sources"] and evidence["sense"], (word,evidence)
    vocab_evidence=curated_doc.get("vocabulary_evidence",{})
    for word,evidence in vocab_evidence.items():
        assert rules.get(word)==evidence["target"] and evidence["source"] and evidence["sense"], (word,evidence)
    corpus_priority=curated_doc.get("corpus_priority_vocabulary",{})
    assert not (corpus_priority.keys() & vocab_evidence.keys())
    assert len(corpus_priority)==95, "Alpha 9 corpus vocabulary fixture incomplete"
    for word,evidence in corpus_priority.items():
        assert curated.get(word)==rules.get(word)==evidence["target"] and evidence["source"] and evidence["sense"], (word,evidence)
        assert ord(evidence["target"]) in cmap
        assert evidence["reference_occurrences"] >= 0
        if evidence["reference_occurrences"]:
            assert evidence["example_quoc_ngu"]
    alpha10=curated_doc.get("alpha10_default_evidence",{})
    for word,evidence in alpha10.items():
        assert curated.get(word)==rules.get(word)==evidence["target"] and evidence["source"].startswith("https://") and evidence["sense"], (word,evidence)
        assert ord(evidence["target"]) in cmap
    context_examples=curated_doc.get("context_examples",{})
    for phrase,target in context_examples.items():
        assert len(phrase.split())==len(target) and all(ord(c) in cmap for c in target), (phrase,target)
    out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    (out/"linguistic-evidence.json").write_text(json.dumps({"vocabulary":vocab_evidence,"corpus_priority_vocabulary":corpus_priority,"alpha10_default_evidence":alpha10,"verified_compounds":verified,"composed_compounds":composed,"context_examples":context_examples},ensure_ascii=False,indent=2)+"\n")
    (out/"compound-candidates.json").write_text(json.dumps({"selected":compounds,"candidates":compound_options,"manual":manual},ensure_ascii=False,indent=2)+"\n")

    (out/"rules.json").write_text(json.dumps({"source":"Unicode Unihan 17.0.0 + Nôm Na Việt Rime "+a.revision,"rules":rules,"compounds":compounds,"context_examples":context_examples},ensure_ascii=False,indent=2)+"\n")
    (out/"candidates.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n")
    counts=collections.Counter(x["reason"] for x in audit.values())
    sample="Tôi không bị điên đâu. Tôi đã tìm thấy một con kỳ lân. Để tôi kể từ đầu. Lúc đó đã rất khuya tôi chuẩn bị hết ca trực thì đồn cảnh sát nhận được một cuộc gọi. Người ta phát hiện một phụ nữ bị đâm trong khu rừng gần đường cao tốc địa phương. Họ nói sẽ điều tra nhưng cuối cùng chẳng làm gì cả."
    # Regression vocabulary observed unconverted on the Alpha 4 device.
    device_sample="Chào mọi người. Các bạn. Nói đùa. Thật. Phòng cảnh sát. Đàn ông."
    device_tokens=re.findall(r"[^\W\d_]+",device_sample.lower(),re.UNICODE)
    device_missing=sorted(set(device_tokens)-rules.keys())
    assert not device_missing, ("Alpha 4 screenshot vocabulary regression",device_missing)
    # The second chapter exposed further missing syllables. This is a
    # vocabulary fixture, not a reconstruction of the entire screenshot.
    chapter2_sample="lục soát vẫn sáng dừng chất lánh máu cách quái trôi án mạng buổi giữa sống khẳng gạt phắt rồi mình cầu cứu đồng lao cạnh những cái bằng ghép thành tỏa chức vực từng"
    chapter2_tokens=chapter2_sample.split()
    chapter2_missing=sorted(set(chapter2_tokens)-rules.keys())
    assert not chapter2_missing, ("Chapter 2 screenshot vocabulary regression",chapter2_missing)
    chapter3_remaining="hụt suýt đại phạm tránh bài sót nhé".split()
    chapter3_remaining_missing=sorted(set(chapter3_remaining)-rules.keys())
    assert not chapter3_remaining_missing, ("Alpha 8 screenshot vocabulary regression",chapter3_remaining_missing)
    tokens=re.findall(r"[^\W\d_]+",sample.lower(),re.UNICODE)
    stats={"rules":len(rules),"readings":len(audit),"compounds":len(compounds),"compound_candidates":len(compound_options),"decision_counts":dict(counts),"sample_tokens":len(tokens),"sample_mapped":sum(w in rules for w in tokens),"sample_unmapped":sorted(set(tokens)-rules.keys()),"device_sample_tokens":len(device_tokens),"device_sample_mapped":sum(w in rules for w in device_tokens),"device_sample_unmapped":device_missing,"chapter2_tokens":len(chapter2_tokens),"chapter2_mapped":sum(w in rules for w in chapter2_tokens),"chapter2_unmapped":chapter2_missing,"chapter3_vocabulary_checked":len(vocab_evidence),"chapter3_remaining_tokens":len(chapter3_remaining),"chapter3_remaining_mapped":sum(w in rules for w in chapter3_remaining),"chapter3_remaining_unmapped":chapter3_remaining_missing,"verified_compounds":len(verified),"composed_compounds":len(composed),"context_examples":len(context_examples),"rime_commit":a.revision}
    stats["corpus_priority_vocabulary_checked"]=len(corpus_priority)
    stats["alpha10_default_evidence_checked"]=len(alpha10)
    (out/"coverage.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(stats,ensure_ascii=False))
    assert len(rules)>100, "Dictionary import unexpectedly small"

if __name__=="__main__": main()
