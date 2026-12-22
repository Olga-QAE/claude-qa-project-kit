#!/usr/bin/env bash
# Checks that the project setup is complete. Usage: bash check_setup.sh [--quiet]
# --quiet: print only problems (used by Claude at session start). Exit code 1 if anything is wrong.
cd "$(dirname "$0")" || exit 1
Q=0; [ "${1:-}" = "--quiet" ] && Q=1
PREFIX=""; KEY=""
problems=0; out=""
add(){ out+="$1"$'\n'; problems=$((problems+1)); }

# 0. required files and folders, then setup.info (read as data, never executed)
for p in CLAUDE.md AGENTS.md README.md .claude/agents .claude/skills 00_Templates 01_Knowledge_Base/_KB_MAP.md 02_Tasks 03_TestRail; do
  [ -e "$p" ] || add "MISSING: $p (required; is this the project root? was init_project.sh run?)"
done
if [ -f .claude/setup.info ]; then
  KEY=$(sed -n 's/^KEY=\([A-Za-z0-9_]*\)$/\1/p' .claude/setup.info | head -1)
  PREFIX=$(sed -n 's/^PREFIX=\([a-z0-9]*\)$/\1/p' .claude/setup.info | head -1)
  { [ -n "$KEY" ] && [ -n "$PREFIX" ]; } || add "BAD .claude/setup.info: expected lines KEY=<letters/digits/underscore> and PREFIX=<lowercase letters/digits>"
else
  add "MISSING: .claude/setup.info (created by init_project.sh)"
fi

# 0b. security settings: every deny rule that keeps Claude away from .env and other secrets must exist, spelled exactly.
#     Fail closed: only the explicit answer OK passes, so a missing or broken python3 is a problem, not a silent pass.
if [ -f .claude/settings.json ]; then
  sec=$(python3 -I -c 'import json, sys
required = ["Read(./.env)", "Read(./**/.env)", "Read(./.env.*)", "Read(./**/.env.*)",
            "Read(./.mcp.json)", "Read(./**/.mcp.json)", "Read(./**/claude_desktop_config.json)"]
try:
    deny = json.load(open(".claude/settings.json", encoding="utf-8"))["permissions"]["deny"]
    assert isinstance(deny, list)
except Exception as e:
    print("unreadable, or no permissions.deny list (" + type(e).__name__ + ")"); sys.exit(0)
missing = [r for r in required if r not in deny]
print("missing deny rule(s): " + ", ".join(missing) if missing else "OK")' 2>/dev/null)
  case "$sec" in
    OK) ;;
    "") add "SECURITY SETTINGS: .claude/settings.json was NOT checked: python3 is missing or does not run (install python3, then run this check again)";;
    *)  add "SECURITY SETTINGS: .claude/settings.json: $sec (copy the file from the kit's starter_kit/.claude/)";;
  esac
else
  add "MISSING: .claude/settings.json (the deny rules that keep Claude away from .env and secrets; copy it from the kit's starter_kit/.claude/)"
fi

# 1. unfilled setup markers (two at-signs followed by a capital letter)
m=$(grep -rnIoE --exclude-dir=Claude_Setup --exclude=SETUP_TODO.md --exclude=check_setup.sh --exclude='.env*' '@@[A-Z_]+@@|@@FILL:[^@]*@@|@@[A-Z]' CLAUDE.md AGENTS.md README.md .claude 00_Templates 01_Knowledge_Base 02_Tasks 03_TestRail/README.md 2>/dev/null | cut -c1-170)
if [ -n "$m" ]; then add "UNFILLED MARKERS ($(echo "$m" | wc -l | tr -d ' ')) — replace each with your real value:"; out+="$m"$'\n'; fi

# 1b. environment table in CLAUDE.md: rows INT, STG and PROD must exist; a cell holds http(s) URL(s) with a host, or none.
#     Fail closed: only the explicit answer OK passes.
if [ -f CLAUDE.md ]; then
  env_out=$(python3 -I -c 'import re, sys
from urllib.parse import urlsplit

def good(url):
    if "[" not in url:
        url = url.split("]")[0]
    try:
        parts = urlsplit(url.rstrip("*_"))
        parts.port
        host = parts.hostname or ""
    except ValueError:
        return False
    return ":" in host or re.match(r"^(?:[\w-]+\.)*[\w-]+\.?$", host) is not None

def say(line):
    sys.stdout.buffer.write((line + "\n").encode("utf-8"))

text = open("CLAUDE.md", encoding="utf-8", errors="replace").read()
found = 0
for env in ("INT", "STG", "PROD"):
    rows = re.findall(r"^\|[ \t*]*" + env + r"[ \t*]*\|(.*)$", text, re.M)
    if not rows:
        say("MISSING in CLAUDE.md: the " + env + " row of the Environments table (keep it; write none if there is no such environment)")
        found += 1
    for row in rows:
        for cell in row.split("|")[:2]:
            value = cell.strip()
            if "@@" in value or value in ("\u2014", "-") or value.lower() in ("none", "n/a"):
                continue
            urls = re.findall(r"https?://[^\s,;|<>()\x60\x22\x27]*", value, re.I)
            if not urls or not all(good(u) for u in urls):
                say("BAD URL in CLAUDE.md, " + env + ": \x27" + value + "\x27 (use http:// or https:// with a host name, or write none)")
                found += 1
if not found:
    say("OK")' 2>/dev/null)
  case "$env_out" in
    OK) ;;
    "") add "ENVIRONMENTS: the table in CLAUDE.md was NOT checked: python3 is missing or does not run";;
    *)  while IFS= read -r line; do add "$line"; done <<< "$env_out";;
  esac
fi

# 2. template leftovers (the generic project name / prefix must be gone). Whole words only, so a real key such as
#    PRJX or a prefix such as myprj is not reported. Only file, line number and the match are printed.
pat="P""RJ_NAME|(^|[^A-Za-z0-9_])(P""RJ([^A-Za-z0-9_]|$)|pr""j-)"
l=$(grep -rnIoE --exclude-dir=Claude_Setup --exclude=SETUP_TODO.md --exclude=check_setup.sh --exclude='.env*' "$pat" CLAUDE.md .claude 00_Templates 01_Knowledge_Base 03_TestRail/README.md 2>/dev/null | cut -c1-140)
[ -n "$l" ] && { add "TEMPLATE LEFTOVERS (generic placeholder name still present):"; out+="$l"$'\n'; }

# 3. agents and skills: names match files and start with the project prefix
if [ -n "$PREFIX" ]; then
  for f in .claude/agents/*.md; do [ -e "$f" ] || continue
    n=$(sed -n 's/^name: *\([^ #]*\).*/\1/p' "$f" | head -1); b=$(basename "$f" .md)
    [ "$n" = "$b" ] || add "AGENT NAME MISMATCH: $f has name '$n' (file name '$b')"
    case "$b" in "$PREFIX"-*) ;; *) add "AGENT PREFIX: $f does not start with '$PREFIX-' (copied from another project?)";; esac
  done
  for d in .claude/skills/*/; do [ -d "$d" ] || continue
    b=$(basename "$d"); n=$(sed -n 's/^name: *\([^ #]*\).*/\1/p' "$d/SKILL.md" 2>/dev/null | head -1)
    [ -f "$d/SKILL.md" ] || add "SKILL WITHOUT SKILL.md: $d"
    [ "$n" = "$b" ] || add "SKILL NAME MISMATCH: $d has name '$n'"
    case "$b" in "$PREFIX"-*) ;; *) add "SKILL PREFIX: $d does not start with '$PREFIX-'";; esac
  done
fi

# 3b. every agent and skill of the kit must be present
if [ -n "$PREFIX" ]; then
  for n in env-runner file-scout housekeeper log-triage qa-writer risk-analyst run-auditor spec-reader; do
    [ -f ".claude/agents/$PREFIX-$n.md" ] || add "MISSING: agent $PREFIX-$n"
  done
  for n in delegation review-cases review-requirements task-wrapup test-cases; do
    [ -f ".claude/skills/$PREFIX-$n/SKILL.md" ] || add "MISSING: skill $PREFIX-$n"
  done
fi

# 4. backup copies in sync with .claude
if [ -d 00_Templates/Claude_Setup ]; then
  diff -rq .claude/agents 00_Templates/Claude_Setup/agents >/dev/null 2>&1 || add "OUT OF SYNC: .claude/agents differs from 00_Templates/Claude_Setup/agents (copy one over the other)"
  diff -rq .claude/skills 00_Templates/Claude_Setup/skills >/dev/null 2>&1 || add "OUT OF SYNC: .claude/skills differs from 00_Templates/Claude_Setup/skills"
else
  add "MISSING: 00_Templates/Claude_Setup (backup copies; restore: mkdir -p 00_Templates/Claude_Setup && cp -R .claude/agents .claude/skills 00_Templates/Claude_Setup/)"
fi

# 5. TestRail baseline present (warning only, does not fail the check)
warn=""
ls 03_TestRail/raw_export/* 2>/dev/null | grep -qv PUT_TESTRAIL || warn+="NOTE: 03_TestRail/raw_export/ has no export yet"$'\n'
[ -f 03_TestRail/Case_Index.tsv ] || warn+="NOTE: 03_TestRail/Case_Index.tsv not built yet (python3 _generator/build_index.py ...)"$'\n'

if [ $problems -gt 0 ]; then
  echo "SETUP INCOMPLETE — $problems problem(s):"; printf '%s' "$out"; [ -n "$warn" ] && printf '%s' "$warn"; exit 1
fi
[ $Q -eq 1 ] || { echo "SETUP OK — no unfilled markers, names and copies consistent."; [ -n "$warn" ] && printf '%s' "$warn"; }
exit 0
