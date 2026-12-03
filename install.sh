#!/usr/bin/env bash
# research-kit installer for macOS / Linux (and Git Bash on Windows).
#
#   curl -fsSL https://raw.githubusercontent.com/AftabAhmedFahim/research-kit/main/install.sh | bash
#   curl -fsSL .../install.sh | bash -s -- --version v0.1.0 --project
#
# Installs the research-kit skill folder from a GitHub release ZIP (verified against
# SHA256SUMS) into ~/.claude/skills/research-kit, or ./.claude/skills/research-kit with
# --project. Any existing install is moved to research-kit.bak-<timestamp> first.
# Never uses sudo. Prints every action.
set -euo pipefail

REPO="AftabAhmedFahim/research-kit"
SKILL="research-kit"
RELEASES_URL="${RESEARCH_KIT_RELEASES_URL:-https://github.com/${REPO}/releases}"

VERSION=""
SCOPE="user"
ACTION="install"
FROM_DIR=""

usage() {
  cat <<EOF
Usage: install.sh [--version vX.Y.Z] [--project] [--uninstall] [--from-dir DIR]

  --version vX.Y.Z  install this release instead of the latest
  --project         install into ./.claude/skills (this project only) instead of ~/.claude/skills
  --uninstall       remove the installed skill (backups are left in place)
  --from-dir DIR    install from a local folder holding research-kit.zip and SHA256SUMS
  -h, --help        show this help
EOF
}

say() { printf 'research-kit: %s\n' "$*"; }
die() { printf 'research-kit: error: %s\n' "$*" >&2; exit 1; }

while [ $# -gt 0 ]; do
  case "$1" in
    --version) [ $# -ge 2 ] || die "--version needs a value like v0.1.0"; VERSION="$2"; shift 2 ;;
    --project) SCOPE="project"; shift ;;
    --uninstall) ACTION="uninstall"; shift ;;
    --from-dir) [ $# -ge 2 ] || die "--from-dir needs a folder"; FROM_DIR="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; die "unknown option: $1" ;;
  esac
done

if [ -n "$VERSION" ]; then
  case "$VERSION" in
    v[0-9]*.[0-9]*.[0-9]*) ;;
    *) die "--version must look like v0.1.0 (got '$VERSION')" ;;
  esac
fi

if [ "$(id -u 2>/dev/null || echo 1000)" = "0" ] && [ "$SCOPE" = "user" ]; then
  say "warning: running as root installs into root's home (${HOME}); you probably want to run this as your own user"
fi

if [ "$SCOPE" = "project" ]; then
  SKILLS_DIR="$(pwd)/.claude/skills"
else
  [ -n "${HOME:-}" ] || die "HOME is not set"
  SKILLS_DIR="${HOME}/.claude/skills"
fi
TARGET="${SKILLS_DIR}/${SKILL}"

is_our_skill() {
  [ -f "$1/SKILL.md" ] && grep -q "^name: ${SKILL}\$" "$1/SKILL.md"
}

if [ "$ACTION" = "uninstall" ]; then
  if [ ! -e "$TARGET" ]; then
    say "nothing to uninstall at ${TARGET}"
    exit 0
  fi
  is_our_skill "$TARGET" || die "${TARGET} exists but is not the research-kit skill; leaving it alone"
  say "removing ${TARGET}"
  rm -rf -- "$TARGET"
  say "uninstalled (backups named ${SKILL}.bak-* in ${SKILLS_DIR} were kept)"
  exit 0
fi

fetch() { # fetch URL DEST
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL --retry 3 -o "$2" "$1"
  elif command -v wget >/dev/null 2>&1; then
    wget -q -O "$2" "$1"
  else
    die "need curl or wget to download"
  fi
}

sha256_of() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print $1}'
  elif command -v openssl >/dev/null 2>&1; then
    openssl dgst -sha256 "$1" | awk '{print $NF}'
  else
    die "need sha256sum, shasum or openssl to verify the download"
  fi
}

extract_zip() { # extract_zip ZIP DESTDIR
  if command -v unzip >/dev/null 2>&1; then
    unzip -q "$1" -d "$2"
  elif command -v python3 >/dev/null 2>&1; then
    python3 -m zipfile -e "$1" "$2"
  elif command -v bsdtar >/dev/null 2>&1; then
    bsdtar -xf "$1" -C "$2"
  else
    die "need unzip, python3 or bsdtar to extract the ZIP"
  fi
}

WORK="$(mktemp -d 2>/dev/null || mktemp -d -t research-kit)"
cleanup() { rm -rf -- "$WORK"; }
trap cleanup EXIT

if [ -n "$FROM_DIR" ]; then
  [ -f "$FROM_DIR/${SKILL}.zip" ] && [ -f "$FROM_DIR/SHA256SUMS" ] || die "${FROM_DIR} must contain ${SKILL}.zip and SHA256SUMS"
  say "using local release files in ${FROM_DIR}"
  cp "$FROM_DIR/${SKILL}.zip" "$FROM_DIR/SHA256SUMS" "$WORK/"
else
  if [ -n "$VERSION" ]; then
    BASE="${RELEASES_URL}/download/${VERSION}"
  else
    BASE="${RELEASES_URL}/latest/download"
  fi
  say "downloading ${BASE}/${SKILL}.zip"
  fetch "${BASE}/${SKILL}.zip" "$WORK/${SKILL}.zip" || die "download failed (does release ${VERSION:-latest} exist?)"
  say "downloading ${BASE}/SHA256SUMS"
  fetch "${BASE}/SHA256SUMS" "$WORK/SHA256SUMS" || die "could not download SHA256SUMS"
fi

EXPECTED="$(awk -v f="${SKILL}.zip" '$2 == f || $2 == "*"f {print $1}' "$WORK/SHA256SUMS" | head -n 1)"
[ -n "$EXPECTED" ] || die "SHA256SUMS has no line for ${SKILL}.zip"
ACTUAL="$(sha256_of "$WORK/${SKILL}.zip")"
if [ "$EXPECTED" != "$ACTUAL" ]; then
  die "checksum mismatch for ${SKILL}.zip (expected ${EXPECTED}, got ${ACTUAL}); nothing was installed"
fi
say "checksum ok (sha256 ${ACTUAL})"

mkdir -p "$WORK/unpacked"
extract_zip "$WORK/${SKILL}.zip" "$WORK/unpacked"
is_our_skill "$WORK/unpacked/${SKILL}" || die "the ZIP does not contain ${SKILL}/SKILL.md; nothing was installed"

say "installing into ${TARGET}"
mkdir -p "$SKILLS_DIR"
if [ -e "$TARGET" ] || [ -L "$TARGET" ]; then
  BACKUP_BASE="${SKILLS_DIR}/${SKILL}.bak-$(date +%Y%m%d-%H%M%S)"
  BACKUP="$BACKUP_BASE"
  n=1
  while [ -e "$BACKUP" ]; do BACKUP="${BACKUP_BASE}-${n}"; n=$((n + 1)); done
  say "backing up the existing install to ${BACKUP}"
  mv -- "$TARGET" "$BACKUP"
fi
mv -- "$WORK/unpacked/${SKILL}" "$TARGET"
chmod +x "$TARGET"/scripts/*.py 2>/dev/null || true

VERSION_LINE="$(grep -m1 'version:' "$TARGET/SKILL.md" | tr -d ' "' | cut -d: -f2 || true)"
say "installed research-kit ${VERSION_LINE:-} at ${TARGET}"
say "start a new Claude Code session (or your agent) and ask, e.g.: research-kit survey: <your topic>"
