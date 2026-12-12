# Panorama Studio — AI continuation (read first)

**Latest requested production standard — December 12, 2026**

The user asked for a full-circle, extremely realistic **4K Bible TikTok post** workflow, then explicitly asked to save the latest project so future AI can create the next scene without relearning it from chat. When asked to make a new post, read these files first:

- [AGENTS.md](AGENTS.md): binding project-specific preferences and delivery checklist for future agents.
- [WORKFLOW_4K.md](WORKFLOW_4K.md): complete reusable production method and visual/numeric quality gates.
- [Moses 4K 360° reference project](archive/moses-red-sea-4k/HANDOFF.md) · [generation prompts](archive/moses-red-sea-4k/PROMPTS.md) · [caption](archive/moses-red-sea-4k/CAPTION.md) · [exact asset manifest](archive/moses-red-sea-4k/manifest.json).
- [Full-resolution 4K images](archive/moses-red-sea-4k/images/) · [panoramic overview (preview only)](archive/moses-red-sea-4k/images/preview.jpg). Open the individual PNGs raw/download at native size; do not treat a thumbnail as an HD reference.
- [Reusable post verifier](verify_post.py) · [tested Python dependencies](requirements-4k.txt).

**When asked to make a post**, pick a fresh, moving passage and deliver all nine separate PNG links, an ordered ZIP, a preview, the combined view and a copy-ready caption together. Include a title, POV hook, swipe invitation, verified verse with reference and five distinct hashtags. A request for one correction or just the hashtags keeps that narrower scope.

- [Lessons from the Good Shepherd and final checks](WORKFLOW_4K.md#8-good-shepherd-review-and-final-delivery) cover distorted animals, failed links and stale ZIPs.
- [Delivery check](check_delivery.py) compares each final standalone image against its archived copy. Run [the tests](test_check_delivery.py) with `python3 -m unittest -v test_check_delivery` in this directory.

**Current default:** one realistic biblical scene, viewer stationary at eye level; eight distinct adjacent portrait images, 45° intended directions, plus a ninth **byte-identical** repeat of image 01; all 2160×3840 RGB lossless PNGs. No repeated middle scenes or exported overlap. Establish actual surrounding geometry (especially rear view) first; generate one continuous artwork, preserve its edges, restore believable photorealistic detail, verify and deliver the full ordered set/ZIP. A wide frontal scene merely looped does not satisfy the user. Caption: one relevant KJV verse, concise POV/swipe hook, **five hashtags** by default. Keep the production website/main untouched.

The Moses archive includes the actual 3D layout, photographic source halves, detail references, safe registration and export scripts, and verified full-quality final images. A fresh archive-only processing run reproduced all nine original PNGs byte-for-byte ([audit](archive/moses-red-sea-4k/audit/reproduction_verification.json)). Image 08 is stored as a lossless pixel-identical direct PNG plus the two exact original byte-stream parts; `pack_verified.py` reconstructs and validates every original PNG and the ordered ZIP. UHD pixel dimensions are verified; the artwork is AI-reconstructed from lower-native-resolution source images and is not a rigorously calibrated spherical photograph.

## Earlier archives (historical, not current defaults)

[Foot-washing AI handoff](archive/foot-washing/HANDOFF.md) · [Full-resolution visual reference/import status](archive/foot-washing/VISUAL_REFERENCE.md) · [Exact asset manifest](archive/foot-washing/manifest.json). That earlier scene used five non-overlapping unique images plus a closing copy at 1080×1920. Its older overlap/perspective experiments are preserved below for history, not the latest 4K format.

---

# Panorama Studio — historical experiments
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

## Legacy six-image manual-swipe standard (historical; no longer the default)
Default: five unique views at 0, 72, 144, 216 and 288 degrees, followed by a byte-identical copy of the first at 360 degrees. Six full-screen portrait slides, five swipes. A nominal 90-degree horizontal field of view provides 18 degrees of overlap. Increase the count only when framing or visual continuity requires it. Four unique views can be used only with a wider field of view and visual approval. All unique-direction JPEG hashes must differ; otherwise export is rejected. The preview stops at the final slide to mimic a manual carousel. Hashes verify exact duplicates, not perceptual similarity, which still requires review.

## Legacy pixel-matched overlap experiment (not the current export standard)
Run `python panorama-studio/continuous.py scene.png --output output-continuous` on a seam-reviewed 2:1 panorama. It renders one cylindrical strip and slices 1080×1920 lossless PNGs with exactly 216 shared columns between consecutive slides, including the closing transition. Five unique directions and a sixth identical closing slide. The exporter rejects duplicate unique directions and mismatched shared regions. Local test on the biblical scene passed all five pixel-overlap checks. The source image remains 1774×887; exact overlap does not guarantee original scene fidelity, perfect geometry, or identical display after TikTok processing. The earlier perspective renderer remains available for comparison.

## Legacy six-image edge-to-edge HD enhancement (historical)
The five unique PNG slides must form one non-overlapping horizontal strip, with the sixth an exact closing copy. This supersedes overlap mode for the approved artwork. Run `python panorama-studio/enhance.py approved-six-slides.zip --output panorama-hd`. The enhancer joins the five approved slides, performs uniform vibrance and luminance detail grading, then slices at the original coordinates. No individual image generation, geometric transformation or new objects. It preserves the original wrap edge rather than amplifying its discontinuity. It rejects invalid dimensions, duplicate directions, failed reconstruction and nonmatching closing bytes. The local edition also generates an offline preview and a before/after comparison. Local export audit: six 1080×1920 lossless PNGs, five unique, closing PNG byte-identical, ZIP integrity and manifest hashes checked. The source resolution and original wrap geometry still limit photorealism; numerical checks cannot certify artistic perfection.

