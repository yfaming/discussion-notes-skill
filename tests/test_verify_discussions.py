import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import verify_discussions as vd  # noqa: E402

INDEX = """# discussions 索引

| 日期 | 议题 | 落地 |
|---|---|---|
| 2026-12-25 | [示例](2026-12-25-demo.md) | 无（仅记录） |
"""

NOTE = """# 示例

- 日期：2026-12-25
- 来源：会话「测试」
- 状态：已决定
- 落地：无（仅记录）

## 结论

- 测试。
"""


class DiscussionNotesTest(unittest.TestCase):
    def make_project(self, files: dict[str, str] | None = None, dirs: list[str] | None = None) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(tmp, ignore_errors=True))
        disc = tmp / "discussions"
        disc.mkdir()
        base = {"README.md": INDEX, "2026-12-25-demo.md": NOTE}
        if files is not None:
            base.update(files)
        for name, text in base.items():
            if text is None:
                continue
            p = disc / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        for d in dirs or []:
            (disc / d).mkdir()
        return tmp

    def test_examples_pass(self):
        for lang in ("zh", "en"):
            errors, _ = vd.check(ROOT / "examples" / lang)
            self.assertEqual(errors, [], f"{lang}: {errors}")

    def test_valid_project(self):
        errors, warnings = vd.check(self.make_project())
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_orphan_dir(self):
        errors, _ = vd.check(self.make_project(dirs=["2026-12-20-orphan"]))
        self.assertTrue(any("orphan directory" in e for e in errors), errors)

    def test_matching_dir_ok(self):
        errors, _ = vd.check(self.make_project(dirs=["2026-12-25-demo"]))
        self.assertEqual(errors, [])

    def test_bad_filename(self):
        errors, _ = vd.check(self.make_project(files={"001-demo.md": NOTE}))
        self.assertTrue(any("bad file name" in e for e in errors), errors)

    def test_broken_index_link(self):
        bad = INDEX + "| 2026-12-24 | [没了](2026-12-24-gone.md) | 无 |\n"
        errors, _ = vd.check(self.make_project(files={"README.md": bad}))
        self.assertTrue(any("broken link" in e for e in errors), errors)

    def test_missing_header(self):
        errors, _ = vd.check(self.make_project(files={"README.md": "# 索引\n\n没有表。\n"}))
        self.assertTrue(any("table header" in e for e in errors), errors)

    def test_english_header_ok(self):
        idx = "# discussions index\n\n| Date | Topic | Landed at |\n|---|---|---|\n| 2026-12-25 | [Demo](2026-12-25-demo.md) | None |\n"
        note = NOTE.replace("- 日期：2026-12-25", "- Date: 2026-12-25").replace("- 来源：会话「测试」", "- Source: test").replace("- 状态：已决定", "- Status: decided").replace("- 落地：无（仅记录）", "- Landed at: None (note only)")
        errors, _ = vd.check(self.make_project(files={"README.md": idx, "2026-12-25-demo.md": note}))
        self.assertEqual(errors, [])

    def test_landing_path_exists(self):
        note = NOTE.replace("- 落地：无（仅记录）", "- 落地：`.agents/skills/demo/references/rule.md`")
        project = self.make_project(files={"2026-12-25-demo.md": note})
        (project / ".agents/skills/demo/references").mkdir(parents=True)
        (project / ".agents/skills/demo/references/rule.md").write_text("rule")
        errors, _ = vd.check(project)
        self.assertEqual(errors, [])

    def test_landing_path_missing(self):
        note = NOTE.replace("- 落地：无（仅记录）", "- 落地：`.agents/skills/demo/references/rule.md`")
        errors, _ = vd.check(self.make_project(files={"2026-12-25-demo.md": note}))
        self.assertTrue(any("landing path not found" in e for e in errors), errors)

    def test_landing_placeholder_skipped(self):
        note = NOTE.replace("- 落地：无（仅记录）", "- 落地：`jobs/<job>/README.md`")
        errors, _ = vd.check(self.make_project(files={"2026-12-25-demo.md": note}))
        self.assertEqual(errors, [])

    def test_unindexed_note(self):
        errors, _ = vd.check(self.make_project(files={"2026-12-24-extra.md": NOTE}))
        self.assertTrue(any("not in index" in e for e in errors), errors)

    def test_missing_landing_line_warns(self):
        note = NOTE.replace("- 落地：无（仅记录）\n", "")
        errors, warnings = vd.check(self.make_project(files={"2026-12-25-demo.md": note}))
        self.assertEqual(errors, [])
        self.assertTrue(any("no 落地" in w for w in warnings), warnings)


if __name__ == "__main__":
    unittest.main()
