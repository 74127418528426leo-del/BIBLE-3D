# Full-resolution visual reference

**Do not use visual-reference.svg as image-generation or visual-quality input.** It contains only a 180 × 134 thumbnail composite. The user explicitly reported that it is far too blurry.

The actual source and final reconstructed files have been recovered and checked. These PNG files are prepared for import to this directory; they are **not yet in GitHub** because the connector has no binary file transfer from the current runtime.

| Expected filename | Pixel dimensions | SHA-256 |
|---|---:|---|
| original-reference.png | 1671 × 941 | `c5cef3bb27363a4b2e920217e62d56c5ef270988bf94476910efc01b5b4ed430` |
| reconstructed-slide-01.png | 1080 × 1920 | `aad8ba1afc0a35277aca7a2a76bdec184da90069677c7b8446478e821d248ade` |
| reconstructed-panorama.png | 5400 × 1920 | `30c4123197b19c0a951d1f6437c954f71684e9b7a25663959be1837f7ecfb05a` |

The original is byte-for-byte the original uploaded IMG_2166.png. The slide is byte-for-byte 01.png from the latest reconstructed package. The joined panorama is a lossless pixel assembly of slides 01–05 in order (no overlapping sections, no resampling, no gaps). Slide 06 is an exact copy of slide 01 and is intentionally excluded from the wide master. The six-slide package passed ZIP CRC, 1080×1920 dimensions, five unique PNG SHA-256 hashes, and exact closing equality.

## Import

[Upload the three PNG files to this exact directory on the panorama-studio branch](https://github.com/74127418528426leo-del/BIBLE-3D/upload/panorama-studio/panorama-studio/archive/foot-washing).

After uploading, open original-reference.png or reconstructed-slide-01.png individually and select the raw/download view for native pixels. For reviewing seams, open reconstructed-panorama.png at 100% zoom. Once present, the relative paths are [original](original-reference.png), [slide 01](reconstructed-slide-01.png) and [joined panorama](reconstructed-panorama.png). Do not assume the links work until the files have been uploaded and verified.

These files preserve the actual artwork; no new AI generation or image enhancement was performed in this archive correction. Native resolution does not guarantee perfect realism: the reconstructed detail and closing seam still require visual review. Preserve the original unmodified and do not claim the 180 × 134 thumbnail is an HD asset.
