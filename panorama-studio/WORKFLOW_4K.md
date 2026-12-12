# Experience the Bible in 360° — production workflow

## 1. Contract for a new post

The Moses/Red Sea project established the format on December 11, 2026. The Good Shepherd review added the complete first delivery and animal checks on December 12. The earlier six-slide experiment felt like only about 200° to the user. More crops of the same incomplete scene do not supply the missing physical directions.

- One continuous biblical event, seen through the eyes of a person actually standing there.
- **Nine 9:16 PNGs at 2160 × 3840**: 01–08 are distinct adjacent directions (intended centers 0°, 45°, 90°, 135°, 180°, 225°, 270°, 315°); 09 is an exact byte-for-byte copy of 01.
- No overlap between final slide regions; colors, objects, shadows, water, geography and people continue across neighboring edges and the wrap. No repeated middle scenes, no numbers, borders, captions or watermarks in the images.
- Visually lifelike historical clothing, architecture/ground/vegetation, age, anatomy, expressive natural faces, realistic scale, natural vivid color, dramatic but plausible lighting; not CGI/plastic/fake or excessive HDR.
- Produce a real downloadable ordered ZIP, all individual PNGs, and a preview. Do not stop after producing the master. Provide a concise verification and disclose limitations.
- Use the user's preferred KJV text (KJV 1611 tradition) for biblical context/caption; use a different translation or language only if requested. Interpret artistic details as illustrative, not verified ancient photographs.

The short name for the series is **Experience the Bible in 360°**. See the [reference project](archive/moses-red-sea-4k/HANDOFF.md).

## 2. Plan the space before the art

1. Select the specific biblical event and passage; identify the actual instant and period-appropriate details. Avoid unrelated events, modern props, duplicate principal characters, or invented claims of historical certainty.
2. Design a coherent top-down arrangement: fixed point of view, actual forward and backward paths, facing direction of figures, side structures, light direction, and landmarks. Set an eye-height camera (about 1.64 m for the Moses example; adapt if the scene requires another viewer height). No camera translation or orbiting the subject.
3. Use Blender or an equivalent physically consistent 3D layout as a composition guide. For each yaw, render from the *same* camera origin. For Moses, figures ahead walked away (+Y) and figures behind were approaching, so the 180° rear image showed faces. Side views looked into the water walls. The distant sunrise appeared only forward. This resolved the flat-front panorama problem.
4. Make a full spherical/cylindrical guide with eight 45° sectors, and inspect the complete orientation/contact sheet. The guide is intentionally coarse and **not** the final aesthetic. A 2:1 equirectangular aspect or a 4.5:1 strip alone proves nothing about scene geometry.

The archived Blender layout and script are in the [Moses source project](archive/moses-red-sea-4k/work_moses_4k/guide/). Use them as a workflow example, not as a geometry template for unrelated Bible stories.

## 3. Create continuous photorealistic base artwork

The successful workaround for image generators that cannot produce a native 17,280×3,840 strip is to use two **overlapping** 225° photographic source strips, each five portrait-sector widths (approximately 45:16):

- Forward source sector order: [270°, 315°, 0°, 45°, 90°].
- Rear source order: [90°, 135°, 180°, 225°, 270°].
- Generate the forward source from the 3D composition guide plus an exact high-resolution style reference. Treat geometry as locked; translate coarse geometry into believable photography.
- For the rear source, insert the actual outer 90° and 270° overlap regions from the forward photo at the corresponding extreme ends of the rear 3D guide. Ask the image generator to photographically fill the central three sectors *while preserving the real-art anchors*. Rear orientation must reverse the world convincingly; never reuse a second Moses or a second sunrise.
- Join the two halves in their shared side sectors using controlled, low-texture transitions. Preserve the figures once, avoid ghosting/duplication, inspect the join. Choose seam positions appropriate to the new scene; do not blindly copy Moses's numeric seam fractions.
- Assemble one cyclic base (8 × 1080 × 1920 = 8640×1920 at the processing resolution) with contiguous non-overlapping final sector boundaries. The eight export directions are subsets of that one master. No independent final scenes.

Use image generation for real photographic artwork, not procedural filters that imitate photography. The exact [generation prompts](archive/moses-red-sea-4k/PROMPTS.md) and [full source inputs](archive/moses-red-sea-4k/work_moses_4k/) are archived. Do not use a small embedded preview as your HD source.

## 4. Reconstruct real fine detail; maintain geometry

A wide AI-generated source often has far fewer native pixels than the UHD delivery. Simple resize/sharpening alone does not satisfy the user.

- Generate a high-detail portrait reconstruction for **each locked base crop**, using that crop as the image edit/reference. Do not reframe or alter people, props, proportions, light, edges or camera. This is detail synthesis for a *single master*, not independent final frames.
- If necessary, generate extra near-native cropped detail patches for key faces, hands, hair, fabric and materials (Moses used two close-up patches).
- Register references back to the original crop and apply correction with smooth local detail blending and coherent grading. Sample the native reference directly into UHD to avoid needless repeated resampling.
- Preserve at least 27 original edge columns on either side of the 2160-pixel UHD sector (or an equivalent verified edge lock). Wrap-aware upsample the base as one strip, then crop; do not independently resize at the joins.
- **IMPORTANT:** aggressive optical flow can warp fabric or create fake swirls. The final Moses code applies smoothed, capped flow (9 px Gaussian working smoothing, 16 px magnitude cap, max field gradient norm 0.16) and visually reviews the result. Do not blindly reuse the earlier unconstrained warp. Prefer less deformation when the references already align. Recheck after every refinement.
- Preserve natural texture. Do not confuse random grain/sharpening with genuine detail. Disclose that the final 4K files are AI-reconstructed/resampled when the native generation resolution is lower.

## 5. Export and inspect

1. Build the final unwrapped strip at 17,280 × 3,840. Slice exact adjacent 2160-wide columns into 01.png ... 08.png.
2. **Copy 01.png's exact bytes** to 09.png *after* all edits. Do not regenerate 09.
3. Inspect the full loop contact sheet and all eight neighboring boundaries including 08→09. Check that facing directions, geography and light actually reverse/circle as expected. Zoom into all visible faces, eyes, hands, limbs, cloth, hair and water; fix warped textures and incorrect anatomy. Hash checks alone do not certify artistic or spherical perfection.
4. Run the reusable verifier:

```sh
python3 panorama-studio/verify_post.py path/to/numbered-pngs \
  --zip Moses_Red_Sea_360_4K_9_Images.zip \
  --preview panorama-preview.jpg --report audit.json
```

Install `requirements-4k.txt` if needed. The verifier checks PNG dimensions and mode, unique image bytes AND pixel hashes, exact first/last bytes, seam statistics, and ZIP bytes/CRC. Optionally pass `--master path/to/base.npy` for edge-lock checks. It cannot replace visual QA.

For another scene, use a fresh archive and filenames. Record original native sizes, per-image SHA-256, closing equality, adjacent boundary comparisons, visually reviewed issues/fixes, and exact output paths. Reject visible joins, repeated scenery, lost rear direction, warped anatomy and fake-looking material.

## 6. Caption and delivery

Include a title and one ready-to-paste caption with every new post, without waiting for a reminder. Respect a narrower or different brief.

- POV hook placing the reader in the moment.
- Short invitation to swipe / experience the 360° scene.
- One relevant verse or excerpt from KJV with reference.
- **Five distinct hashtags** relevant to the scene by default. Verify the quotation and reference in the chosen translation. Keep creative lines outside quotation marks.

Moses example: [CAPTION.md](archive/moses-red-sea-4k/CAPTION.md). Upload images 01 through 09 in that order to TikTok photo mode; do not add text on the images themselves. Creation/preview/export is not the same as posting publicly.

Deliver the actual lossless images plus a ZIP and preview. When authorized to archive on GitHub, preserve high-resolution source art, any geometry guide, prompts, reproducible assembly scripts, and audit in the scene archive on `panorama-studio`. Verify the remote Git tree and exact blob hashes after committing. Keep old archives and the production branch untouched. If a transfer limit forces lossless re-encoding, verify pixel equality and preserve exact original bytes separately; describe it truthfully.

## 7. What not to repeat

- 24 regenerated angles, or overlap in final TikTok slides (older rejected experiments).
- A front-facing panorama with no convincing rear direction, regardless of number of slices.
- Only a wide master, thumbnail or blurry upscaled product instead of the requested slides.
- Regenerating unrelated individual slides, moving the camera around people, or duplicating scenery mid-loop.
- Declaring mathematically correct 360° photography from aspect ratio, perfect artistic realism from pixel checks, or native 4K detail from export dimensions.

The 2026-12-11 case is an artistic 360-style composite constrained by an actual fixed-camera 3D guide, not a rigorously calibrated spherical photograph. It is a practical reference for the user's desired experience.

## 8. Good Shepherd review and final delivery

### Review at the size people will zoom to

In Luke 15:5 a grazing sheep in 06 had a head at both ends. Two smaller sheep had implausible legs. The lamb on the shepherd's shoulders needed its own limb check. The foreground animal crossing 05–06 was valid. A thumbnail and seam statistics missed the defects.

1. Inventory visible people and animals in each of 01–08. Inspect foreground, middle distance, background and all eight joined borders at full resolution after the last detail pass. Mark actual occlusions and track subjects across cuts. Record a brief finding for each panel, even after fixing the central subject.
2. For a sheep, trace a single head, neck, torso and rump. Trace four plausible legs to hooves, grass or a clear occlusion. Inspect carried animals separately. Look for a second head, merged neighbors, branching limbs and floating hooves. Apply species-appropriate anatomy to other animals.
3. Trace human shoulders, elbows, wrists, grips, hips, knees, feet and weight. Check gaze and gestures against the event location. Check individual identities against the approved references. Follow the entire silhouette of any figure split across an edge.
4. Fix confirmed defects locally in the latest full-size master. Use a screenshot only to locate them. Inspect the corrected crop, both neighbors and the complete loop again. Preserve previously accepted faces, edges and unaffected files. Recopy 01 to 09 if 01 changes. Rebuild all derived previews, combined view and archive from this same revision.

### Check the precise files being handed over

For a default English or Spanish post, after packaging with verify_post.py, run the following from the repository root using the real output paths. Python 3.11+ with Pillow and NumPy is required.

```sh
python3 panorama-studio/check_delivery.py final/images final/post.zip final/preview.jpg final/caption.txt > delivery.json
```

This reopens the final nine PNGs, checks their dimensions, uniqueness and exact closing copy, decodes the preview, checks caption structure, then reads each existing ZIP member in order and verifies CRC and SHA-256 against the loose file. The verifier checks file integrity. A human or visual model must separately check verse accuracy, preview contents, meaningful visual differences, anatomy, seams and download destinations. Adjust for explicit custom formats.

**One answer for a new post** — include the title, complete copyable caption, all nine individual links in order, matching ZIP, preview and combined view. State the 4K export dimensions and any reconstruction limits briefly. No separate requests for the verse or hashtags should be necessary.

Recheck every target in the current session, especially files 05 through 09. Prefer durable storage when available. If a transfer fails, recover the latest verified files, provide fresh working links and a tested backup, and state any temporary storage limit. Never offer an outdated bundle after a fix. Keep public posting separate from creation.
