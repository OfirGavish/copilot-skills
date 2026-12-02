"""Use PORTABLE_TEST_EDITOR to run this suite against an extracted install ZIP."""
import io
import json
import os
import runpy
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches

ROOT = Path(__file__).resolve().parents[1]
original = ROOT.parent / "powerpoint-transitions" / "tests" / "test_object_matching.py"
CompareTests = runpy.run_path(str(original))["CompareTests"]
shared = CompareTests.setUp.__globals__
shared["EDITOR"] = Path(os.environ.get("PORTABLE_TEST_EDITOR", ROOT / "scripts" / "transitions.py"))
run = shared["run"]


class PortableTests(unittest.TestCase):
    setUp = CompareTests.setUp

    def test_duplicate_names_do_not_make_repeated_content_unique(self):
        image = Presentation(self.src).slides[0].shapes[0].image.blob
        for signal in ("text", "image"):
            with self.subTest(signal=signal):
                deck = Presentation()
                for names in (("Shape 1", "Shape 7", "Shape 7"), ("Shape 8", "Shape 2", "Shape 8")):
                    slide = deck.slides.add_slide(deck.slide_layouts[6])
                    for x, name in enumerate(names):
                        if signal == "text":
                            obj = slide.shapes.add_textbox(Inches(x*2), Inches(1), Inches(1), Inches(1))
                            obj.text = "Next"
                        else:
                            obj = slide.shapes.add_picture(io.BytesIO(image), Inches(x*2), Inches(1))
                        obj.name = name
                deck.save(self.src)
                report = json.loads(run("compare", self.src))
                self.assertEqual(report["plan"], [])
                self.assertIn(signal, [q["evidence"] for q in report["pairs"][0]["nonunique_examples"]])

    def test_only_addressable_objects_with_unique_text_are_bound(self):
        deck = Presentation()
        for i, names in enumerate((("Shape 1", "Shape 7", "Shape 7", "Shape 3"),
                                   ("Shape 1", "Shape 4", "Shape 5", "Shape 6"))):
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            header = slide.shapes.add_textbox(Inches(1), Inches(0), Inches(3), Inches(.4))
            header.name, header.text = "Frame", "Workshop"
            labels = ("Next", "Next" if i == 0 else "Other", "Caption", "Forecast")
            for x, (name, label) in enumerate(zip(names, labels)):
                obj = slide.shapes.add_textbox(Inches(x*2+i), Inches(1), Inches(1), Inches(1))
                obj.name, obj.text = name, label
        deck.save(self.src)
        report = json.loads(run("compare", self.src, "--plan", self.plan))
        self.assertEqual(report["pairs"][0]["layout_matches"], [])
        entry, = report["plan"]
        self.assertEqual([(a["from"], a["to"]) for a in entry["anchors"]], [("Shape 3", "Shape 6")])
        run("apply", self.src, self.plan, self.out, "--mode", "objects")
        for slide in Presentation(self.out).slides:
            self.assertEqual([s.text for s in slide.shapes if s.name.startswith("!!")], ["Forecast"])

    def test_explicit_morph_chain_accepts_assigned_and_original_names(self):
        source = self.src.read_bytes()
        for mode in ("objects", "both"):
            for label in ("!!label", "Box 2"):
                with self.subTest(mode=mode, label=label):
                    self.plan.write_text(json.dumps([
                        {"slide": 2, "effect": "morph", "anchors": [
                            {"from": "Box 1", "to": "Box 2", "name": "!!label"}]},
                        {"slide": 3, "effect": "morph", "anchors": [
                            {"from": label, "to": "Box 3", "name": "!!label"}]},
                    ]), encoding="utf-8")
                    out = self.root / f"{mode}-{label}.pptx"
                    run("apply", self.src, self.plan, out, "--mode", mode)
                    for slide in list(Presentation(out).slides)[:3]:
                        bound = [s for s in slide.shapes if s.name == "!!label"]
                        self.assertEqual([s.text for s in bound], ["Forecast"])
                    for i in (2, 3):
                        effects = json.loads(run("inspect", out, "--slide", i))["transition_branches"]
                        self.assertEqual([e["effect"] for e in effects], ["morph", "fade"])
        self.assertEqual(self.src.read_bytes(), source)

    def test_chain_rejects_missing_or_ambiguous_names_without_output(self):
        deck = Presentation(self.src)
        deck.slides[2].shapes[0].name = "Box 3"  # another shape already has this name
        deck.save(self.src)
        source = self.src.read_bytes()
        for target, count in (("Missing label", 0), ("Box 3", 2)):
            with self.subTest(target=target):
                self.plan.write_text(json.dumps([
                    {"slide": 2, "effect": "morph", "anchors": [
                        {"from": "Box 1", "to": "Box 2", "name": "!!label"}]},
                    {"slide": 3, "effect": "morph", "anchors": [
                        {"from": "!!label", "to": target, "name": "!!label"}]},
                ]), encoding="utf-8")
                error = run("apply", self.src, self.plan, self.out, "--mode", "both", ok=False)
                self.assertIn(f"{target!r} on the to slide, found {count}", error)
                self.assertFalse(self.out.exists())
        self.assertEqual(self.src.read_bytes(), source)

    def layout(self, frame=True, different_shape=False):
        deck = Presentation()
        for i in range(2):
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            if frame:
                slide.shapes.add_textbox(Inches(1), Inches(.2), Inches(3), Inches(.4)).text = "Workshop"
            kind = MSO_SHAPE.OVAL if i and different_shape else MSO_SHAPE.RECTANGLE
            card = slide.shapes.add_shape(kind, Inches(1+i*3), Inches(2), Inches(2+i), Inches(1))
            card.name = "Rectangle 13"
            card.fill.solid()
            card.fill.fore_color.rgb = RGBColor.from_string("EF735E")
            card.text = ["Concept", "Implementation"][i]
        deck.save(self.src)

    def test_shared_frame_with_changed_card_text_proposes_unbound_morph(self):
        self.layout()
        report = json.loads(run("compare", self.src, "--plan", self.plan))
        layout, = report["pairs"][0]["layout_matches"]
        self.assertEqual(layout["object"], "Rectangle 13")
        self.assertTrue(layout["frame"])
        self.assertEqual(report["plan"], [{"slide": 2, "effect": "morph", "ms": 800}])
        run("apply", self.src, self.plan, self.out, "--mode", "both")
        with ZipFile(self.src) as before, ZipFile(self.out) as after:
            self.assertEqual([n for n in before.namelist() if before.read(n) != after.read(n)],
                             ["ppt/slides/slide2.xml"])
            self.assertNotIn(b'!!', after.read("ppt/slides/slide2.xml"))
        effects = json.loads(run("inspect", self.out, "--slide", 2))["transition_branches"]
        self.assertEqual([e["effect"] for e in effects], ["morph", "fade"])

    def test_lone_default_name_or_changed_preset_is_not_a_match(self):
        for frame, different in ((False, False), (True, True)):
            with self.subTest(frame=frame, different_shape=different):
                self.layout(frame, different)
                report = json.loads(run("compare", self.src))
                self.assertEqual(report["plan"], [])
                self.assertIn("Rectangle 13", [q["from"] for q in report["pairs"][0]["review"]])

    def test_rtl_cleanup_preserves_decoded_text_fields_and_interactive_runs(self):
        self.layout()
        ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
        part = "ppt/slides/slide1.xml"
        fixture = self.root / "entities.pptx"
        mixed = ("\u05e9\u05dc\u05d5\u05dd AI &#x2014; &#38; &#62; \U0001f31f\n"
                 "\u05e2\u05dd Office").encode()
        tagged = b'<a:r><a:rPr lang="he-IL"/><a:t>' + mixed + b'</a:t></a:r>'
        linked = b'<a:r><a:rPr><a:hlinkClick/></a:rPr><a:t>' + mixed + b'</a:t></a:r>'
        with ZipFile(self.src) as src, ZipFile(fixture, "w") as out:
            for n in src.namelist():
                data = src.read(n)
                if n == part:
                    old = b"<a:r><a:t>Concept</a:t></a:r>"
                    self.assertIn(old, data)
                    data = data.replace(old, tagged + linked)
                out.writestr(n, data)
        run("fix-rtl-text", fixture, self.out)
        with ZipFile(fixture) as src, ZipFile(self.out) as out:
            self.assertEqual([n for n in src.namelist() if src.read(n) != out.read(n)], [part])
            old, new = (ET.fromstring(z.read(part)) for z in (src, out))
            self.assertEqual([t for p in old.iter(ns+"p") for t in ["".join(p.itertext())]],
                             ["".join(p.itertext()) for p in new.iter(ns+"p")])
            self.assertTrue(any(r.get("lang") == "en-US" for r in new.iter(ns+"rPr")))
            self.assertEqual(len(list(new.iter(ns+"hlinkClick"))), 1)
        again = self.root / "repeat.pptx"
        run("fix-rtl-text", self.out, again)
        with ZipFile(self.out) as a, ZipFile(again) as b:
            self.assertTrue(all(a.read(n) == b.read(n) for n in a.namelist()))
        self.assertIn("exist", run("fix-rtl-text", fixture, self.out, ok=False).lower())


if __name__ == "__main__":
    unittest.main()
