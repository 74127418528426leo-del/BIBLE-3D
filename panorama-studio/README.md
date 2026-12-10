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
