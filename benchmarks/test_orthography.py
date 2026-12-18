"""Contract tests for the variant-aware scoring and source inventory."""
import json
from pathlib import Path
import tempfile
import unittest
from orthography import Orthography, DEFAULT_REGISTRY, inventory

ROOT=Path(__file__).resolve().parents[1]

class OrthographyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy=Orthography()

    def classify(self, words, i, ref, glyphs, alt=()):
        return self.policy.classify_reference(words,i,ref,glyphs,alt)

    def test_exact_precedes_variant_and_edition(self):
        self.assertEqual(self.classify(["bên"],0,"邊",("邊",),{"边"}),("exact_reference",None))

    def test_documented_group(self):
        self.assertEqual(self.classify(["bên"],0,"边",("邊",)),("documented_variant","ben-side"))

    def test_normalization_and_case(self):
        self.assertEqual(self.classify(["BE\u0302N"],0,"边",("邊",))[0],"documented_variant")

    def test_graphic_variants_not_other_readings(self):
        self.assertEqual(self.classify(["biệt"],0,"別",("别",))[0],"unresolved_disagreement")
        self.assertEqual(self.classify(["ma"],0,"麻",("𦓡",))[0],"unresolved_disagreement")

    def test_excluded_phrase(self):
        self.assertEqual(self.classify(["mặn","mà"],1,"麻",("𦓡",))[0],"unresolved_disagreement")
        self.assertEqual(self.classify(["mà","cả"],0,"麻",("𦓡",))[0],"unresolved_disagreement")
        self.assertEqual(self.classify(["nhưng","mà"],1,"麻",("𦓡",))[0],"documented_variant")
        self.assertEqual(self.classify(["trị","vì"],1,"為",("爲",))[0],"unresolved_disagreement")

    def test_homophones_not_implicitly_equivalent(self):
        self.assertEqual(self.classify(["tiền"],0,"前",("錢",))[0],"unresolved_disagreement")
        self.assertEqual(self.classify(["hùng"],0,"熊",("雄",))[0],"unresolved_disagreement")
        self.assertEqual(self.classify(["sao","chép"],0,"牢",("𣋀",))[0],"unresolved_disagreement")

    def test_other_edition_is_separate(self):
        self.assertEqual(self.classify(["tiền"],0,"前",("錢",),{"錢"})[0],"other_edition_only")
        self.assertEqual(self.classify(["bên"],0,"边",("邊",),{"邊"})[0],"documented_variant")

    def test_unconverted(self):
        self.assertEqual(self.classify(["bên"],0,"边",())[0],"unconverted")

    def test_no_transitive_inference(self):
        raw=json.loads(DEFAULT_REGISTRY.read_text())
        group=raw["groups"][0]
        group["forms"].append("扁")
        group["pairs"].append(["边","扁"])
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"registry.json";p.write_text(json.dumps(raw))
            policy=Orthography(p)
            self.assertEqual(policy.classify_reference(["bên"],0,"邊",("扁",))[0],"unresolved_disagreement")
            self.assertEqual(policy.classify_reference(["bên"],0,"扁",("边",))[0],"unresolved_disagreement")

    def test_reject_duplicate_and_unbacked_pair(self):
        raw=json.loads(DEFAULT_REGISTRY.read_text())
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"registry.json"
            raw["groups"][0]["pairs"].append(["邊","边"])
            p.write_text(json.dumps(raw))
            with self.assertRaises(ValueError):Orthography(p)
            raw["groups"][0]["pairs"].pop()
            raw["groups"][0]["sources"]=[]
            p.write_text(json.dumps(raw))
            with self.assertRaises(ValueError):Orthography(p)

    def test_explicit_context_statuses(self):
        case=next(c for c in self.policy.cases if c["text"]=="tiền đề")
        self.assertEqual(self.policy.classify_context(case,("前",)),"preferred")
        self.assertEqual(self.policy.classify_context(case,("錢",)),"wrong_sense")
        self.assertEqual(self.policy.classify_context(case,("馬",)),"unresolved")
        self.assertEqual(self.policy.classify_context(case,("錢","馬")),"unresolved")
        self.assertEqual(self.policy.classify_context(case,()),"unconverted")
        # Synthetic testing of an explicitly reviewed invalid reading, not corpus fact.
        annotated=dict(case,incorrect=["馬"])
        self.assertEqual(self.policy.classify_context(annotated,("馬",)),"incorrect")
        case=next(c for c in self.policy.cases if c["text"]=="biết điều")
        self.assertEqual(self.policy.classify_context(case,("别",)),"valid_variant")

    def test_inventory_preserves_every_curated_target(self):
        curated=json.loads((ROOT/"reading-font/rules.json").read_text())
        result=inventory(curated,self.policy)
        for label,key in (("defaults","rules"),("compounds","compounds")):
            self.assertEqual({w:e["target"] for w,e in result[label].items()},curated[key])
        self.assertEqual(result,json.loads((ROOT/"benchmarks/evidence-inventory.json").read_text()))

if __name__=="__main__":
    unittest.main()
