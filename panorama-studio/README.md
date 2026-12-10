# AI continuation — read first

**Current approved project standard and scene history:** [Foot-washing AI handoff](archive/foot-washing/HANDOFF.md). [Full-resolution visual reference and import status](archive/foot-washing/VISUAL_REFERENCE.md) · [Exact asset manifest](archive/foot-washing/manifest.json).

The approved TikTok format uses five non-overlapping directional images plus one exact closing copy. Do not use the older overlap/perspective experiments as the final visual standard. The handoff documents the user's quality requirements, the AI reconstruction workflow, and remaining limitations. The full-resolution image assets are packaged separately and are not yet committed; the embedded preview is a thumbnail, not an HD master.

---

# Panorama Studio
Independent experimental project on the `panorama-studio` branch. No changes to the production website.

## Goal
A viewer stays at exactly one camera origin and rotates horizontally through a single spherical panorama. People, objects, light and geography do not regenerate between frames.

## Run
Python 3.10+:
```sh
python -m pip install -r panorama-studio/requirements.txt
python panorama-studio/studio.py scene.png --output output --frames 24 --hfov 110 --pitch -10 --repair
```
Input must be a genuine 2:1 equirectangular panorama. A 2:1 aspect ratio alone does not prove correct spherical geometry. Use 8K or higher source resolution for best detail. For a wider or narrower view adjust horizontal FOV, pitch and yaw. The optional seam repair only corrects edge colors; it cannot invent matching physical geography.

Outputs: numbered 1080×1920 JPEG sequence in ZIP, offline touch/drag preview HTML, corrected panorama, contact sheet and JSON audit including SHA-256, exact 0°/360° rendering equality, seam error and angular overlap. Select the JPEGs in filename order in TikTok photo mode. TikTok slides are discrete, not native spherical VR.

## Review loop
1. Generate a SINGLE continuous panorama with the original subjects in one direction and the background extending all the way around.
2. Render every direction, examine contact sheet and swipe preview.
3. Inspect front composition, opposite direction, wrap seam, all people/anatomy and physical consistency.
4. If the source has geometry errors or inadequate resolution, regenerate the source; adjust camera parameters only for framing. Do not generate each slide independently.
5. Never equate passing numeric checks with artistic perfection. Keep rejected attempts and audit reports.

No GPU or paid API is required for rendering. Generating new photorealistic source art is a separate operation; this tool does not claim to generate new 3D geometry from a single ordinary photo.

## First scene experiment — December 10, 2026
Foot-washing by the sea, generated as one 1774×887 panorama. Tested locally in two complete iterations.

| Candidate | Horizontal FOV | Source angular calibration | Result |
|---|---:|---:|---|
| V1 | 110° | 1.0 | Wrap checks passed; visually stretched foreground |
| V2 | 90° | 1.4 | Preferred compromise: less front distortion; softer opposite direction |

Selected command:
```sh
python panorama-studio/studio.py scene.png --output output --frames 24 --hfov 90 --pitch -8 --source-zoom 1.4 --repair
```

V2 verified: 24 JPEGs at 1080×1920; 15° yaw increments; 75° nominal neighboring angular overlap; exact rendering equality at yaw 0° and 360°; edge color MAE 24.6204 to 0; ZIP integrity and every frame SHA-256 checked. This is NOT a visual perfection certificate. The generated source is well below 8K, and a seam color fix does not establish matching geometry. Source angular calibration trades detail in the opposite direction for more natural foreground framing. Original artwork and full-resolution output were produced as local artifacts.

## Current TikTok manual-swipe standard (supersedes the 24-view experimental default)
Default: five unique views at 0, 72, 144, 216 and 288 degrees, followed by a byte-identical copy of the first at 360 degrees. Six full-screen portrait slides, five swipes. A nominal 90-degree horizontal field of view provides 18 degrees of overlap. Increase the count only when framing or visual continuity requires it. Four unique views can be used only with a wider field of view and visual approval. All unique-direction JPEG hashes must differ; otherwise export is rejected. The preview stops at the final slide to mimic a manual carousel. Hashes verify exact duplicates, not perceptual similarity, which still requires review.

## Pixel-matched continuity mode (recommended for manual swipe)
Run `python panorama-studio/continuous.py scene.png --output output-continuous` on a seam-reviewed 2:1 panorama. It renders one cylindrical strip and slices 1080×1920 lossless PNGs with exactly 216 shared columns between consecutive slides, including the closing transition. Five unique directions and a sixth identical closing slide. The exporter rejects duplicate unique directions and mismatched shared regions. Local test on the biblical scene passed all five pixel-overlap checks. The source image remains 1774×887; exact overlap does not guarantee original scene fidelity, perfect geometry, or identical display after TikTok processing. The earlier perspective renderer remains available for comparison.

## Approved edge-to-edge artwork: HD enhancement (current visual standard)
The five unique PNG slides must form one non-overlapping horizontal strip, with the sixth an exact closing copy. This supersedes overlap mode for the approved artwork. Run `python panorama-studio/enhance.py approved-six-slides.zip --output panorama-hd`. The enhancer joins the five approved slides, performs uniform vibrance and luminance detail grading, then slices at the original coordinates. No individual image generation, geometric transformation or new objects. It preserves the original wrap edge rather than amplifying its discontinuity. It rejects invalid dimensions, duplicate directions, failed reconstruction and nonmatching closing bytes. The local edition also generates an offline preview and a before/after comparison. Local export audit: six 1080×1920 lossless PNGs, five unique, closing PNG byte-identical, ZIP integrity and manifest hashes checked. The source resolution and original wrap geometry still limit photorealism; numerical checks cannot certify artistic perfection.
