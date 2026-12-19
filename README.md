<p align="center">
  <img src="logo.png" alt="ScummHD" width="280" />
  <br />
  <!-- repo-tagline:start -->
  <strong>🖼️ Build visual datasets from ScummVM adventures 🔍</strong>
  <!-- repo-tagline:end -->
</p>

<p align="center">
  <a href="https://github.com/tsilva/scummhd/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://img.shields.io/github/actions/workflow/status/tsilva/scummhd/ci.yml?branch=main&amp;label=CI" alt="CI workflow status on main" /></a>
  <a href="https://github.com/tsilva/scummhd/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/Python-%E2%89%A53.11-blue" alt="Python 3.11 or newer" /></a>
  <a href="https://github.com/tsilva/scummhd/blob/main/LICENSE"><img src="https://img.shields.io/badge/Tools-MIT-blue" alt="MIT license for project tools" /></a>
</p>

ScummHD collects original [ScummWEB](https://scummweb.tsilva.eu) frames for visual enhancement research. Browse [159 representative frames from Flight of the Amazon Queen](https://huggingface.co/datasets/tsilva/scummhd-queen) or build a local gallery. The collection preserves original images and provenance. It provides no enhanced targets or trained model.

## Start a collection

Requires Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

```sh
uv --config-file uv.toml sync --locked
uv --config-file uv.toml run --locked python -m scummhd import-catalog
uv --config-file uv.toml run --locked python -m scummhd verify
uv --config-file uv.toml run --locked python -m scummhd dedupe
uv --config-file uv.toml run --locked python -m scummhd review
```

This downloads three original, checksum-pinned catalog screenshots. Open the
printed `review.html` path to inspect them. Files stay under Git-ignored
`data/flight-of-the-amazon-queen/`; they are not included in this repository.

For a larger collection, [import an AgentSCUMM export](datasets/flight-of-the-amazon-queen/README.md#sources) with `import-run /path/to/run-export`. Repeated imports share storage. Frames with missing provenance stay in quarantine.

- [Review and label frames](datasets/flight-of-the-amazon-queen/README.md#labels-and-specific-subsets). Save gallery edits with `import-labels FILE`. Use `select --subtitles no --cutscene no --diverse` to choose one matching frame per group without deleting originals.
- [Export to Hugging Face](docs/huggingface.md). The default export omits private session records. Optional `--crop-game-view` removes ScummWEB padding and controls from copies.

Existing workflows can still use `python -m scummvision`.

## License

The [MIT license](LICENSE) covers the tools. Game artwork retains its separate rights.
