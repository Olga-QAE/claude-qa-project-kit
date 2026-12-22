#!/usr/bin/env bash
# Usage: ./init_project.sh <target_dir> <TICKET_KEY> <agent_prefix> "<Project Name>"
# Example: ./init_project.sh ~/Documents/Claude/ACME ACME acme "Acme Shop"
# Asks for project values, cleans and checks them, shows a summary and asks for confirmation, then writes them into
# all files. Anything left empty stays as a marker (two at-signs + name) that check_setup.sh reports.
# TYPE EVERY ANSWER BY HAND AS ONE SHORT LINE. Do not paste tables or several lines.
set -euo pipefail
[ $# -eq 4 ] || { echo 'Usage: init_project.sh <target_dir> <TICKET_KEY> <agent_prefix> "<Project Name>"'; exit 1; }
TARGET="$1"; KEY="$2"; PFX="$3"; NAME="$4"
KIT="$(cd "$(dirname "$0")" && pwd)/starter_kit"
[ -d "$KIT" ] || { echo "starter_kit not found next to this script"; exit 1; }
case "$PFX" in *[!a-z0-9]*|"") echo "prefix must be lowercase letters/digits, e.g. acme"; exit 1;; esac
printf '%s' "$KEY" | grep -Eq '^[A-Z][A-Z0-9_]+$' || { echo "ticket key must be capital letters/digits/underscore with no spaces, at least 2 characters, e.g. ACME (got: '$KEY')"; exit 1; }
[ "$KEY" != "PRJ" ] && [ "$PFX" != "prj" ] || { echo "PRJ / prj are the template placeholders: choose your own ticket key and prefix"; exit 1; }
case "$NAME" in *$'\n'*|"") echo "project name must be one non-empty line"; exit 1;; esac
if [ -d "$TARGET" ] && [ -n "$(ls -A "$TARGET" 2>/dev/null)" ]; then
  echo "Target $TARGET is not empty — use a new/empty folder (or delete the old test folder first)"; exit 1; fi

INTERACTIVE=0
if [ -t 0 ] || [ -n "${SETUP_FORCE_INTERACTIVE:-}" ]; then INTERACTIVE=1; fi

# one clean line: tabs/CR -> space, "|" -> "/" (it would break Markdown tables), collapse and trim spaces
clean(){ printf '%s' "$1" | tr '\t\r' '  ' | sed -e 's/|/\//g' -e 's/  */ /g' -e 's/^ //' -e 's/ $//'; }
# prints a reason if the answer looks wrong, nothing if it is fine
problem(){
  local kind="$1" raw="$2" v="$3"
  case "$raw" in *$'\t'*) echo "it contains a TAB, so it looks like pasted text or a table — type the answer by hand"; return;; esac
  if [ ${#v} -gt 160 ]; then echo "it is very long (${#v} characters) — expected one short line"; return; fi
  case "$kind" in
    url)   printf '%s' "$v" | grep -Eq '^https?://' || echo "it does not start with http:// or https://";;
    email) printf '%s' "$v" | grep -Eq '^[^ ()@]+@[^ ()@]+\.[^ ()@]+$' || echo "it is not a plain e-mail address (no spaces or brackets, e.g. qa+1@example.com)";;
  esac
}
ask(){ # ask TOKEN kind "question"  -> prints the cleaned value (empty = fill later)
  local var="SETUP_$1" kind="$2" q="$3" raw="" v="" why="" again=""
  if [ -n "${!var:-}" ]; then clean "${!var}"; return 0; fi
  [ "$INTERACTIVE" = 1 ] || return 0
  while :; do
    IFS= read -r -p "$q (Enter = fill later): " raw || raw=""
    v=$(clean "$raw")
    if [ -z "$v" ]; then return 0; fi
    why=$(problem "$kind" "$raw" "$v")
    if [ -z "$why" ]; then printf '%s' "$v"; return 0; fi
    echo "  ! Check this answer: $why." >&2
    IFS= read -r -p "  Press Enter to type it again, or type y to keep it as it is: " again || again=""
    case "$again" in y|Y) printf '%s' "$v"; return 0;; esac
  done
}

[ "$INTERACTIVE" = 1 ] && echo "Project values. Type each answer by hand as ONE short line (do not paste tables). Enter = fill later."
STACK=$(ask STACK text "Stack in one line, e.g. 'Magento 2 storefront + ERP + Stripe'")
LANGV=$(ask LANG text "Language for chat with Claude, e.g. Ukrainian")
EMAIL=$(ask TEST_EMAIL email "Test e-mail for test orders / accounts, e.g. qa+NN@example.com, NN = any number")
INT=$(ask INT_URL url "INT storefront URL");  INTA=$(ask INT_ADMIN_URL url "INT admin URL")
STG=$(ask STG_URL url "STG storefront URL");  STGA=$(ask STG_ADMIN_URL url "STG admin URL")
PROD=$(ask PROD_URL url "PROD storefront URL")
FLOWS=$(ask CRITICAL_FLOWS text "Critical flows to regress, comma separated, e.g. login, add to cart, checkout, payment")
SRC=$(ask SOURCES_OF_TRUTH text "Systems that own data, one short line, e.g. storefront / ERP / payment provider")

show(){ if [ -n "$2" ]; then printf '  %-26s %s\n' "$1" "$2"; else printf '  %-26s %s\n' "$1" "(fill later)"; fi; }
echo; echo "You entered:"
show "Project" "$NAME ($KEY, prefix $PFX)"; show "Stack" "$STACK"; show "Chat language" "$LANGV"; show "Test e-mail" "$EMAIL"
show "INT storefront" "$INT"; show "INT admin" "$INTA"; show "STG storefront" "$STG"; show "STG admin" "$STGA"
show "PROD storefront" "$PROD"; show "Critical flows" "$FLOWS"; show "Systems that own data" "$SRC"; echo
if [ "$INTERACTIVE" = 1 ] && [ -z "${SETUP_ASSUME_YES:-}" ]; then
  ok=""; IFS= read -r -p "Create the project with these values? [Y/n]: " ok || ok=""
  case "$ok" in n|N) echo "Cancelled. Nothing was created."; exit 1;; esac
fi

mkdir -p "$TARGET"
esc(){ printf '%s' "$1" | sed -e 's/[\\|&]/\\&/g'; }
cp -R "$KIT/." "$TARGET/"
cd "$TARGET"
find . -depth -name 'prj-*' | while read -r p; do mv "$p" "$(dirname "$p")/${PFX}-${p##*/prj-}"; done

SED=$(mktemp)
{
  # the project name goes in LAST (through a sentinel), so a name that contains "PRJ" or "prj-" is not rewritten again
  echo "s|PRJ_NAME|ZZSETUPNAMEZZ|g"; echo "s|PRJ-XXX|$(esc "$KEY")-XXX|g"; echo "s|PRJ-000|$(esc "$KEY")-000|g"
  echo "s|prj-|$(esc "$PFX")-|g"; echo "s|PRJ|$(esc "$KEY")|g"
  [ -n "$STACK" ] && echo "s|@@STACK@@|$(esc "$STACK")|g"
  [ -n "$LANGV" ] && echo "s|@@LANG@@|$(esc "$LANGV")|g"
  [ -n "$EMAIL" ] && echo "s|@@TEST_EMAIL@@|$(esc "$EMAIL")|g"
  [ -n "$INT" ]  && echo "s|@@INT_URL@@|$(esc "$INT")|g"
  [ -n "$INTA" ] && echo "s|@@INT_ADMIN_URL@@|$(esc "$INTA")|g"
  [ -n "$STG" ]  && echo "s|@@STG_URL@@|$(esc "$STG")|g"
  [ -n "$STGA" ] && echo "s|@@STG_ADMIN_URL@@|$(esc "$STGA")|g"
  [ -n "$PROD" ] && echo "s|@@PROD_URL@@|$(esc "$PROD")|g"
  [ -n "$FLOWS" ] && echo "s|@@CRITICAL_FLOWS@@|$(esc "$FLOWS")|g"
  [ -n "$SRC" ]  && echo "s|@@SOURCES_OF_TRUTH@@|$(esc "$SRC")|g"
  echo "s|ZZSETUPNAMEZZ|$(esc "$NAME")|g"
} > "$SED"
while read -r f; do
  { sed -f "$SED" "$f" > "$f.tmp" && cat "$f.tmp" > "$f" && rm -f "$f.tmp"; } || { echo "ERROR: could not write values into $f" >&2; exit 1; }
done < <(find . -type f \( -name '*.md' -o -name '*.json' -o -name '*.py' -o -name '*.sh' -o -name '*.txt' \))
rm -f "$SED"
printf 'KEY=%s\nPREFIX=%s\n' "$KEY" "$PFX" > .claude/setup.info
chmod +x check_setup.sh
[ -f gitignore.template ] && mv gitignore.template .gitignore   # keeps .env and other local files out of git
mkdir -p 00_Templates/Claude_Setup && cp -R .claude/agents 00_Templates/Claude_Setup/agents && cp -R .claude/skills 00_Templates/Claude_Setup/skills

echo; echo "Project skeleton created in $TARGET"; echo
{ echo "# SETUP TODO (generated by init_project.sh — delete when check_setup.sh says SETUP OK)"; echo
  echo "Fill every item below by hand, then run: bash check_setup.sh"
  echo "After editing .claude/agents or .claude/skills copy them to 00_Templates/Claude_Setup/ (the check reports differences)."; echo
  bash check_setup.sh || true; } > SETUP_TODO.md || true
bash check_setup.sh | head -40 || true
echo; echo "Full list: $TARGET/SETUP_TODO.md   ·   Re-check any time: bash check_setup.sh"
echo "Git: keep this folder only in a PRIVATE repository (CLAUDE.md and the agents hold your project URLs)."
