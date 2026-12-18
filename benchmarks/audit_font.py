#!/usr/bin/env python3
"""Measure actual GSUB shaping against independent historical and modern corpora."""
import argparse, collections as C, ctypes as ct, ctypes.util, hashlib, json, re, unicodedata as ud
from pathlib import Path
from fontTools.ttLib import TTFont
from orthography import Orthography, DEFAULT_REGISTRY, REFERENCE_LABELS

def nfc(s): return ud.normalize("NFC",s)
def han(c): return ud.name(c,"").startswith(("CJK UNIFIED IDEOGRAPH","CJK COMPATIBILITY IDEOGRAPH"))
def opaque(c):
    # Wikisource also preserves legacy Nôm codes in currently unassigned
    # Plane 6/7 positions. Count them for alignment only, never as gold.
    return ud.category(c)=="Co" or (0x60000<=ord(c)<0x80000 and ud.category(c)=="Cn")
def latin(c): return "LATIN" in ud.name(c,"") and ud.category(c).startswith("L")
def tokens(s):
    return [m for m in re.finditer(r"[^\W\d_]+",s) if all(latin(c) for c in m.group())]

class Info(ct.Structure):
    _fields_=[("codepoint",ct.c_uint32),("mask",ct.c_uint32),("cluster",ct.c_uint32),("var1",ct.c_uint32),("var2",ct.c_uint32)]
class Shaper:
    def __init__(self,path):
        self.lib=ct.CDLL(ctypes.util.find_library("harfbuzz"))
        def setup(name,restype,*argtypes):
            fn=getattr(self.lib,name);fn.restype=restype;fn.argtypes=argtypes;return fn
        ptr=ct.c_void_p; u32=ct.c_uint32; i=ct.c_int; char=ct.c_char_p
        self.blob=setup("hb_blob_create_from_file",ptr,char)(str(path).encode())
        assert self.blob
        self.face=setup("hb_face_create",ptr,ptr,ct.c_uint)(self.blob,0)
        self.font=setup("hb_font_create",ptr,ptr)(self.face)
        setup("hb_ot_font_set_funcs",None,ptr)(self.font)
        self.buf_create=setup("hb_buffer_create",ptr)
        self.buf_destroy=setup("hb_buffer_destroy",None,ptr)
        self.add=setup("hb_buffer_add_utf32",None,ptr,ct.POINTER(u32),i,ct.c_uint,i)
        self.guess=setup("hb_buffer_guess_segment_properties",None,ptr)
        self.setlang=setup("hb_buffer_set_language",None,ptr,ptr)
        self.lang=setup("hb_language_from_string",ptr,char,i)(b"vi",-1)
        self.shape=setup("hb_shape",None,ptr,ptr,ptr,ct.c_uint)
        self.infos=setup("hb_buffer_get_glyph_infos",ct.POINTER(Info),ptr,ct.POINTER(ct.c_uint))
        self.version=setup("hb_version_string",char)().decode()
        with TTFont(path) as f:
            self.gid_char=C.defaultdict(list);self.char_gid={}
            for cp,name in f.getBestCmap().items():
                c=chr(cp);gid=f.getGlyphID(name)
                self.char_gid[c]=gid
                if han(c): self.gid_char[gid].append(c)
            self.name=f["name"].getDebugName(3)
    def glyphs(self,txt):
        b=self.buf_create()
        arr=(ct.c_uint32*len(txt))(*map(ord,txt))
        self.add(b,arr,len(txt),0,len(txt));self.guess(b);self.setlang(b,self.lang)
        self.shape(self.font,b,None,0)
        n=ct.c_uint();inf=self.infos(b,ct.byref(n))
        out=[(inf[i].cluster,inf[i].codepoint) for i in range(n.value)]
        self.buf_destroy(b);return out
    def words(self,text):
        s=nfc(text); toks=tokens(s); glyphs=self.glyphs(s)
        # Cluster offsets are Unicode scalar indices, not UTF-8 byte offsets.
        out=[]; idx=0
        for t in toks:
            while idx<len(glyphs) and glyphs[idx][0]<t.start():idx+=1
            g=[]
            while idx<len(glyphs) and glyphs[idx][0]<t.end():g.append(glyphs[idx][1]);idx+=1
            rendered=self.gid_char.get(g[0],[]) if len(g)==1 else []
            out.append((t.group().lower(),tuple(rendered),tuple(g)))
        return out

def load_pairs(p):
    rows=[json.loads(line) for line in p.read_text().splitlines() if line.strip()]
    valid=[];skips=C.Counter()
    for r in rows:
        qn=nfc(r["qn"])
        expected=[c for c in r["nom"] if han(c) or opaque(c)]
        unexpected=[c for c in r["nom"] if not (han(c) or opaque(c) or c.isspace() or ud.category(c).startswith("P"))]
        ts=tokens(qn); words=tuple(t.group().lower() for t in ts)
        if unexpected or not r.get("printed_number") or not expected:
            skips["non-Han transcription/placeholder row"]+=1;continue
        if len(words)!=len(expected):
            skips["unequal syllable and ideograph counts"]+=1;continue
        # Non-Latin or digit tokens in QN usually denote editorial annotations.
        if any(c.isdigit() or han(c) or opaque(c) for c in qn):
            skips["editorial annotation in Quốc Ngữ"]+=1;continue
        valid.append((r,qn,words,expected))
    return rows, valid, skips

def report_counts(c):return dict(c)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--font",type=Path,required=True)
    p.add_argument("--rules",type=Path,required=True)
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--orthography",type=Path,default=DEFAULT_REGISTRY)
    a=p.parse_args()
    policy=Orthography(a.orthography)
    sh=Shaper(a.font)
    data=json.loads(a.rules.read_text()); rules=data["rules"]
    assert sh.words("tôi là người")[0][1] and rules["tôi"] in sh.words("tôi là người")[0][1]
    assert sh.words("thủ phạm")[0][1]==("首",)
    assert sh.words("Cedar Grove")[0][1]==()
    res={"input_sha256":{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(a.input.iterdir()) if f.is_file()},"font":sh.name,"font_sha256":hashlib.sha256(a.font.read_bytes()).hexdigest(),"harfbuzz":sh.version,"modern":{},"historical":{}}
    res["orthography"]={"version":policy.version,"sha256":policy.sha256,"context_review":policy.review_contexts(sh)}
    # Count actual rendered Han glyphs by token, not lookup-table membership.
    modern_missing=C.Counter();modern_changed=C.Counter();modern_total=C.Counter();modern_seen=set()
    for f in sorted(a.input.glob("*.txt")):
        c=C.Counter();missing=C.Counter();types=set();rendered_types=set();changed=C.Counter()
        for line in f.read_text().splitlines():
            if not line.strip():continue
            if line in modern_seen:c["duplicate_sentences_across_inputs"]+=1
            modern_seen.add(line)
            c["sentences"]+=1
            for w,g,ids in sh.words(line):
                c["tokens"]+=1;types.add(w)
                if g:
                    c["rendered"]+=1;rendered_types.add(w)
                    if w not in rules:c["compound_only"]+=1
                    elif rules[w] not in g:c["context_changed"]+=1;changed[(w,rules[w],g[0])]+=1
                else:
                    c["unrendered"]+=1;missing[w]+=1
                    if 0 in ids:c["missing_glyph_tokens"]+=1
            # Integrity: normalized and decomposed Latin should shape identically, on a deterministic 10% subset.
            if c["sentences"]%10==0:
                c["nfd_checked"]+=1
                if [x[1] for x in sh.glyphs(nfc(line))]!=[x[1] for x in sh.glyphs(ud.normalize("NFD",line))]:c["nfd_diff"]+=1
        c["types"]=len(types);c["types_rendered_at_least_once"]=len(rendered_types)
        modern_missing.update(missing);modern_changed.update(changed);modern_total.update({k:v for k,v in c.items() if k not in ("types","types_rendered_at_least_once")})
        res["modern"][f.stem]={"counts":report_counts(c),"missing_top":missing.most_common(40),"context_changes_top":[[*k,v] for k,v in changed.most_common(30)]}
    res["modern_total"]={"counts":report_counts(modern_total),"missing_top":modern_missing.most_common(100),"context_changes_top":[[*k,v] for k,v in modern_changed.most_common(50)]}
    sets={f.stem:load_pairs(f) for f in sorted(a.input.glob("*.jsonl"))}
    # Other reference spellings allowed only for the exact same normalized syllable line.
    # This is deliberately not a generic "any character with this reading" score.
    alternate=C.defaultdict(set)
    for name,(_,valid,_) in sets.items():
        for r,qn,words,expected in valid:
            for i,ch in enumerate(expected):
                if han(ch):alternate[(name,words,i)].add(ch)
    hist_total=C.Counter();all_mismatches=C.Counter();all_context=C.Counter();all_hist_missing=C.Counter();all_policy_variants=C.Counter();all_policy_review=C.Counter()
    for name,(rows,valid,skips) in sets.items():
        c=C.Counter(rows=len(rows),aligned_rows=len(valid));mismatch=C.Counter();variants=C.Counter();word_counts=C.Counter();context=C.Counter();hist_missing=C.Counter();policy_variants=C.Counter();policy_review=C.Counter();policy_counts=C.Counter({k:0 for k in REFERENCE_LABELS})
        for r,qn,words,expected in valid:
            shaped=sh.words(qn)
            assert tuple(w for w,g,ids in shaped)==words
            checked=[]
            for i,((w,g,ids),ref) in enumerate(zip(shaped,expected)):
                c["aligned_tokens"]+=1
                if g:c["rendered"]+=1
                else:c["unrendered"]+=1
                if not han(ref):
                    c["reference_opaque_unscored"]+=1;continue
                c["scored"]+=1;word_counts[w]+=1
                exact=ref in g
                if exact:c["exact"]+=1
                alt=set().union(*(alternate.get((other,words,i),set()) for other in sets if other!=name and other.split("-")[0]==name.split("-")[0]))
                altmatch=bool(alt.intersection(g))
                label,group=policy.classify_reference(words,i,ref,g,alt)
                policy_counts[label]+=1
                if label=="documented_variant":policy_variants[(group,w,g[0],ref)]+=1
                elif label=="unresolved_disagreement":policy_review[(w,g[0],ref)]+=1
                if exact or altmatch:c["exact_or_other_edition"]+=1
                if altmatch and not exact:
                    c["other_edition_only"]+=1;variants[(w,g[0],ref)]+=1
                if rules.get(w)==ref:c["isolated_default_exact"]+=1
                if g and not exact:
                    c["converted_but_disagree"]+=1
                    mismatch[(w,g[0],ref)]+=1
                if not g:
                    c["unrendered_scored"]+=1;hist_missing[w]+=1
                if g and rules.get(w) and rules[w] not in g:
                    c["context_changed"]+=1
                    if exact:c["context_change_improved"]+=1
                    elif rules[w]==ref:c["context_change_harmed"]+=1
                    else:c["context_change_neither_exact"]+=1
                    context[(w,rules[w],g[0],ref)]+=1
                checked.append(exact)
            if checked and all(checked) and len(checked)==len(expected):c["entire_line_exact"]+=1
        assert sum(policy_counts.values())==c["scored"]
        assert policy_counts["exact_reference"]==c["exact"]
        assert policy_counts["unconverted"]==c["unrendered_scored"]
        for label,count in policy_counts.items():c["policy_"+label]=count
        c["policy_exact_or_documented_variant"]=policy_counts["exact_reference"]+policy_counts["documented_variant"]
        hist_total.update(c);all_mismatches.update(mismatch);all_context.update(context);all_hist_missing.update(hist_missing)
        all_policy_variants.update(policy_variants);all_policy_review.update(policy_review)
        res["historical"][name]={"documented_variant_top":[[*k,v] for k,v in policy_variants.most_common(100)],"unresolved_disagreement_top":[[*k,v] for k,v in policy_review.most_common(100)],"counts":report_counts(c),"skip_reasons":report_counts(skips),"missing_top":hist_missing.most_common(100),"mismatch_top":[[*k,v] for k,v in mismatch.most_common(100)],"alternate_only_top":[[*k,v] for k,v in variants.most_common(30)],"context_changes_top":[[*k,v] for k,v in context.most_common(50)]}
    res["historical_total"]={"documented_variant_top":[[*k,v] for k,v in all_policy_variants.most_common(150)],"unresolved_disagreement_top":[[*k,v] for k,v in all_policy_review.most_common(150)],"counts":report_counts(hist_total),"missing_top":all_hist_missing.most_common(100),"mismatch_top":[[*k,v] for k,v in all_mismatches.most_common(150)],"context_changes_top":[[*k,v] for k,v in all_context.most_common(80)]}
    a.output.write_text(json.dumps(res,ensure_ascii=False,indent=2)+"\n")
    for group in ("modern","historical"):
        for name,val in res[group].items():print(name,val["counts"],val.get("skip_reasons",""))
        print(group,"TOTAL",res[group+"_total"]["counts"])
    print("Top modern gaps",modern_missing.most_common(20))
    print("Top historical disagreements",all_mismatches.most_common(20))
if __name__=="__main__":main()
