# Lattice cryptography, from a basis to Learning With Errors

Three Manim scenes tell one story:

1. A lattice is every whole-number combination of a basis, and a second basis can describe the same points with long arrows.
2. The shortest vector is obvious in a short basis and hidden in a long one. Rounding to the closest vector works in the short basis and misses in the long one.
3. Learning With Errors publishes those noisy combinations. A one-bit Regev encryption shows why the secret still decrypts.

The geometry is 2D on purpose. Captions say that real schemes use hundreds of dimensions.

Formulas are set with Pango text, so a TeX install is not required.

## Setup

Manim needs Cairo, Pango, and FFmpeg. On Arch / Omarchy:

```bash
sudo pacman -S cairo pango ffmpeg pkgconf
```

On Debian or Ubuntu:

```bash
sudo apt install libcairo2-dev libpango1.0-dev ffmpeg pkg-config
```

Use Python 3.11, 3.12, or 3.13. Manim does not yet ship wheels for every newer interpreter.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the commands below from the repository root.

## Preview

```bash
manim -pql lattice_crypto/scenes/foundations.py LatticeBasics
manim -pql lattice_crypto/scenes/hard_problems.py HardProblems
manim -pql lattice_crypto/scenes/lwe.py LearningWithErrors
```

`-ql` is 480p15, for checking timing. `-qh` is 1080p60.

## One file

Render all three scenes with the same quality flag, then concatenate. This list matches `-ql`:

```bash
cat > concat.txt << 'EOF'
file 'media/videos/foundations/480p15/LatticeBasics.mp4'
file 'media/videos/hard_problems/480p15/HardProblems.mp4'
file 'media/videos/lwe/480p15/LearningWithErrors.mp4'
EOF
ffmpeg -f concat -safe 0 -i concat.txt -c copy lattice-lwe.mp4
```

For `-qh`, replace `480p15` with `1080p60`.

## Checks

```bash
pytest
```

The tests lock the shared lattice (the long basis is a determinant -1 change of basis), the closest-vector rounding used on screen, and the mod-37 encryption:

- bit 1 leaves remainder 20, nearer `q/2`
- bit 0 leaves remainder 2, nearer 0
