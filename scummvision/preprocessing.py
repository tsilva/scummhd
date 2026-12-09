"""Deterministic, reviewed capture profiles; never trim by scene brightness."""

from pathlib import Path
import shutil

from PIL import Image

from .cli import digest


def game_view_profile(row):
    sources = {source["source_type"] for source in row["provenance"]}
    size = row["width"], row["height"]
    if size == (960, 720) and row["mime_type"] == "image/jpeg" and sources == {"agentscumm_run"}:
        # Reviewed on the 159-frame Queen collection. This is a capture-layout
        # profile, not a claim that the game rendered at native 653x490.
        return (153, 115, 806, 605), "queen-scummweb-960x720-viewport-v1"
    if size == (640, 480) and row["mime_type"] == "image/png" and sources == {"scummweb_catalog"}:
        return (0, 0, 640, 480), "queen-catalog-already-game-only-v1"
    raise ValueError("No reviewed game-view crop profile for this capture; source remains untouched")


def export_game_view(source: Path, row, destination: Path, profile):
    box, method = profile
    if digest(source.read_bytes()) != row["sha256"]:
        raise ValueError("Crop source checksum mismatch")
    with Image.open(source) as original:
        if original.size != (row["width"], row["height"]):
            raise ValueError("Crop source dimensions mismatch")
        applied = box != (0, 0, *original.size)
        if applied:
            crop = original.convert("RGB").crop(box)
            # Discard source metadata and encode the decoded crop losslessly.
            Image.frombytes("RGB", crop.size, crop.tobytes()).save(destination, "PNG", optimize=True)
            with Image.open(destination) as encoded:
                if encoded.convert("RGB").tobytes() != crop.tobytes():
                    raise ValueError("Crop pixels changed during lossless encoding")
        else:
            shutil.copyfile(source, destination)
    destination.chmod(0o600)
    return {"sha256": digest(destination.read_bytes()),
            "width": box[2] - box[0], "height": box[3] - box[1],
            "source_sha256": row["sha256"],
            "source_width": row["width"], "source_height": row["height"],
            "crop_box": list(box), "crop_applied": applied, "crop_method": method,
            "image_kind": "cropped_original_capture" if applied else "original_capture"}
