"""Local regression tests; fixture authoring uses python-pptx and Pillow, not runtime dependencies."""

import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches


EDITOR = Path(__file__).resolve().parents[1] / "scripts" / "transitions.py"


def fixture(path, hidden=False):
    prs = Presentation()
    image = io.BytesIO()
    Image.new("RGB", (96, 96), "#df493e").save(image, format="PNG")

    def rect(slide, name, x, y, color, label=""):
        obj = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(1.7), Inches(.6))
        obj.name = name
        obj.fill.solid()
        obj.fill.fore_color.rgb = RGBColor.from_string(color)
        obj.line.fill.background()
        obj.text = label
        return obj

    for i, x in enumerate((1, 5, 2)):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        obj = slide.shapes.add_picture(image, Inches(x), Inches(1), Inches(1 + i*.35))
        obj.name = f"Picture {i+1}"
        rect(slide, f"Box {i+1}", 7-x, 4, "067A67", "Forecast").rotation = 12*i
        rect(slide, f"Rectangle {i+1}", 1+i*.5, 6, "DBAA30")
        for j in range(2):
            rect(slide, f"Square {j+1}", 4+j+i*.25, 6, "69747A", "Same")
        rect(slide, "Footer", 7.5, 6, "325865", "Fixed")
        if i == 1 and hidden:
            slide._element.set("show", "0")
    prs.slides.add_slide(prs.slide_layouts[6])
    prs.save(path)


def run(*args, ok=True):
    p = subprocess.run([sys.executable, str(EDITOR), *map(str, args)], text=True, capture_output=True)
    if (p.returncode == 0) != ok:
        raise AssertionError(p.stderr + p.stdout)
    return p.stdout if ok else p.stderr


class CompareTests(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.root = Path(area.name)
        self.src, self.plan, self.out = (self.root / p for p in ("source.pptx", "plan.json", "motion.pptx"))
        fixture(self.src)

    def write(self, plan):
        self.plan.write_text(json.dumps(plan), encoding="utf-8")

    def test_discovers_motion_not_static_or_ambiguous_objects(self):
        before = self.src.read_bytes()
        report = json.loads(run("compare", self.src, "--plan", self.plan))
        self.assertEqual(self.plan.read_text(), json.dumps(report["plan"], indent=2))
        self.assertEqual([p["slide"] for p in report["plan"]], [2, 3])
        for p in report["pairs"][:2]:
            matches = {a["evidence"][0]: a for a in p["matches"]}
            self.assertEqual(set(matches), {"image", "text"})
            self.assertEqual(matches["image"]["changes"], ["move", "resize"])
            self.assertEqual(matches["text"]["changes"], ["move", "rotate"])
            self.assertEqual(len(p["review"]), 1)
            self.assertEqual(p["review"][0]["evidence"], ["appearance"])
            self.assertTrue(p["nonunique_signals_ignored"])
        self.assertEqual(self.src.read_bytes(), before)
        self.assertFalse(report["pairs"][-1]["matches"])
        self.assertIn("exist", run("compare", self.src, "--plan", self.plan, ok=False).lower())

    def test_multi_object_chains_and_other_slide_untouched(self):
        report = json.loads(run("compare", self.src, "--plan", self.plan))
        names = {a["name"] for a in report["plan"][0]["anchors"]}
        self.assertEqual(names, {a["name"] for a in report["plan"][1]["anchors"]})
        run("apply", self.src, self.plan, self.out, "--mode", "objects")
        with ZipFile(self.out) as new, ZipFile(self.src) as old:
            self.assertEqual(set(old.namelist()), set(new.namelist()))
            differences = {p for p in old.namelist() if old.read(p) != new.read(p)}
            self.assertEqual(differences, {f"ppt/slides/slide{i}.xml" for i in (1, 2, 3)})
        out = Presentation(self.out)
        for slide in list(out.slides)[:3]:
            self.assertEqual(names, {s.name for s in slide.shapes if s.name.startswith("!!")})
        for i in (2, 3):
            fx = json.loads(run("inspect", self.out, "--slide", i))["transition_branches"]
            self.assertEqual([f["effect"] for f in fx], ["morph", "fade"])
        # A reviewer may discard an earlier entry without breaking original-name selectors.
        self.write(report["plan"][1:])
        run("apply", self.src, self.plan, self.root / "trimmed.pptx", "--mode", "objects")

    def test_mode_isolation_and_backwards_compatibility(self):
        auto = json.loads(run("compare", self.src))["plan"]
        self.write(auto)
        self.assertIn("require --mode", run("apply", self.src, self.plan, self.out, ok=False))
        manual = [{"slide": 2, "effect": "morph",
                   "anchor": {"from": "Picture 1", "to": "Picture 2", "name": "!!picture"}}]
        self.write(manual)
        run("apply", self.src, self.plan, self.root / "manual.pptx")
        self.write(auto + [{"slide": 4, "effect": "wipe", "direction": "left"}])
        self.assertIn("objects-only", run("apply", self.src, self.plan, self.out, "--mode", "objects", ok=False))
        self.assertFalse(self.out.exists())
        run("apply", self.src, self.plan, self.out, "--mode", "both")
        self.assertEqual(json.loads(run("inspect", self.out, "--slide", 4))["transition_branches"][0]["effect"], "wipe")

    def test_refuses_duplicate_bindings_and_skips_hidden_pairs(self):
        auto = json.loads(run("compare", self.src))["plan"]
        auto[0]["anchors"][1]["to"] = auto[0]["anchors"][0]["to"]
        self.write(auto)
        self.assertIn("one-to-one", run("apply", self.src, self.plan, self.out, "--mode", "objects", ok=False))
        self.assertFalse(self.out.exists())
        fixture(self.src, hidden=True)
        result = json.loads(run("compare", self.src))
        self.assertFalse(result["plan"])
        self.assertTrue(all("Hidden" in p["skipped"] for p in result["pairs"][:2]))


if __name__ == "__main__":
    unittest.main()
