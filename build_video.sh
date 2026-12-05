#!/usr/bin/env bash
# Render the three scenes at the same quality and stitch them into lattice-lwe.mp4.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if [[ -x "$ROOT/.venv/bin/manim" ]]; then
  MANIM="$ROOT/.venv/bin/manim"
elif command -v manim >/dev/null 2>&1; then
  MANIM="$(command -v manim)"
else
  echo "manim is not installed. Create .venv and run: pip install -r requirements.txt" >&2
  exit 1
fi

QUALITY="${1:-m}"
case "$QUALITY" in
  l) DIR="480p15" ;;
  m) DIR="720p30" ;;
  h) DIR="1080p60" ;;
  p) DIR="1440p60" ;;
  k) DIR="2160p60" ;;
  *)
    echo "Usage: $0 [l|m|h|p|k]" >&2
    exit 1
    ;;
esac

"$MANIM" -q"$QUALITY" lattice_crypto/scenes/foundations.py LatticeBasics
"$MANIM" -q"$QUALITY" lattice_crypto/scenes/hard_problems.py HardProblems
"$MANIM" -q"$QUALITY" lattice_crypto/scenes/lwe.py LearningWithErrors

LIST="$(mktemp)"
trap 'rm -f "$LIST"' EXIT
cat > "$LIST" << EOF
file '$ROOT/media/videos/foundations/${DIR}/LatticeBasics.mp4'
file '$ROOT/media/videos/hard_problems/${DIR}/HardProblems.mp4'
file '$ROOT/media/videos/lwe/${DIR}/LearningWithErrors.mp4'
EOF

ffmpeg -y -f concat -safe 0 -i "$LIST" -c copy "$ROOT/lattice-lwe.mp4"
echo "Wrote $ROOT/lattice-lwe.mp4"
