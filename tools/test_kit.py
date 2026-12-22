#!/usr/bin/env python3
"""Functional and negative tests for the scripts of this kit. Standard library only.

Usage (from the repository root):  python3 -I tools/test_kit.py
Each test builds its own temporary folder and never touches the repository files.
"""
import csv
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "starter_kit")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def run(cmd, cwd=None, env=None, stdin=None):
    e = dict(os.environ)
    e.update(env or {})
    # stdin is never the terminal: init_project.sh asks questions when it sees a tty and the test would wait for typing
    return subprocess.run(cmd, cwd=cwd, env=e, input=stdin, stdin=None if stdin is not None else subprocess.DEVNULL,
                          capture_output=True, text=True, timeout=120)


class Tmp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="kit_test_")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def init(self, name, key="ACME", prefix="acme", title="Acme Shop"):
        target = os.path.join(self.tmp, name)
        r = run(["bash", os.path.join(ROOT, "init_project.sh"), target, key, prefix, title],
                env={"SETUP_ASSUME_YES": "1"})
        return target, r


class ValidatorTests(Tmp):
    def test_repository_passes(self):
        r = run([sys.executable, "-I", os.path.join(ROOT, "tools", "validate_skills.py")], cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_unquoted_colon_in_description_is_an_error(self):
        copy = os.path.join(self.tmp, "kit")
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git"))
        p = os.path.join(copy, "starter_kit", ".claude", "skills", "prj-test-cases", "SKILL.md")
        text = read(p)
        broken = re.sub(r'^description: "(.*)"$', r"description: \1", text, count=1, flags=re.M)
        self.assertNotEqual(text, broken)
        write(p, broken)
        r = run([sys.executable, "-I", os.path.join(copy, "tools", "validate_skills.py")], cwd=copy)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("invalid YAML", r.stdout)


class InitAndCheckTests(Tmp):
    def test_empty_folder_is_not_ok(self):
        d = os.path.join(self.tmp, "empty")
        os.makedirs(d)
        shutil.copy(os.path.join(KIT, "check_setup.sh"), d)
        r = run(["bash", "check_setup.sh"], cwd=d)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("MISSING", r.stdout)

    def test_setup_info_is_data_not_code(self):
        target, r = self.init("p")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        marker = os.path.join(self.tmp, "pwned")
        with open(os.path.join(target, ".claude", "setup.info"), "a") as fh:
            fh.write("touch %s\n" % marker)
        run(["bash", "check_setup.sh"], cwd=target)
        self.assertFalse(os.path.exists(marker), "setup.info was executed")

    def test_ticket_key_with_space_is_rejected(self):
        target, r = self.init("bad", key="QA TEST", prefix="qa")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(os.path.exists(target))

    def test_project_name_containing_template_words_is_kept(self):
        target, r = self.init("n", key="PRJX", prefix="prjqa", title="PRJ Warehouse prj-services")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        first = read(os.path.join(target, "CLAUDE.md")).splitlines()[0]
        self.assertIn("PRJ Warehouse prj-services", first)

    def test_new_project_gets_gitignore_with_env(self):
        target, r = self.init("g")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = read(os.path.join(target, ".gitignore"))
        self.assertIn(".env", text.splitlines())

    def test_skills_in_new_project_are_valid_yaml(self):
        target, r = self.init("y")
        skills = os.path.join(target, ".claude", "skills")
        for d in os.listdir(skills):
            text = read(os.path.join(skills, d, "SKILL.md"))
            desc = re.search(r"^description: (.*)$", text, re.M).group(1)
            self.assertTrue(desc.startswith('"') and desc.endswith('"'), d)


class CheckSetupTests(Tmp):
    def check(self, target):
        return run(["bash", "check_setup.sh"], cwd=target)

    def test_missing_agents_and_skills_are_reported(self):
        target, _ = self.init("m")
        for d in (".claude/agents", ".claude/skills"):
            shutil.rmtree(os.path.join(target, d))
            os.makedirs(os.path.join(target, d))
        out = self.check(target).stdout
        self.assertIn("MISSING: agent acme-run-auditor", out)
        self.assertIn("MISSING: skill acme-test-cases", out)

    def test_line_content_and_env_files_are_not_printed(self):
        target, _ = self.init("s")
        write(os.path.join(target, ".claude", ".env"), "A=@@HIDDEN@@\n")
        write(os.path.join(target, "02_Tasks", "note.md"), "password=hunter2 @@STACK@@\n")
        out = self.check(target).stdout
        self.assertIn("@@STACK@@", out)
        self.assertNotIn("hunter2", out)
        self.assertNotIn("HIDDEN", out)

    def test_keys_with_underscore_or_placeholder_substring(self):
        for i, (key, prefix) in enumerate((("QA_TEST", "qa"), ("PRJX", "myprj"), ("MY_PRJ", "prjqa"))):
            target, r = self.init("k%d" % i, key=key, prefix=prefix)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            out = self.check(target).stdout
            self.assertNotIn("BAD .claude/setup.info", out)
            self.assertNotIn("TEMPLATE LEFTOVERS", out)

    def filled(self, name):
        target, r = self.init(name)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for dirpath, _, files in os.walk(target):
            for f in files:
                p = os.path.join(dirpath, f)
                if f.endswith((".md", ".json")):
                    text = read(p)
                    text = re.sub(r"@@[A-Z_]*URL@@", "https://example.com", text)
                    write(p, re.sub(r"@@[A-Za-z_:][^@\n]*@@", "x", text))
        return target

    def test_missing_or_weak_security_settings_fail_the_check(self):
        target = self.filled("sec")
        self.assertEqual(self.check(target).returncode, 0, self.check(target).stdout)
        path = os.path.join(target, ".claude", "settings.json")
        original = read(path)
        write(path, '{"permissions": {"deny": ["Read(./node_modules/**)"]}}')
        r = self.check(target)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SECURITY SETTINGS", r.stdout)
        write(path, "not json")
        self.assertEqual(self.check(target).returncode, 1)
        os.remove(path)
        r = self.check(target)
        self.assertEqual(r.returncode, 1)
        self.assertIn("MISSING: .claude/settings.json", r.stdout)
        write(path, original)
        self.assertEqual(self.check(target).returncode, 0)

    def test_template_placeholders_are_rejected(self):
        self.assertNotEqual(self.init("r", key="PRJ", prefix="acme")[1].returncode, 0)
        self.assertNotEqual(self.init("r2", key="ACME", prefix="prj")[1].returncode, 0)


class SecurityRuleTests(Tmp):
    def project(self):
        target, r = self.init("sec")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return target, os.path.join(target, ".claude", "settings.json")

    def check(self, target, env=None):
        return run([shutil.which("bash"), "check_setup.sh"], cwd=target, env=env)

    def test_every_secret_rule_is_required_exactly(self):
        target, path = self.project()
        original = read(path)
        self.assertNotIn("SECURITY SETTINGS", self.check(target).stdout)
        for rule in json.loads(original)["permissions"]["deny"]:
            if "node_modules" in rule or "_Archive" in rule:
                continue
            data = json.loads(original)
            data["permissions"]["deny"].remove(rule)
            write(path, json.dumps(data))
            r = self.check(target)
            self.assertEqual(r.returncode, 1, rule)
            self.assertIn(rule, r.stdout)

    def test_lookalike_rules_are_not_enough(self):
        target, path = self.project()
        for rule in ("Read(./.env.example)", "Write(./.env)"):
            write(path, json.dumps({"permissions": {"deny": [rule]}}))
            self.assertIn("SECURITY SETTINGS", self.check(target).stdout, rule)

    def tools_without_python(self, stub):
        bindir = os.path.join(self.tmp, "bin")
        os.makedirs(bindir)
        for tool in ("bash", "sed", "grep", "head", "wc", "tr", "cut", "dirname", "basename", "diff", "ls", "cat"):
            os.symlink(shutil.which(tool), os.path.join(bindir, tool))
        if stub:  # python3 that exists but cannot run (for example macOS without the developer tools)
            write(os.path.join(bindir, "python3"), "#!%s\nexit 1\n" % shutil.which("bash"))
            os.chmod(os.path.join(bindir, "python3"), 0o755)
        return bindir

    def assert_fails_closed(self, stub):
        target, path = self.project()
        write(path, "{")
        r = self.check(target, env={"PATH": self.tools_without_python(stub)})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("SECURITY SETTINGS", r.stdout)
        self.assertIn("python3", r.stdout)

    def test_missing_python_is_not_ok(self):
        self.assert_fails_closed(stub=False)

    def test_broken_python_is_not_ok(self):
        self.assert_fails_closed(stub=True)


class LineEndingTests(Tmp):
    def test_checkout_with_autocrlf_keeps_lf_and_installs(self):
        if not shutil.which("git"):
            self.skipTest("git is not installed")
        source = os.path.join(self.tmp, "source")
        shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.autocrlf=false"]
        for cmd in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "x"]):
            r = run(git + cmd, cwd=source)
            self.assertEqual(r.returncode, 0, r.stderr)
        clone = os.path.join(self.tmp, "clone")
        r = run(["git", "-c", "core.autocrlf=true", "clone", "-q", source, clone])
        self.assertEqual(r.returncode, 0, r.stderr)
        for name in ("init_project.sh", "starter_kit/check_setup.sh", "starter_kit/.claude/agents/prj-file-scout.md"):
            with open(os.path.join(clone, name), "rb") as fh:
                self.assertNotIn(b"\r\n", fh.read(), name)
        r = run(["bash", os.path.join(clone, "init_project.sh"), os.path.join(self.tmp, "p"), "ACME", "acme", "Acme"])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class ResultReliabilityTests(Tmp):
    def project(self):
        target, r = self.init("rr")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return target

    def url_report(self, target, value):
        path = os.path.join(target, "CLAUDE.md")
        original = read(path)
        write(path, original.replace("@@INT_URL@@", value))
        out = run(["bash", "check_setup.sh"], cwd=target).stdout
        write(path, original)
        return out

    def test_environment_url_format(self):
        target = self.project()
        for value in ("not a url", "shop.example.com", "", "https://", "https:///path", "https://:8080",
                      "https://a.example.com:abc", "https://a.example.com, https://"):
            self.assertIn("BAD URL in CLAUDE.md, INT", self.url_report(target, value), value)
        for value in ("https://a.example.com", "http://localhost:8080, https://b.example.com", "none",
                      "http://127.0.0.1", "http://[::1]:8080/admin", "<https://a.example.com>",
                      "[https://a.example.com](https://a.example.com)", "https://a.example.com (store A)"):
            self.assertNotIn("BAD URL", self.url_report(target, value), value)

    def test_environment_rows_are_required(self):
        target = self.project()
        path = os.path.join(target, "CLAUDE.md")
        original = read(path)
        for env in ("INT", "STG", "PROD"):
            write(path, re.sub(r"(?m)^\| %s \|.*\n" % env, "", original))
            out = run(["bash", "check_setup.sh"], cwd=target).stdout
            self.assertIn("MISSING in CLAUDE.md: the %s row" % env, out)

    def test_missing_backup_copies_are_reported(self):
        target = self.project()
        shutil.rmtree(os.path.join(target, "00_Templates", "Claude_Setup"))
        self.assertIn("MISSING: 00_Templates/Claude_Setup", run(["bash", "check_setup.sh"], cwd=target).stdout)

    def test_result_rules_are_in_the_templates(self):
        agents = os.path.join(KIT, ".claude", "agents")
        self.assertIn("Not proven _", read(os.path.join(KIT, "00_Templates", "STATUS_template.md")))
        self.assertIn("## Evidence audit", read(os.path.join(agents, "prj-qa-writer.md")))
        self.assertIn("Coverage not checked", read(os.path.join(agents, "prj-qa-writer.md")))
        self.assertIn("Never overwrite a run log", read(os.path.join(agents, "prj-env-runner.md")))
        self.assertNotIn("and/or", read(os.path.join(agents, "prj-run-auditor.md")))


class BuildIndexTests(Tmp):
    def setUp(self):
        super().setUp()
        self.tr = os.path.join(self.tmp, "03_TestRail")
        shutil.copytree(os.path.join(KIT, "03_TestRail"), self.tr)
        self.script = os.path.join(self.tr, "_generator", "build_index.py")

    def build(self, rows, header=("ID", "Title", "Section", "Priority", "References")):
        src = os.path.join(self.tmp, "export.csv")
        with open(src, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows)
        return run([sys.executable, self.script, src])

    def index_lines(self):
        return read(os.path.join(self.tr, "Case_Index.tsv")).splitlines()

    def test_wrong_columns_fail_and_write_nothing(self):
        r = self.build([("1", "2")], header=("a", "b"))
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(self.tr, "Case_Index.tsv")))

    def test_multiline_and_tab_values_stay_on_one_line(self):
        r = self.build([("C1", "Line one\nline two", "Sec\tA", "High", "PRJ-1")])
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = self.index_lines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(all(len(l.split("\t")) == 6 for l in lines), lines)

    def test_ticket_key_with_underscore_is_kept(self):
        r = self.build([("C1", "Login", "Auth", "High", "QA_TEST-123")])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("QA_TEST-123", self.index_lines()[1].split("\t"))

    def test_empty_rows_are_not_cases(self):
        r = self.build([("C1", "Real", "S", "High", ""), ("", "", "", "", "")])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(self.index_lines()), 2)

    def test_failed_run_keeps_previous_index(self):
        self.assertEqual(self.build([("C1", "Real", "S", "High", "")]).returncode, 0)
        before = read(os.path.join(self.tr, "Case_Index.tsv"))
        self.assertNotEqual(self.build([("1", "2")], header=("a", "b")).returncode, 0)
        after = read(os.path.join(self.tr, "Case_Index.tsv"))
        self.assertEqual(before, after)


class ShowCaseTests(Tmp):
    def setUp(self):
        super().setUp()
        self.tr = os.path.join(self.tmp, "03_TestRail")
        shutil.copytree(os.path.join(KIT, "03_TestRail"), self.tr)

    def export(self, rows):
        src = os.path.join(self.tmp, "export.csv")
        with open(src, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(("ID", "Title", "Section", "Steps", "Expected"))
            w.writerows(rows)
        return src

    def show(self, src, text):
        return run([sys.executable, os.path.join(self.tr, "_generator", "show_case.py"), src, text])

    def test_long_multiline_steps_are_shown_whole(self):
        steps = "\n".join(f"step {i}" for i in range(1, 21))
        src = self.export([("C1", "Guest checkout with coupon", "Cart", steps, "Order created")])
        r = self.show(src, "coupon")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("step 20", r.stdout)
        self.assertIn("Order created", r.stdout)

    def test_search_by_id_and_no_match(self):
        src = self.export([("C7", "Login", "Auth", "a", "b")])
        self.assertIn("Login", self.show(src, "c7").stdout)
        r = self.show(src, "nothing-like-this")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("No case", r.stderr)


class ExactIdTests(Tmp):
    """show_case.py must not mix C1 with C10 / C11, in CSV and in XLSX exports."""
    ROWS = [("C1", "Login", "Auth", "step a", "ok"), ("C10", "Logout", "Auth", "step b", "ok"),
            ("C11", "Login with SSO", "Auth", "step c", "ok")]
    HEAD = ("ID", "Title", "Section", "Steps", "Expected")

    def setUp(self):
        super().setUp()
        self.tr = os.path.join(self.tmp, "03_TestRail")
        shutil.copytree(os.path.join(KIT, "03_TestRail"), self.tr)

    def csv_export(self):
        src = os.path.join(self.tmp, "e.csv")
        with open(src, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(self.HEAD)
            w.writerows(self.ROWS)
        return src

    def show(self, src, *args):
        return run([sys.executable, os.path.join(self.tr, "_generator", "show_case.py"), src] + list(args))

    def ids(self, result):
        return re.findall(r"^ID: (\S+)$", result.stdout, re.M)

    def test_exact_id_wins_over_partial_matches(self):
        r = self.show(self.csv_export(), "C1")
        self.assertEqual(self.ids(r), ["C1"], r.stdout)
        self.assertEqual(self.ids(self.show(self.csv_export(), "c10")), ["C10"])

    def test_text_that_is_not_an_id_is_searched_in_titles(self):
        self.assertEqual(self.ids(self.show(self.csv_export(), "login")), ["C1", "C11"])

    def test_id_option_is_exact_only(self):
        src = self.csv_export()
        self.assertEqual(self.ids(self.show(src, "--id", "C11")), ["C11"])
        r = self.show(src, "--id", "C")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("exactly", r.stderr)
        self.assertEqual(self.show(src).returncode, 1)  # neither text nor --id

    def test_id_option_needs_an_id_column(self):
        src = os.path.join(self.tmp, "t.csv")
        write(src, "Title,Section\nLogin,Auth\n")
        r = self.show(src, "--id", "C1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("no ID column", r.stderr)

    @unittest.skipUnless(importlib.util.find_spec("openpyxl"), "openpyxl is not installed")
    def test_xlsx_export_works_for_index_and_show_case(self):
        import openpyxl
        src = os.path.join(self.tmp, "e.xlsx")
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(self.HEAD + ("References",))
        for row in self.ROWS:
            ws.append(row + ("QA_TEST-%s" % row[0][1:],))
        wb.save(src)
        self.assertEqual(self.ids(self.show(src, "--id", "C1")), ["C1"])
        r = run([sys.executable, os.path.join(self.tr, "_generator", "build_index.py"), src])
        self.assertEqual(r.returncode, 0, r.stderr)
        index = read(os.path.join(self.tr, "Case_Index.tsv"))
        self.assertIn("QA_TEST-10", index)
        self.assertEqual(len(index.splitlines()), 4)


class TemplateTests(unittest.TestCase):
    def test_repository_gitignore_covers_secrets(self):
        lines = read(os.path.join(ROOT, ".gitignore")).splitlines()
        for line in (".env", ".env.*", ".mcp.json", "claude_desktop_config.json", ".claude/settings.local.json", "*.har"):
            self.assertIn(line, lines)

    def test_gitignore_skips_knowledge_base_and_tasks(self):
        text = read(os.path.join(KIT, "gitignore.template"))
        for line in ("01_Knowledge_Base/", "02_Tasks/", ".env"):
            self.assertIn(line, text.splitlines())

    def test_no_grep_context_flag_for_csv_steps(self):
        for rel in ("03_TestRail/_generator/build_index.py", ".claude/skills/prj-test-cases/SKILL.md"):
            self.assertNotRegex(read(os.path.join(KIT, rel)).replace("do not use `grep -A`", ""), r"grep [^`]*-A ?\d")


class MultiStoreTests(Tmp):
    def conf(self, name, stores):
        path = os.path.join(self.tmp, name)
        parts = ["[common]\nint_admin_url = https://admin.example.com\n"]
        for code, ref in stores:
            parts.append("[store.%s]\nname = Store %s\n%slocale = fi-FI\ncurrency = EUR\n" % (code, code, "reference = yes\n" if ref else ""))
        write(path, "\n".join(parts))
        return path

    def add(self, project, conf):
        return run([sys.executable, os.path.join(ROOT, "Multi_Store_Addon", "add_stores.py"), project, "--conf", conf])

    def test_changed_reference_store_does_not_split_the_configuration(self):
        project = os.path.join(self.tmp, "proj")
        r = run(["bash", os.path.join(ROOT, "init_project.sh"), project, "ACME", "acme", "Acme"], env={"SETUP_ASSUME_YES": "1"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.add(project, self.conf("a.conf", [("S1", True), ("S2", False), ("S3", False)])).returncode, 0)
        r = self.add(project, self.conf("b.conf", [("S1", False), ("S2", True), ("S3", False), ("S4", False)]))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("registry wins", r.stdout)
        registry = read(os.path.join(project, "01_Knowledge_Base", "Stores", "_STORES.md"))
        self.assertIn("Reference store: **S1**", registry)
        self.assertIn("One codebase, 4 stores", registry)
        self.assertIn("Reference store: **S1**", read(os.path.join(project, "CLAUDE.md")))
        self.assertNotIn("Reference store: **S2**", read(os.path.join(project, "CLAUDE.md")))

    def test_missing_reference_store_stops_before_writing(self):
        project = os.path.join(self.tmp, "proj")
        r = run(["bash", os.path.join(ROOT, "init_project.sh"), project, "ACME", "acme", "Acme"], env={"SETUP_ASSUME_YES": "1"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.add(project, self.conf("a.conf", [("S1", True), ("S2", False)])).returncode, 0)
        registry = os.path.join(project, "01_Knowledge_Base", "Stores", "_STORES.md")
        claude = os.path.join(project, "CLAUDE.md")
        before = (read(registry), read(claude))
        conf = self.conf("b.conf", [("S2", True), ("S3", False)])
        for extra in ([], ["--dry-run"]):
            r = run([sys.executable, os.path.join(ROOT, "Multi_Store_Addon", "add_stores.py"), project, "--conf", conf] + extra)
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("Traceback", r.stderr)
            self.assertIn("reference store is S1", r.stderr)
        self.assertEqual(before, (read(registry), read(claude)))

    def test_store_coverage_unknown_tag_and_failure(self):
        project = os.path.join(self.tmp, "proj")
        run(["bash", os.path.join(ROOT, "init_project.sh"), project, "ACME", "acme", "Acme"], env={"SETUP_ASSUME_YES": "1"})
        self.add(project, self.conf("a.conf", [("S1", True), ("S2", False)]))
        index = os.path.join(project, "03_TestRail", "Case_Index.tsv")
        gen = os.path.join(project, "03_TestRail", "_generator", "store_coverage.py")
        write(index, "Section\tTitle\tPriority\tType\tTickets\tID\nA\t[S2] one\tHigh\t\t\tC1\nA\t[S9] two\tHigh\t\t\tC2\nA\tthree\tHigh\t\t\tC3\n")
        r = run([sys.executable, gen])
        self.assertEqual(r.returncode, 0, r.stderr)
        out = read(os.path.join(project, "03_TestRail", "Store_Coverage.md"))
        self.assertIn("Unknown store tag", out)
        self.assertIn("[S9]", out)
        write(index, "")
        self.assertNotEqual(run([sys.executable, gen]).returncode, 0)
        self.assertNotEqual(self.add(project, self.conf("a.conf", [("S1", True), ("S2", False)])).returncode, 0)


class SecretsAdviceTests(unittest.TestCase):
    def test_docs_warn_about_cowork_and_do_not_send_secrets_to_env(self):
        for name in ("README.md", "SECURITY.md", "GUIDE_Setting_Up_a_QA_Claude_Project.md"):
            self.assertIn("In Cowork the deny rules", read(os.path.join(ROOT, name)), name)
        self.assertNotIn("reads them from `.env`", read(os.path.join(KIT, "CLAUDE.md")))


class DocsTests(unittest.TestCase):
    def test_grep_with_alternation_uses_extended_regex(self):
        bad = []
        pat = re.compile(r"grep(?![^`\n]*(?:-E|-[a-zA-Z]*E))[^`\n]*\"[^\"\n]*\|[^\"\n]*\"")
        for base, dirs, files in os.walk(KIT):
            for f in files:
                if f.endswith((".md", ".py")):
                    p = os.path.join(base, f)
                    for n, line in enumerate(read(p).splitlines(), 1):
                        if pat.search(line):
                            bad.append("%s:%d" % (os.path.relpath(p, ROOT), n))
        self.assertEqual(bad, [], "grep with | needs -E: %s" % bad)


if __name__ == "__main__":
    unittest.main(verbosity=2)
