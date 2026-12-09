"""Prepare a sanitized, original-byte ImageFolder dataset for optional Hub hosting."""

import json
from pathlib import Path
import shutil

from .cli import GAME, atomic_write, digest, read_rows, safe_file, verify, write_json
from .curation import chronology, fingerprint, groups_for
from .preprocessing import export_game_view, game_view_profile


def export_dataset(root: Path, destination: Path, all_frames=False, crop_game_view=False):
    root, destination = root.resolve(), destination.resolve()
    if destination == root or destination.is_relative_to(root / "frames"):
        raise ValueError("Export must not overwrite the source dataset or its images")
    if destination.exists():
        raise ValueError("Export destination already exists; choose a new version directory")
    verify(root)
    rows = read_rows(root)
    mapping = groups_for(root, rows, required=True)
    representatives = set(mapping.values())
    selected = sorted([row for row in rows if all_frames or row["id"] in representatives], key=chronology)
    profiles = [game_view_profile(row) for row in selected] if crop_game_view else [None] * len(selected)
    image_folder = "cropped" if crop_game_view else "images"
    metadata = []
    for row in selected:
        labels = row.get("labels", {})
        review = row.get("label_review", {})
        metadata.append({
            "file_name": Path(row["path"]).name, "frame_id": row["id"],
            "game_id": GAME, "sha256": row["sha256"],
            "width": row["width"], "height": row["height"],
            "has_subtitles": labels.get("has_subtitles"), "is_cutscene": labels.get("is_cutscene"),
            "is_representative": row["id"] in representatives,
            "similarity_group": mapping[row["id"]],
            "reviewer_type": review.get("reviewer_type"),
            "annotation_method": review.get("method"), "annotation_policy": review.get("policy_version"),
        })
    # Validate all selected paths before creating an export. No transcripts,
    # session IDs, action IDs, local source paths or browser records are copied.
    sources = [safe_file(root, row["path"]) for row in selected]
    destination.mkdir(parents=True, mode=0o700)
    try:
        images = destination / image_folder
        images.mkdir(mode=0o700)
        for row, source, item, profile in zip(selected, sources, metadata, profiles):
            if crop_game_view:
                target = images / (source.stem + ".png")
                item["file_name"] = target.name
                item.update(export_game_view(source, row, target, profile))
            else:
                target = images / source.name
                shutil.copyfile(source, target)
                target.chmod(0o600)
                if digest(target.read_bytes()) != row["sha256"]:
                    raise ValueError("Exported image checksum mismatch")
        atomic_write(images / "metadata.jsonl", "".join(json.dumps(row, sort_keys=True) + "\n" for row in metadata))
        subtitle_count = sum(row["has_subtitles"] is True for row in metadata)
        cutscene_count = sum(row["is_cutscene"] is True for row in metadata)
        complete = sum(row["has_subtitles"] is not None and row["is_cutscene"] is not None for row in metadata)
        card = f'''---
language:
- en
pretty_name: ScummHD — Flight of the Amazon Queen
tags:
- image
- scummvm
- scummweb
- game-screenshots
- image-enhancement
size_categories:
- n<1K
configs:
- config_name: default
  data_files:
  - split: data
    path: {image_folder}/**
---

# ScummHD — Flight of the Amazon Queen

Original game captures collected from ScummWEB for visual-enhancement research.
This version contains **{len(selected)} images**, with **{complete} fully labeled**,
**{subtitle_count} showing subtitles**, and **{cutscene_count} showing story/cinematic sequences**.

## Labels

`has_subtitles` means visible spoken dialogue or narrative captions. Verb prompts,
inventory labels, signs, dialogue-choice menus and credits alone do not count.
`is_cutscene` means a scripted story/cinematic sequence, including staged encounter
shots and the ending presentation. Ordinary interactive conversations, object
examination, walking and routine room fades do not count. Unknown values are null.

Labels were reviewed by an AI agent using the original images and, for ambiguous
cases, nearby captures and recorded gameplay context. They are reviewable annotations,
not independently adjudicated ground truth. Similarity-group labels are not propagated
to unreviewed frames.

## Files and use

Images retain their original bytes and SHA-256 hashes. `images/metadata.jsonl`
provides the two labels, dimensions, similarity groups and annotation provenance.
There are no model-generated enhancements, crops, or train/validation/test assignments.
The single `data` split is a collection partition, not a training recommendation.

```python
from datasets import load_dataset
frames = load_dataset("PATH_TO_THIS_EXPORT", token=False)["data"]
```

Replace the local path with the published dataset ID after uploading to the Hub.
Browser scaling, JPEG artifacts, player controls and black borders may be present.
Preprocessing is deferred. Menus and transitions may be present in the non-cutscene
class; this is not a paired super-resolution dataset. Detailed review notes remain
in the local collection and are excluded from the upload bundle.

## Sources and rights

Captures come from an archived AgentSCUMM playthrough of Flight of the Amazon Queen
on ScummWEB and original ScummWEB catalog screenshots. Session IDs, action logs,
conversation text and local paths are excluded. The collector code is at
https://github.com/tsilva/scummhd.

Game artwork retains its respective rights. The collector's MIT license applies
to its tooling, not the game images; no separate image-data license is asserted here.
'''
        if crop_game_view:
            cropped_count = sum(item["crop_applied"] for item in metadata)
            unchanged_count = len(metadata) - cropped_count
            card = card.replace("Original game captures collected", "Game-view crops of original captures collected")
            card = card.replace("Images retain their original bytes and SHA-256 hashes. `images/metadata.jsonl`\nprovides the two labels, dimensions, similarity groups and annotation provenance.\nThere are no model-generated enhancements, crops, or train/validation/test assignments.",
                f"`cropped/metadata.jsonl` provides labels, output dimensions and hashes, similarity\ngroups, annotation provenance, source hashes/dimensions, and crop rectangles.\n{cropped_count} archived browser captures use the reviewed rectangle `[153, 115, 806, 605]`\n(left, top, right, bottom; right/bottom exclusive), producing 653×490 PNGs.\nThe {unchanged_count} 640×480 catalog captures already contain only the game and remain\nbyte-for-byte unchanged. Counts refer to this export.\n\nCropping removes ScummWEB's outer padding and top menu buttons. The game's own\ninventory, verb prompts, dialogue choices, subtitles and intentional black areas\nremain. Fixed capture geometry protects dark scenes and the blank transition;\nthis is not brightness-based trimming or removal of in-game letterboxing.\nCropped PNGs exactly preserve the retained decoded source pixels without\nresizing, repainting or JPEG re-encoding. Existing JPEG artifacts remain.\nThese are processed captures, not native-resolution engine frame dumps.\nThere are no generated enhancements or train/validation/test assignments.")
            card = card.replace("Browser scaling, JPEG artifacts, player controls and black borders may be present.\nPreprocessing is deferred.",
                "Browser scaling and pre-existing JPEG artifacts may remain.")
            card += "\n## Version history\n\nThe original uncropped 159-frame release remains available at Hub revision\n`709fce82e1a11c446385fec17c52ddbafc6f7d1e`. Frame IDs and content labels\nremain unchanged, so existing scene/pilot selections can be joined by frame ID.\n"
        atomic_write(destination / "README.md", card)
        receipt = {"schema_version": 1, "game_id": GAME, "rows": len(metadata),
                   "fully_labeled": complete, "has_subtitles": subtitle_count, "is_cutscene": cutscene_count,
                   "selection": "all_frames" if all_frames else "representatives",
                   "source_inventory_fingerprint": fingerprint(rows),
                   "metadata_sha256": digest((images / "metadata.jsonl").read_bytes()),
                   "preprocessing": "game_view_crop" if crop_game_view else "none",
                   "cropped_frames": sum(row.get("crop_applied", False) for row in metadata),
                   "uploaded": False}
        write_json(destination / "export.json", receipt)
        return {**receipt, "directory": str(destination)}
    except BaseException:
        # This directory was created by this call and contains only its export.
        shutil.rmtree(destination)
        raise
