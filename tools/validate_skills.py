#!/usr/bin/env python3
"""Validate the skills and agents of this kit. Standard library only.

Usage (from the repository root):  python3 -I tools/validate_skills.py
Exit code 0 = no errors, 1 = at least one error. Warnings never fail the run.
The frontmatter is parsed with PyYAML when it is installed (the GitHub Action installs it). Without PyYAML a stricter
fallback rule is used: an unquoted value must not contain ": " or " #" (the usual cause of invalid YAML).
"""
import ast
import os
import re
import sys

try:
    import yaml  # optional: real YAML parser
except ImportError:  # pragma: no cover
    yaml = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "starter_kit")
SKILLS = os.path.join(KIT, ".claude", "skills")
AGENTS = os.path.join(KIT, ".claude", "agents")
EXTRA_SKILLS = os.path.join(ROOT, "Token_Optimization_Skill")
AUTO = os.path.join(ROOT, "Automation_Addon")
STORES_TEMPLATE = os.path.join(ROOT, "Multi_Store_Addon", "addon_kit", "skill_stores_SKILL.md")
PATH_RE = re.compile(r"`((?:00_Templates|01_Knowledge_Base|03_TestRail)/[A-Za-z0-9_./-]+)`")
PLACEHOLDER = ("<", ">", "*", "XXX", "@@", "DD-MM")
MODELS = {"haiku", "sonnet", "opus", "inherit"}
# Files that the TestRail index generator creates inside a real project (not part of the kit).
GENERATED = {"03_TestRail/Coverage_Map.md", "03_TestRail/Case_Index.tsv"}

errors, warnings = [], []


def err(path, msg):
    errors.append("ERROR   %s: %s" % (os.path.relpath(path, ROOT), msg))


def warn(path, msg):
    warnings.append("WARNING %s: %s" % (os.path.relpath(path, ROOT), msg))


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def yaml_problem(block):
    """Return a short message when the frontmatter is not valid YAML, else an empty string."""
    block = block.replace("{{KEY}}", "KEY").replace("{{PFX}}", "pfx")  # add-on templates
    if yaml is not None:
        try:
            data = yaml.safe_load(block)
        except Exception as exc:  # any parser error
            return str(exc).splitlines()[0]
        return "" if isinstance(data, dict) else "frontmatter is not a key: value mapping"
    for line in block.splitlines():
        m = re.match(r"^[A-Za-z_-]+:\s+(.*)$", line)
        if m:
            v = m.group(1)
            if v[:1] not in "\"'|>[{" and (": " in v or " #" in v):
                return 'unquoted value contains ": " or " #" - put the value in double quotes'
    return ""


def unquote(value):
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def frontmatter(path):
    """Return (dict, body) or (None, text) when there is no frontmatter. Invalid YAML is reported as an error."""
    text = read(path)
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        return None, text
    problem = yaml_problem(m.group(1))
    if problem:
        err(path, "invalid YAML in the frontmatter: %s" % problem)
    data = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            data[key.strip()] = unquote(value.strip())
    return data, m.group(2)


def check_paths(path, text):
    """Backticked kit paths must exist (placeholders and wildcards are skipped)."""
    for ref in sorted(set(PATH_RE.findall(text))):
        if ref in GENERATED or any(token in ref for token in PLACEHOLDER) or ref.endswith("/"):
            continue
        if not os.path.exists(os.path.join(KIT, ref)):
            err(path, "referenced path does not exist in starter_kit: %s" % ref)


def check_skill(skill_dir, prefix, require_description_prefix):
    name = os.path.basename(skill_dir)
    path = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(path):
        err(skill_dir, "missing SKILL.md")
        return
    fm, body = frontmatter(path)
    if fm is None:
        err(path, "no frontmatter (--- block with name and description)")
        return
    if fm.get("name") != name:
        err(path, "name '%s' does not match folder '%s'" % (fm.get("name"), name))
    if prefix and not name.startswith(prefix):
        err(path, "skill name must start with '%s'" % prefix)
    desc = fm.get("description", "")
    if not desc:
        err(path, "empty description")
    elif len(desc) > 1024:
        err(path, "description is longer than 1024 characters (%d)" % len(desc))
    elif require_description_prefix and not desc.startswith(require_description_prefix):
        err(path, "description must start with '%s' so the skill does not fire in other projects" % require_description_prefix)
    if not re.search(r"\b(use|used|when|before|after|at the end)\b", desc, re.I):
        warn(path, "description should say WHEN to use the skill")
    if len(body.strip()) < 200:
        warn(path, "body is very short")
    if not re.search(r"^# ", body, re.M):
        warn(path, "no top-level heading in the body")
    ex = os.path.join(skill_dir, "examples")
    if os.path.isdir(ex):
        for f in ("input.md", "output.md"):
            p = os.path.join(ex, f)
            if not os.path.isfile(p) or not read(p).strip():
                err(ex, "examples/%s is missing or empty" % f)
    elif name.startswith("prj-review-"):
        err(skill_dir, "review skills need examples/input.md and examples/output.md")
    check_paths(path, read(path))


def check_agent(path):
    name = os.path.basename(path)[:-3]
    fm, body = frontmatter(path)
    if fm is None:
        err(path, "no frontmatter")
        return
    if fm.get("name") != name:
        err(path, "name '%s' does not match file '%s'" % (fm.get("name"), name))
    if not name.startswith("prj-"):
        err(path, "agent name must start with 'prj-'")
    if not fm.get("description"):
        err(path, "empty description")
    if fm.get("model") not in MODELS:
        err(path, "model must be one of %s (got '%s')" % (sorted(MODELS), fm.get("model")))
    check_paths(path, read(path))


def check_python():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for f in files:
            if f.endswith(".py"):
                p = os.path.join(base, f)
                try:
                    ast.parse(read(p), filename=p)
                except SyntaxError as exc:
                    err(p, "syntax error: %s" % exc)


def main():
    if not os.path.isdir(SKILLS):
        print("ERROR starter_kit/.claude/skills not found. Run from the repository root.")
        return 1
    skill_dirs = sorted(d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d)))
    for d in skill_dirs:
        check_skill(os.path.join(SKILLS, d), "prj-", "PRJ QA:")
    if os.path.isdir(AGENTS):
        for f in sorted(os.listdir(AGENTS)):
            if f.endswith(".md"):
                check_agent(os.path.join(AGENTS, f))
    if os.path.isdir(EXTRA_SKILLS):
        for d in sorted(os.listdir(EXTRA_SKILLS)):
            full = os.path.join(EXTRA_SKILLS, d)
            if os.path.isdir(full):
                check_skill(full, None, None)
    for f in ("CLAUDE.md",):
        p = os.path.join(KIT, f)
        if os.path.isfile(p):
            check_paths(p, read(p))
    if os.path.isdir(os.path.join(AUTO, "skills")):
        for d in sorted(os.listdir(os.path.join(AUTO, "skills"))):
            full = os.path.join(AUTO, "skills", d)
            if os.path.isdir(full):
                check_skill(full, "prj-", None)
    if os.path.isdir(os.path.join(AUTO, "agents")):
        for f in sorted(os.listdir(os.path.join(AUTO, "agents"))):
            if f.endswith(".md"):
                check_agent(os.path.join(AUTO, "agents", f))
    if os.path.isfile(STORES_TEMPLATE):
        m = re.match(r"^---\n(.*?)\n---", read(STORES_TEMPLATE), re.S)
        problem = yaml_problem(m.group(1)) if m else "no frontmatter"
        if problem:
            err(STORES_TEMPLATE, "invalid YAML in the frontmatter: %s" % problem)
    check_python()
    for line in warnings + errors:
        print(line)
    print("Checked %d starter skills, %d errors, %d warnings." % (len(skill_dirs), len(errors), len(warnings)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
