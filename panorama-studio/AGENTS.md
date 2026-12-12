# Panorama Studio — instructions for future AI assistants

Applies to this directory on the `panorama-studio` branch of `74127418528426leo-del/BIBLE-3D`.

In the Bible/TikTok series, “make a post”, “make another post” or “hazme otro post” means complete the entire post in the first answer. Choose a fresh passage and scene unless specified. Honor explicit overrides and narrow requests such as a single repair. Read in order:

1. [README.md](README.md) — current production standard and archive index.
2. [WORKFLOW_4K.md](WORKFLOW_4K.md) — complete reusable scene workflow and mandatory quality gates.
3. [Moses 4K HANDOFF.md](archive/moses-red-sea-4k/HANDOFF.md) and [PROMPTS.md](archive/moses-red-sea-4k/PROMPTS.md) — most recent reference project, exact source structure, and generation prompts.
4. Inspect the actual 4K files in [images/](archive/moses-red-sea-4k/images/). Use raw/download/full-size view, not a browser thumbnail or the low-resolution preview strip.

**Default user deliverable:** one photorealistic, vivid, historically plausible, first-person Bible scene; eight distinct, connected, non-overlapping vertical 2160×3840 RGB PNGs at intended 45° turns; a ninth byte-identical copy of 01; ordered ZIP, visual preview and verification. Do not stop at a wide master image or at a proposed plan when the user requests a post. Deliver all nine images.

**The key quality gate:** show genuinely different front, side and rear directions from a single stationary eye-level viewpoint. A visually wide ~200° image sliced into more frames is not acceptable. Construct full surrounding geometry before generating the photographic art. Never generate unrelated final slides independently. Working overlap is allowed to build a continuous master; exported slices must not overlap.

Respect the user's preferences: realistic proportions and anatomy, sharp detail even on zoom, natural rich color, no fake CGI look, no labels/text/borders in images, and no duplicate middle views. Inspect the seams and important faces, hands, fabric and water at high magnification. Do not claim native 4K or rigorously calibrated spherical art when only UHD export dimensions and approximate photo reconstruction are verified.

**First delivery** includes a title, ready-to-paste POV hook, swipe invitation, one verified KJV quotation with reference, and **five distinct relevant hashtags**. Give nine separate numbered PNG links in order, matching ZIP, preview and combined view in that answer. Run [the delivery check](check_delivery.py) on the final revision. Verify each download destination, including 05–09. Only publish with permission.

**Inspect every subject at full size**, including small and partial animals. Trace one head through the body to the rump, account for each leg, and check neighbors for fused anatomy. Review the [Good Shepherd example and delivery procedure](WORKFLOW_4K.md#8-good-shepherd-review-and-final-delivery) after detail restoration. A valid ZIP can still contain bad anatomy.

Keep prior scene archives immutable. Put new scene assets, source prompts, scripts and audit under a new archive directory. Update the read-first index on the existing `panorama-studio` branch; **never modify production main or the public website** unless explicitly requested. Do not substitute thumbnails for full-resolution artwork.

Older 5+1 / 1080×1920 examples are historical, not the default for new posts. If the user explicitly chooses a different count or size, honor that instead.
