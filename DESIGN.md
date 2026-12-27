# After Midnight

A fictional late-night creative studio: one-bit, hand-drawn pixel illustration with a continuous 16-second loop. It is an artwork, not a recording or representation of actual hours worked. Generic screen glyphs are original, fictional snippets.

- Native desktop grid: 420 × 370; portrait: 420 × 430. Both rendered at 2× nearest-neighbor into downloadable GIFs.
- Only black and white; all apparent shading is spatially ordered binary dithering.
- Embedded bitmap glyph rasterization with a pinned Pillow release makes font silhouettes sharp, reproducible and free of custom font downloads.
- 20 authored frames/s, with duplicate frame coalescing allowed. Midnight crosses at 4s; the clock reaches 12:01 at 11s, then dissolves into the starting pose for the loop.
- White cloud mascot with two dark eyes follows authored 3D-feeling angular arcs, banks into bursts with ease-out hover and counter-tilt, reverses direction, scales according to depth and is occluded by the sitter during back passes. It sends a short pulse toward the monitor at hover points. Typing hands, cursor, screen preview, stars and steam animate independently.
- Responsive local picture sources; still images for reduced motion. No external image or tracking dependency.

Rebuild: `python -m pip install Pillow==13.0.0`, then `python scripts/build_assets.py`. Validate with `python scripts/verify.py`. The browser smoke test additionally uses pinned Playwright.
