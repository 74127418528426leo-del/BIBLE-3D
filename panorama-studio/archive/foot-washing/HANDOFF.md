# Final project — AI handoff (2026-12-10)

This is the durable record of the user's approved workflow and latest foot-washing output. Read this before changing images. Repository branch: panorama-studio. Production main is not modified.

## Saved final answer (project summary)

Yes — at the end of the day, the **final project** is this:

## Final project
A **TikTok 360-style swipe post** of a **biblical foot-washing scene** where:

- the viewer feels like they are **standing in one place**
- each image is a **full TikTok slide**
- swiping right-to-left feels like **turning around in the same environment**
- the scene is **vivid, realistic, and HD**
- the sequence is built with **common-sense continuity**

## Final format
### Image sequence
- **6 total slides**
- **5 unique slides**
- **1 last slide identical to the first**
- so the viewer only needs **5 swipes** to feel the full 360 experience

### Dimensions
- **1080 × 1920**
- vertical
- ready for TikTok photo carousel

### Continuity rule
- every slide must **begin where the previous one ends**
- no random jumps
- no repeated middle slides
- only **slide 1 and slide 6** may match

## Final scene
A **biblical coastal garden / seaside scene** with:

- Jesus-like man seated under the tree
- woman washing His feet
- basin with water
- sheep nearby
- rocks, flowers, grass
- Mediterranean-style coastline
- inland path and trees
- vivid sky and realistic lighting

## Final visual goal
Not just “big images,” but:

- **photorealistic detail**
- more vivid colors
- more alive and natural lighting
- clearer face, hair, beard, clothing, plants, rocks, and water
- preserved slide-to-slide continuity

## Final caption / verse choice
### Best choice:
**Use only one verse**

**Luke 7:47 (KJV)**  
> “Her sins, which are many, are forgiven; for she loved much.”

Why this one:
- shorter
- stronger emotionally
- better for TikTok
- lets the images tell the story

## Final deliverables
You now have:

- the **TikTok slide sequence**
- the **HD-enhanced version**
- the **reconstructed more detailed version**
- the **GitHub panorama project/tool**
- the **workflow** for making more posts like this in the future

## Final GitHub-side project idea
A separate reusable tool/workflow that:

1. creates or accepts a panoramic biblical scene
2. slices it into TikTok-ready 360 swipe slides
3. enforces:
   - 5 unique + 1 closing repeat
   - continuity
   - fixed viewer position
   - TikTok dimensions
4. optionally enhances:
   - color
   - realism
   - detail

## In one sentence
The final project is:

**a 6-slide TikTok 360 biblical swipe experience of the foot-washing scene, in vertical HD, with 5 unique connected views, the last slide repeating the first, and Luke 7:47 as the final verse choice.**

---

## Engineering handoff — instructions for the next AI

The user wants a first-person turn of the ENVIRONMENT, not a camera orbit around the two people. This is a manually swiped photo carousel, NOT an autoplay slideshow or a video. Minimize swipes; five unique full-screen slides plus a closing copy is the current standard. The five unique images must form ONE non-overlapping panorama when placed side by side. The right edge of each must continue naturally into the left edge of the next, including the last-to-first join. Do not repeat part of a sheep, tree, rock or other object just to manufacture overlap. No captions, text, dividers, arrows, numbering or angle labels on the photos themselves.

### What was attempted, and what to reuse
1. Independent 24-angle generated frames and storyboards: rejected because they changed subjects, repeated scenery and did not follow a fixed viewpoint. Too many swipes.
2. Perspective renderer (studio.py): works mathematically, but its wide lens changed geometry at the borders. Experimental, not the approved workflow.
3. Cylindrical renderer (continuous.py): fixed projection and exact 216-column overlaps. Still rejected by the user as a visual standard because they want NO repeated scenery at borders. Exact overlap is not the right metric for this project.
4. Approved edge-to-edge artwork: generated one ultra-wide scene, then assembled five adjacent non-overlapping 1080x1920 PNGs and one exact closing copy. User called this spectacular. This is the geometry reference. Preserve it. The source was only 2103x748, with a residual wrap blend; not genuine high-native-resolution photography.
5. HD enhancement (enhance.py): concatenate the approved five images, grade color and luminance uniformly, sharpen across the full strip, split on original pixel coordinates, append exact copy. This preserves geometry but cannot recover missing native details. User showed a blurry close-up of the man's face (IMG_2180.jpeg); simple sharpening was insufficient.
6. AI reconstruction (reconstruct.py): separately generated high-detail portrait references, registered against the approved base with optical flow, blended interiors while keeping seven original edge columns on each side, then copied first PNG exactly for closing. This was the latest delivered version. Higher-detail interiors are generated, not recovered historical or photographic ground truth. Local scenery or anatomy can shift despite edge protection. Original wrap seam remains imperfect. Inspect the joined result and zoomed-in details before any claim of perfection.

### Rules and quality gates
- Five unique views, six images in order 01.png–06.png, 1080x1920 RGB PNG; SHA-256 of 01 and 06 must match, and the hashes of 01–05 must all differ.
- Assemble a joined image of 01–05, 5400x1920. Visually inspect every join and closing seam at full scale. Continuous branches, horizons, coastline, fabric, shadows, light direction, anatomy and object positions are more important than numeric seam scores.
- Grade and upscale consistently. Do not blindly regenerate separate frames. Use high-resolution source art, constrained inpainting/detail synthesis or registered references if needed, preserving scene layout. Never claim ordinary resizing creates real native detail. The user's goal is sharp face, hair, beard, linen, water and foliage even when zoomed in.
- Keep originals immutable; save a versioned candidate, compare against the approved baseline, reject discontinuities and retain an audit. Original reference is the user's provided IMG_2166.png. See VISUAL_REFERENCE.md for the exact native-resolution references and hashes. The embedded visual-reference.svg is a 180×134 thumbnail only, explicitly rejected by the user for blur; never use it as a master. Asset manifest records the exact files, not substitutes.
- Use only the existing project branch; don't change production website without instruction. All source artwork is illustrative, not a claim that the biblical event literally took place outdoors by the sea.

### Asset status and recovery
This handoff, visual-reference.svg (small embedded JPEG of the original and latest panorama), manifest.json, and renderer/enhancer/reconstruction code are in GitHub. Full-resolution binaries were available in the chat runtime and verified, but were not uploaded to GitHub: the available connector requires literal base64 for binary blobs and the isolated container cannot reach GitHub directly. Do not claim those binaries are already in the repository. The accompanying downloadable handoff ZIP contains the exact files, plus previews and high-detail reference images. Extract into this archive folder on this branch to complete the archive, keeping the paths in manifest.json. Original conversation attachment IDs are provided as recovery hints, not guaranteed permanent links. Verify SHA-256 before processing. Never substitute the preview thumbnails for the HD assets.

### Latest verification (2026-12-10)
All three exported ZIPs (approved edge-to-edge, HD graded, reconstructed) reopened successfully, passed ZIP CRC, contained six 1080x1920 PNGs, had five unique first-direction files, and had byte-identical first and last PNGs. This is a verified file integrity result, not a guarantee of perfect 360 geometry or artistic quality.
