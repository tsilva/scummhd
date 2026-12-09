# Hugging Face dataset export

Keep collector code on GitHub and use a Hugging Face dataset repository for
versioned images and labels. The Hub supports ImageFolder datasets with JSONL
metadata and a browsable image column. The local review collection remains the
source until a published revision has been verified; exporting does not upload
or remove anything.

## Prepare an export

```sh
uv --config-file uv.toml run --locked python -m scummhd export-hf --output data/huggingface/queen-v1
```

Run `dedupe` first. By default the bundle contains one representative per
similarity group, original image bytes, an `images/metadata.jsonl` file, a dataset
card, and an export receipt. Choose a new version directory each time; existing
exports are not overwritten. Add `--all-frames` to include nonrepresentatives,
whose labels remain unknown unless they were separately reviewed.

Metadata includes frame hashes, dimensions, `has_subtitles`, `is_cutscene`,
`is_representative`, similarity groups, reviewer type, method and policy version.
It excludes local source paths, session/action IDs, transcripts and detailed
review notes. The two content labels are boolean or null. The default export
preserves original bytes. No label propagation, generated targets or automatic
train/validation/test assignment is performed.

### Game-only crops

```sh
uv --config-file uv.toml run --locked python -m scummhd export-hf --crop-game-view --output data/huggingface/queen-cropped-v2
```

This opt-in profile supports the reviewed Queen capture layouts: 960×720
AgentSCUMM JPEGs are cropped to `[153, 115, 806, 605]`, producing 653×490
lossless PNGs; 640×480 catalog PNGs are already game-only and copied unchanged.
Unknown dimensions/source types fail before an export directory is created.
Review a new capture layout before reusing a profile, even when its dimensions match.

The fixed rectangle removes external ScummWEB controls and outer padding while
preserving the game's HUD, subtitles, dialogue choices and intentional black
regions. It never estimates a crop from brightness, which could cut out dark
scenes or mis-handle a black transition. Images are neither resized nor repainted;
PNG encoding preserves the retained decoded pixels, including pre-existing JPEG
artifacts. Output dimensions are capture dimensions, not native engine resolution.

Processed exports use `cropped/` and add `source_sha256`, source dimensions,
`crop_box` (left/top/right/bottom, exclusive right/bottom), `crop_applied`,
`crop_method`, and `image_kind`. `sha256`, width and height describe the output.
Frame IDs and existing labels stay attached to their source capture, so local
scene/pilot assignments can be joined by frame ID. The source manifest and images
are never overwritten. Export and publication receipts remain local.

## Check the dataset locally

Install the optional loader from the committed lockfile:

```sh
uv --config-file uv.toml sync --locked --extra huggingface
```

```python
from datasets import load_dataset

frames = load_dataset("data/huggingface/queen-v1", token=False)["data"]
gameplay = frames.filter(
    lambda row: row["has_subtitles"] is False and row["is_cutscene"] is False
)
```

Loading the export directory reads its dataset-card configuration and the `data`
split. Calling the generic `imagefolder` loader without explicit data-file mapping
uses its default `train` name instead; this is only a loader default, not an
evaluation split selected by ScummHD.

## Hosting

The selected public dataset is
[`tsilva/scummhd-queen`](https://huggingface.co/datasets/tsilva/scummhd-queen).

Upload `README.md` and `images/` (or `cropped/` for processed exports) after
reviewing its dataset card and selecting visibility. Use the repository's reviewed
Hugging Face credential route; no route is provisioned by this exporter. Do not
use raw keys, login caches, or another project's credentials. A route must also
support the actual image upload transport before publication is reported as working.
Keep export and publication receipts local.

Load the published collection without authentication:

```python
from datasets import load_dataset

frames = load_dataset("tsilva/scummhd-queen", token=False)["data"]
subset = frames.filter(
    lambda row: row["has_subtitles"] is False and row["is_cutscene"] is False
)
```

For reproducible experiments, set `revision` to a verified Hub commit. The first
159-frame version is `709fce82e1a11c446385fec17c52ddbafc6f7d1e`.

After uploading, load the exact published revision, verify row counts and labels,
and compare every image SHA-256 with the export receipt and metadata. Keep any
local copy as a cache until that verification succeeds. Deleting local originals
is a separate, explicit action. Game-art rights remain separate from the tooling's
MIT license; the exporter does not assert an image-data license.
