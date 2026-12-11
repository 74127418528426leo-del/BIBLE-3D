# Moses parting the Red Sea — 4K 360° AI handoff

**Date:** December 11, 2026  
**Repository:** `74127418528426leo-del/BIBLE-3D`, branch `panorama-studio`  
**Bible scene:** Exodus 14:21–22 (KJV). One dramatic early-dawn moment, fixed first-person viewer among the Israelites.

## Read first

The user corrected two earlier attempts: first the master alone omitted the requested six-image sequence; later the six connected views still looked like roughly 200°, not a real full turning experience. The user accepted the recommendation to upgrade to **eight distinct 45° directions plus a closing copy** and explicitly asked for extremely realistic 4K HD imagery that did not look fake. The final reference project therefore replaces the old 5+1 default for future posts. The user then asked to preserve this project so future AI can execute the whole workflow without relearning it from the chat.

Read [the reusable workflow](../../WORKFLOW_4K.md), [the generation prompts](PROMPTS.md), and [the final caption](CAPTION.md). Do not use the old foot-washing archive as the default slide-count or resolution standard.

## Final deliverables — full-resolution originals

| Swipe order | Intended yaw | View |
|---|---:|---|
| [01.png](images/01.png) | 0° | Moses ahead with a raised staff, facing the opened corridor |
| [02.png](images/02.png) | 45° | Forward right, sea wall and travelers walking away |
| [03.png](images/03.png) | 90° | Right side wall and traveler carrying a rolled mat |
| [04.png](images/04.png) | 135° | Rear right, travelers approaching |
| [05.png](images/05.png) | 180° | Directly behind, mother and child approaching, desert mountains |
| [06.png](images/06.png) | 225° | Rear left, approaching families |
| [07.png](images/07.png) | 270° | Left-side water wall, basket carrier |
| [08.png](images/08.png) | 315° | Return toward Moses |
| [09.png](images/09.png) | 360° | Byte-for-byte copy of 01 |

All nine are **2160 × 3840 RGB PNGs**. Open raw/download or view at full size. [Preview strip](images/preview.jpg) is only an overview, **not** an HD master. [Audit: joins](audit/all_eight_joins.jpg) and [zoom detail review](audit/100percent_detail_review.jpg) are inspection montages, not slides.

**Storage detail:** direct 01–07 and 09 are exact delivered PNG bytes. Direct 08 is a losslessly recompressed PNG; all 8,294,400 RGB pixels match the original exactly. Its original 12,947,278 bytes are preserved verbatim in [part 01](originals/08.png.part01) and [part 02](originals/08.png.part02). The verified original can be restored by ordered concatenation, and `pack_verified.py` checks both the original SHA-256 and pixel equality. This is a transport-size workaround, not a change to the art. The original ZIP exceeded the single-file size limit of GitHub (106,565,910 bytes); the individual full-resolution images and original byte parts are archived. The original ZIP also exists in the user's saved files under the exact name `Moses_Red_Sea_360_4K_9_Images.zip`. The script below can build a new ZIP containing the exact nine original PNG byte streams from the repository; ZIP container metadata/hash may differ.

```sh
# From this archive directory, verify everything and create the nine-image package:
python3 pack_verified.py --verify-only
python3 pack_verified.py --zip Moses_Red_Sea_360_4K_9_Images.zip
```

See [manifest.json](manifest.json) for committed and original file hashes, sizes, pixel dimensions, and the packaging exception. The authoritative final output report is [audit/export_report.json](audit/export_report.json).

## Why the full-circle illusion improved

The viewer was fixed at (0, 0, 1.64 m) in a 3D guide. Forward = +Y, rear = −Y: the corridor and the people walking toward the opening were placed in one shared spatial layout. The earlier wide frontage did not depict a convincing rear view. The latest 3D layout explicitly places different people behind the viewer with fronts/faces visible, and sea wall sides at ±90°. The far sun is forward only, mountains at the rear. 

The actual spherical 3D guide (not the final photographic image) is [fixed_eye_sphere.png](work_moses_4k/guide/fixed_eye_sphere.png), with [orientation review](work_moses_4k/guide/orientation_review.jpg). The original editable [Blender layout](work_moses_4k/guide/spatial_layout.blend) and builder/projection scripts are included. Its 225° source guides have the common side regions at 90° and 270°.

## Exact production path

1. Build a fixed eye-height 3D guide; render a 3072×1536 sphere and project to a continuous 360° cylindrical guide. The archived .blend was saved before a denoiser issue; the corrected builder uses Blender 4.3.2 CPU at 8 samples, denoise disabled. To rerender the archived layout without changing it:
   ```sh
   blender -b work_moses_4k/guide/spatial_layout.blend -t 8 --python-expr "import bpy, os; s=bpy.context.scene; s.cycles.use_denoising=False; s.cycles.samples=8; s.render.resolution_x=3072; s.render.resolution_y=1536; s.render.filepath=os.path.abspath('work_moses_4k/guide/fixed_eye_sphere.png'); bpy.ops.render.render(write_still=True)"
   ```
   Run from a **working copy** if you rerender; the original guide outputs are already included.
2. Generate the forward 225° photo from the guide and [previous full-resolution style reference](references/previous_style_reference.png). Native generated [front_photo.png](work_moses_4k/base/front_photo.png) is 2103×748.
3. Use the front photo's actual side crops as the outer anchors of the rear template; generate the [rear_photo.png](work_moses_4k/base/rear_photo.png), native 2103×748. The exact [rear edit input](work_moses_4k/base/rear_template_preview.jpg) and [front photographic input](work_moses_4k/base/front_photo_preview.jpg) are archived.
4. Run [assemble.py](work_moses_4k/base/assemble.py): merge the overlapping side sectors at position-specific seam fractions (90° transition .69–.96; 270° transition .03–.30), keeping front/rear boundaries locked and preserving people once. This makes the 8640×1920 base strip with eight contiguous 1080×1920 crops.
5. Generate the [eight detail references](work_moses_4k/refs/) from those locked crops (native 941×1672 each); preserve composition and only reconstruct photographic details. Generate extra patches for 01 and 05 (native 1308×1202 and 1532×1027), using [patch boxes](work_moses_4k/refs/patches.json) and exact earlier patch input images.
6. [restore_4k.py](work_moses_4k/restore_4k.py) makes a wrap-aware 17280×3840 base and registers detailed references while locking 27 side columns. [patch_detail.py](work_moses_4k/patch_detail.py) adds conservative close-up textures. The first dense-flow run warped the side traveler's robe in 03. The final code was corrected to use smoothed, strongly constrained flow; zoom review then showed natural folds instead of the artificial swirl. Do not revert the final safety clamp.
7. [export.py](work_moses_4k/export.py) exports eight unique PNG regions, copies 01 byte-for-byte for 09, checks sizes, edge locks, SHA and ZIP. Its output audit proves file integrity, not perfect geometric or artistic accuracy.

## Reproduce from the archived sources

The complete image-generation sources, guide and deterministic postprocessing scripts are archived (rather than the hundreds of MB of disposable intermediate output). Reproduction uses Python 3.12.16, numpy 2.3.5, scipy 1.17.0, Pillow 13.0.0, as tested. The final output images above are the immutable visual authority. A fresh isolated run of the archived reproduction script on December 11, 2026 reproduced **all nine delivered PNGs byte-for-byte** (9/9 original SHA-256 values matched). See [reproduction verification](audit/reproduction_verification.json). PNG encoder or dependency version changes can alter hashes, so verify each new run rather than assume.

```sh
cd panorama-studio/archive/moses-red-sea-4k
python3 -m pip install -r ../../requirements-4k.txt
JOBS=1 bash reproduce.sh
```

Allow sufficient memory/disk for the UHD working strip; use one worker on lower-RAM machines. Existing `images/` and `originals/` are never overwritten by the reproduction script. It writes results beneath `work_moses_4k/deliver/`. For exact delivered bytes use `pack_verified.py` instead of regenerating. 

## Latest verification and limits

- Eight distinct directions, nine RGB 2160×3840 PNGs, first and last original file hash identical.
- Eight join mean absolute RGB differences ~1.96–2.33, equal to the common base's boundaries (27 locked columns). This is a boundary consistency metric, not a certificate of seamless physical geometry.
- ZIP CRC and all original PNG SHA-256 hashes passed. The final corrected zoom review and join montage are archived.
- Native source halves were 2103×748, direction references 941×1672, extra close-up patches as noted. UHD export dimensions are real; native-camera 4K detail is **not** claimed. Photographic detail is AI-synthesized, aligned and resampled. Artwork is based on a true 360° fixed-camera spatial guide but is not a calibrated spherical photograph.
- Keep future archives separate on this branch; production website/main must not be changed.
