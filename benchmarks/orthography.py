#!/usr/bin/env python3
"""Versioned, evidence-scoped Nôm spelling policy and conservative audit labels."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import unicodedata as ud

DEFAULT_REGISTRY = Path(__file__).with_name("orthography.json")
REFERENCE_LABELS = (
    "exact_reference", "documented_variant", "other_edition_only",
    "unresolved_disagreement", "unconverted",
)
CONTEXT_LABELS = (
    "preferred", "valid_variant", "wrong_sense", "incorrect", "unconverted", "unresolved",
)

def normalize(word):
    return ud.normalize("NFC", word).casefold()

def ideograph(ch):
    return len(ch) == 1 and ud.name(ch, "").startswith(
        ("CJK UNIFIED IDEOGRAPH", "CJK COMPATIBILITY IDEOGRAPH")
    )

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sources_ok(sources):
    return isinstance(sources, list) and bool(sources) and all(
        isinstance(s, str) and s.startswith("https://") for s in sources
    )

def words(text):
    return tuple(normalize(w) for w in re.findall(r"[^\W\d_]+", text))

class Orthography:
    def __init__(self, path=DEFAULT_REGISTRY):
        self.path = Path(path)
        raw = self.path.read_bytes()
        self.sha256 = hashlib.sha256(raw).hexdigest()
        self.data = json.loads(raw)
        require(self.data["schema_version"] == 1, "Unsupported orthography schema")
        self.version = self.data["policy_version"]
        self.pairs = {}
        self.groups = defaultdict(list)
        self.cases = self.data["context_cases"]
        ids = set()
        for group in self.data["groups"]:
            ident, reading, preferred = group["id"], group["reading"], group["preferred"]
            forms = group["forms"]
            require(ident not in ids, f"Duplicate ID: {ident}")
            ids.add(ident)
            require(reading == normalize(reading) and words(reading) == (reading,), f"Invalid reading: {reading}")
            require(group["sense"] and group["rationale"] and sources_ok(group["sources"]), f"Missing evidence: {ident}")
            require(len(set(forms)) == len(forms) >= 2 and preferred in forms and all(ideograph(c) for c in forms), f"Invalid forms: {ident}")
            require(bool(group["pairs"]), f"Missing acceptance pairs: {ident}")
            exclusions = []
            for item in group["excluded_contexts"]:
                ts, i = words(item["phrase"]), item["index"]
                require(0 <= i < len(ts) and ts[i] == reading, f"Invalid exclusion: {ident}")
                exclusions.append((ts, i))
            for a,b in group["pairs"]:
                require(a != b and a in forms and b in forms, f"Invalid acceptance pair: {ident}")
                key = (reading, a, b)
                require(key not in self.pairs, f"Duplicate pair: {key}")
                self.pairs[key] = (ident, exclusions)
            self.groups[reading].append(group)
        for case in self.cases:
            ident = case["id"]
            require(ident not in ids, f"Duplicate ID: {ident}")
            ids.add(ident)
            ts, i = words(case["text"]), case["index"]
            require(0 <= i < len(ts), f"Bad case index: {ident}")
            require(case["sense"] and sources_ok(case["sources"]), f"Missing evidence: {ident}")
            chars = [case["preferred"]] + case["valid_variants"] + case["wrong_sense"] + case["incorrect"]
            require(len(chars) == len(set(chars)) and all(ideograph(ch) for ch in chars), f"Conflicting case labels: {ident}")

    def equivalent(self, sequence, index, reference, rendered):
        """Return evidence group ID for an explicit directed pair; never traverse a graph."""
        ts = tuple(normalize(w) for w in sequence)
        word = ts[index]
        for ch in rendered:
            pair = self.pairs.get((word, reference, ch))
            if not pair:
                continue
            ident, exclusions = pair
            blocked = any(
                index-offset >= 0 and ts[index-offset:index-offset+len(phrase)] == phrase
                for phrase,offset in exclusions
            )
            if not blocked:
                return ident
        return None

    def classify_reference(self, sequence, index, reference, rendered, other_edition=()):
        """Reference agreement only, not a judgment of general semantic accuracy."""
        glyphs = tuple(rendered)
        if not glyphs:
            return "unconverted", None
        if reference in glyphs:
            return "exact_reference", None
        group = self.equivalent(sequence,index,reference,glyphs)
        if group:
            return "documented_variant", group
        if set(other_edition).intersection(glyphs):
            return "other_edition_only", None
        return "unresolved_disagreement", None

    @staticmethod
    def classify_context(case, rendered):
        glyphs = set(rendered)
        if not glyphs:
            return "unconverted"
        if case["preferred"] in glyphs:
            return "preferred"
        if glyphs.intersection(case["valid_variants"]):
            return "valid_variant"
        # If glyph aliases include conflicting or unannotated code points, be conservative.
        if glyphs.issubset(case["wrong_sense"]):
            return "wrong_sense"
        if glyphs.issubset(case["incorrect"]):
            return "incorrect"
        return "unresolved"

    def review_contexts(self, shaper):
        results = []
        counts = Counter({k:0 for k in CONTEXT_LABELS})
        for case in self.cases:
            shaped = shaper.words(case["text"])
            expected_words = words(case["text"])
            require(tuple(w for w,_,_ in shaped) == expected_words, f"Case token mismatch: {case['id']}")
            w, glyphs, _ = shaped[case["index"]]
            label = self.classify_context(case, glyphs)
            counts[label] += 1
            results.append({"id":case["id"],"text":case["text"],"index":case["index"],
                            "reading":w,"preferred":case["preferred"],"rendered":list(glyphs),
                            "sense":case["sense"],"label":label,"sources":case["sources"]})
        return {"counts":dict(counts),"cases":results}

def inventory(curated, policy):
    """Trace legacy decisions without upgrading old evidence to a new verification."""
    output = {"policy_version":policy.version, "policy_sha256":policy.sha256,
              "description":"Existing curated map provenance, not a fresh primary-dictionary verification.",
              "defaults":{}, "compounds":{}}
    for kind, mappings in (("defaults",curated["rules"]),("compounds",curated["compounds"])):
        for w,ch in sorted(mappings.items()):
            entry = {"target":ch,"status":"legacy_needs_individual_review"}
            if kind == "defaults":
                for key in ("vocabulary_evidence","corpus_priority_vocabulary"):
                    recorded = curated.get(key,{}).get(w)
                    if recorded:
                        require(recorded["target"] == ch, f"Stale evidence: {w}")
                        entry.update(status="prior_historical_attestation" if recorded.get("reference_occurrences") else "prior_dictionary_or_source_recorded",
                                     original_evidence=recorded)
                        break
                reviewed = curated.get("alpha10_default_evidence",{}).get(w)
                if reviewed:
                    require(reviewed["target"] == ch and reviewed["source"].startswith("https://"), f"Stale Alpha 10 evidence: {w}")
                    entry.update(status="alpha10_reviewed_source_recorded",reviewed_evidence=reviewed)
                if w in curated.get("notes",{}):
                    entry["original_note"] = curated["notes"][w]
                if w in policy.groups:
                    entry["policy_decisions"] = [
                        {"id":g["id"],"sense":g["sense"],"preferred":g["preferred"],
                         "current_accepted":ch in g["forms"],"current_preferred":ch==g["preferred"]}
                        | ({"preference_context":g["preference_context"]} if "preference_context" in g else {})
                        for g in policy.groups[w]]
            else:
                for key,status in (("verified_compounds","prior_whole_phrase_evidence_recorded"),
                                   ("composed_compounds","provisional_composition")):
                    recorded = curated.get(key,{}).get(w)
                    if recorded:
                        require(recorded["target"]==ch, f"Stale evidence: {w}")
                        entry.update(status=status,original_evidence=recorded)
                        break
            output[kind][w] = entry
    output["summary"] = {
        kind:dict(sorted(Counter(v["status"] for v in output[kind].values()).items()))
        for kind in ("defaults","compounds")
    }
    return output

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--curated", type=Path, required=True)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    policy = Orthography(args.registry)
    result = inventory(json.loads(args.curated.read_text()),policy)
    data = json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if args.check:
        require(args.inventory.read_text()==data, "Inventory stale; regenerate and review the diff")
    else:
        args.inventory.write_text(data)
    print(json.dumps(result["summary"],ensure_ascii=False))
    print(f"Policy {policy.version}: {len(policy.data['groups'])} groups, {len(policy.pairs)} acceptance pairs, {len(policy.cases)} contextual cases.")

if __name__ == "__main__":
    main()
