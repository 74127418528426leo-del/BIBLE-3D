# Moses parting the Red Sea — Experience the Bible in 360°

**Exodus 14:21–22 (KJV) · December 11, 2026 · 4K portrait carousel**

This is the latest reference project for future Bible posts. Read the [full AI handoff](HANDOFF.md), [reusable production workflow](../../WORKFLOW_4K.md), [exact prompts](PROMPTS.md), and [caption](CAPTION.md).

## Actual 4K images in swipe order

[01](images/01.png) · [02](images/02.png) · [03](images/03.png) · [04](images/04.png) · [05](images/05.png) · [06](images/06.png) · [07](images/07.png) · [08](images/08.png) · [09](images/09.png)

All are lossless RGB PNGs at 2160×3840. **Open raw/download for full-resolution detail.** The eighth direct PNG is losslessly recompressed with identical RGB pixels; exact original bytes are retained in two parts and restored by `pack_verified.py`. The ninth image is an exact copy of 01.

[View the complete sweep preview](images/preview.jpg) (overview only) · [Final close-detail review](audit/100percent_detail_review.jpg) · [All eight joins](audit/all_eight_joins.jpg).

## Recover the exact output

If you have the archive directory locally:

```sh
python3 pack_verified.py --verify-only
python3 pack_verified.py --zip Moses_Red_Sea_360_4K_9_Images.zip
```

The original ZIP is too large for a regular single GitHub file; this recreates a ZIP containing the exact nine original image byte streams. A fresh rebuild from the archived sources matched all nine original PNG hashes exactly. The full-resolution source photos, eight native detail references, extra close-up patches, Blender guide, code and audits are also included. See [manifest.json](manifest.json) and [HANDOFF.md](HANDOFF.md). The final artwork is an AI-reconstructed 360-style panorama, not a calibrated spherical photograph or a native camera-captured 4K image.
