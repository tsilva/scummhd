# ScummHD

ScummHD owns datasets and future visual-enhancement experiments for games
running in ScummWEB/ScummVM. ScummWEB owns the game runtime; AgentSCUMM owns
gameplay controls and run archives. Do not modify those projects implicitly.

## Current scope

Collect and audit original Flight of the Amazon Queen frames. Enhancement-target
generation, model training, game modifications, and dataset publication are not
implemented or authorized merely by a collection request.

- Preserve original image bytes and SHA-256 provenance. Never label generated
  images as original captures or browser screenshots as native engine frames.
- Keep captures, manifests containing session IDs, local source paths, review
  pages, and run records under ignored `data/` or `.internal/`. Do not commit
  screenshots, transcripts, saves, game payloads, credentials, or local reports.
- Read archived AgentSCUMM exports without changing or restarting live games.
- Prefer checksum-pinned bucket-origin images over app-server proxies. Import
  only the explicitly listed original screenshots, never generated artwork.
- Keep unknown metadata explicitly unknown. Exclude records without frame
  provenance from run import and retain a quarantine record for review.
- Subtitle and cutscene labels are tri-state: yes, no, unknown. Visible verb
  prompts are not dialogue subtitles. Do not infer cutscenes from a still alone
  when surrounding interaction is needed. Preserve annotation conflict checks.
  Narrative captions count as subtitles; dialogue choices and credits alone do
  not. Ordinary conversations do not count as story/cinematic sequences. Record
  agent versus human review provenance and do not spread labels to similar frames.
- Similarity groups select diverse subsets without deleting originals. Filter
  labels before choosing representatives; keep heuristic groups separate from
  verified scenes. `export-hf --crop-game-view` creates lossless game-view
  derivatives with reviewed capture profiles and source/crop provenance;
  preserve original captures and reject unknown layouts.
- Keep all frames unassigned to train/validation/test until scene-aware curation.
  Random frame splitting leaks adjacent frames and repeated backgrounds.
- Preserve collection-only scope in documentation. Future generated targets
  require separate provenance and original-to-target alignment review.
- Work on the current branch. Before a later coding task, pull its configured
  upstream with `git pull --no-rebase`, preserving local work.
- Use HTTPS with stored `gh` Git authentication. Use the global
  `private-skills_push` workflow for authorized pushes.
- Use uv and the committed lockfile. Preserve the 24-hour release cutoff and
  dependency constraints. Do not add exotic package sources without approval.
  Select `--config-file uv.toml` to keep machine-wide package exceptions out of
  the lockfile; keep its cutoff consistent with `pyproject.toml`.
- Follow the global Browser Use and Testing policy for browser/profile selection,
  runtime setup, and availability.

## Four-frame remaster batches

For a dataset-wide remaster campaign, use
[$private-skills_remaster-dataset](/Users/tsilva/.agents/skills/private-skills_remaster-dataset/SKILL.md).
It requires a visual audit excluding all visible text, offers three styles for
the same four seed frames, waits for the user's choice, then dispatches workers
with four randomly sampled and shuffled accepted remasters as style references.
Workers update only assigned generated-image shards alongside originals; the
coordinator preserves shared metadata, publication checks and scene partitions.
Subtitle-negative labels alone do not establish eligibility. Creating the skill
does not authorize starting generation or publishing a dataset campaign.

For explicitly requested standalone remaster generation, use the
[single-batch procedure](/Users/tsilva/.agents/skills/private-skills_remaster-dataset/references/frame-batch.md)
in $private-skills_remaster-dataset. The shared skill owns the four-frame procedure.
ScummHD owns
frame selection, scene-family partitions and ignored experiment artifacts.
Give each worker exactly four input paths/IDs and a unique output directory.
The skill contains the dispatch template, generation instructions and local
packing/extraction helper. Preserve originals, use pink margins for tolerant
panel detection, resize only generated crops to source dimensions, and keep
all generated pairs separate from the original-capture dataset. Matching image
dimensions does not establish content alignment or approve training targets.

## Verification

```sh
uv --config-file uv.toml sync --locked
uv --config-file uv.toml run --locked python -m unittest discover -s tests -v
uv --config-file uv.toml run --locked python -m scummhd verify
```

Tests use synthetic images in temporary directories. Real captures stay local.
No service credentials are needed for the collector's public, pinned downloads.
`export-hf` prepares a local image-and-label bundle without authentication or
upload. Hub publication requires an approved destination/visibility and a reviewed
credential route for this repository. Never reuse another project's token or a
cached Hugging Face login. Keep local captures until remote transfer is verified;
removing them requires the user's explicit authorization.

## Hugging Face publication

The approved dataset destination is `tsilva/scummhd-queen`. Local export needs no
secret manager. Publication requires separately authorized, compatible access;
LFS/Xet upload remains unverified. Never substitute raw keys or cached logins for
a failed proxy route. Trusted credential rotation remains separate from normal
commands; preserve its in-memory transfer and source scope.
