# medaka

medaka uses Oxford Nanopore reads to polish consensus sequences and call haploid variants.

medaka is developed by the [medaka project](https://github.com/nanoporetech/medaka). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `medaka` · `2.3.0-r1`

📖 **Documentation** — Find installation instructions and package help on [TAFFISH Hub](https://taffish.github.io/en/apps/medaka/2.3.0-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/medaka) and [GHCR](https://github.com/taffish/medaka/pkgs/container/medaka).

**[Installation](#installation) · [Data and Databases](#data-and-databases) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

Medaka 2.3.0 defaults to `medaka` and runs on CPU. The image includes four models for R10.4.1, with HAC 6.1.0 and SUP 5.2.0 for consensus and HAC and SUP 5.0.0 for variants.

- `medaka_consensus`, `medaka_consensus_joint` and `medaka_variant` provide consensus and variant workflows. The force option can overwrite previous outputs.
- Utilities include `mini_align`, `medaka_counts`, `medaka_data_path` and `medaka_version_report`.
- `medaka-models` installs and verifies selected extra models. The catalog also lists models absent from the image. Analysis never downloads missing models automatically.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install medaka 2.3.0-r1
```

## Data and Databases

<details>
<summary>Models: included versus available</summary>

These four official wheel models are included and work offline:

- `r1041_e82_400bps_hac_v6.1.0`
- `r1041_e82_400bps_sup_v5.2.0`
- `r1041_e82_400bps_hac_variant_v5.0.0`
- `r1041_e82_400bps_sup_variant_v5.0.0`

`medaka tools list_models` lists upstream-recognized names, **not just installed
files**. The helper's `--list` displays 102 fixed upstream catalog entries,
including the four above; it does not download them. Extra models, including
`r1041_e82_400bps_bacterial_methylation_v2`, require explicit preparation.
There is no full-family automatic download.

```sh
taf-medaka medaka-models --list
taf-medaka medaka-models --model r1041_e82_400bps_bacterial_methylation_v2 --dry-run
```

The plan gives the exact URL, byte size, SHA256, source, license, destination,
network policy and free-space requirement. Catalog identity is
`medaka-2.3.0-31e396157d6e`, derived from upstream commit
`31e396157d6eceb0289879ca499bdb6235eefa75` and its Git LFS hashes.
Only load trusted models: model deserialization is not a sandbox.

#### Prepare a personal persistent library

Run preparation as the ordinary user who owns the parent. Downloads require
`--allow-network`; otherwise only a valid existing cache or explicit
`--archive-dir` is used.

```sh
mkdir -p "$HOME/.local/share/taffish/models/medaka"
export TAFFISH_MEDAKA_MODEL_INSTALL_ROOT="$HOME/.local/share/taffish/models/medaka"
TAFFISH_MEDAKA_MODEL_AUTO_MOUNT=0 taf-medaka medaka-models --model r1041_e82_400bps_bacterial_methylation_v2 --allow-network
unset TAFFISH_MEDAKA_MODEL_INSTALL_ROOT
taf-medaka medaka-models --model-root /medaka-models --verify
```

The existing host parent is mounted read-write at `/model-install` only during
explicit preparation. The helper creates its versioned library there and a
private sibling download cache. Without that persistent bind, default
installation fails; it must not disappear inside an ephemeral container.
For offline preparation, put the original named archive in the working
directory and replace `--allow-network` with `--archive-dir .`.
Do not unpack or rename the archive.

#### Shared libraries and discovery

Discovery uses the first existing root in this order:

1. Explicit `TAFFISH_MEDAKA_MODEL_PATH`, if set.
2. `$HOME/.local/share/taffish/models/medaka/medaka-2.3.0-31e396157d6e`.
3. `/usr/local/share/taffish/models/medaka/medaka-2.3.0-31e396157d6e`.
4. `/opt/taffish/models/medaka/medaka-2.3.0-31e396157d6e`.

The entire selected library is validated, then mounted read-only at
`/medaka-models` on Docker, Podman and Apptainer. A corrupt sibling, missing
receipt, changed file, invalid symlink or invalid explicit path fails clearly;
there is no silent fallback to another root. Host Python 3 is required for this
pre-launch validation. A valid root symlink is resolved to its physical target.

#### Administrator-once preparation and read-only reuse

For an administrator-provisioned parent, an ordinary designated owner prepares
the same versioned library. The helper creates readable directories (0755) and
files (0644), without changing existing parent permissions. Administrators must
ensure every ancestor is traversable by intended readers. Do not make private
home directories world-readable merely to expose a model: use a dedicated shared
parent. An administrator can provision a new dedicated parent for the current
operator once; this example leaves an existing parent unchanged:

```sh
shared_parent=/opt/taffish/models/medaka
if [ ! -e "$shared_parent" ] && [ ! -L "$shared_parent" ]; then
  sudo install -d -m 0755 -o "$(id -u)" -g "$(id -g)" "$shared_parent"
fi
export TAFFISH_MEDAKA_MODEL_INSTALL_ROOT="$shared_parent"
TAFFISH_MEDAKA_MODEL_AUTO_MOUNT=0 taf-medaka medaka-models --model r1041_e82_400bps_bacterial_methylation_v2 --allow-network
unset TAFFISH_MEDAKA_MODEL_INSTALL_ROOT
```

If the parent already exists, its designated owner performs preparation;
do not change its ownership or permissions blindly. Only the one-time parent
provisioning needs administrator rights, not the helper or analysis.
Ordinary users reuse the prepared library read-only, without downloading it
again. They set, for example:

```sh
export TAFFISH_MEDAKA_MODEL_PATH=/opt/taffish/models/medaka/medaka-2.3.0-31e396157d6e
taf-medaka medaka-models --model-root /medaka-models --verify
taf-medaka medaka tools resolve_model --model r1041_e82_400bps_bacterial_methylation_v2
```

`TAFFISH_MEDAKA_MODEL_AUTO_MOUNT=0` disables discovery for setup, explicit local
model paths or manually managed binds. It does not enable network downloads.
Use `TAFFISH_CONTAINER_BACKEND=docker` (or `podman` / `apptainer`) before
the command to select a backend for that invocation.
If you manage mounts yourself, bind a verified library at `/medaka-models:ro`;
the runtime revalidates it. Input and reference paths outside the working
directory still need an explicit TAFFISH backend bind.

For example, the manual fallback for an already prepared site library is:

```sh
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_MEDAKA_MODEL_AUTO_MOUNT=0 TAFFISH_DOCKER_RUN_ARGS='--volume=/opt/taffish/models/medaka/medaka-2.3.0-31e396157d6e:/medaka-models:ro' taf-medaka medaka-models --model-root /medaka-models --verify
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_MEDAKA_MODEL_AUTO_MOUNT=0 TAFFISH_PODMAN_RUN_ARGS='--volume=/opt/taffish/models/medaka/medaka-2.3.0-31e396157d6e:/medaka-models:ro' taf-medaka medaka-models --model-root /medaka-models --verify
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_MEDAKA_MODEL_AUTO_MOUNT=0 TAFFISH_APPTAINER_RUN_ARGS='--bind=/opt/taffish/models/medaka/medaka-2.3.0-31e396157d6e:/medaka-models:ro' taf-medaka medaka-models --model-root /medaka-models --verify
```

#### Integrity, retries and recovery

The helper verifies size and SHA256, records a complete inventory, source and
license, and publishes a member only after validation. Existing installed
members are immutable. Repeating the same install verifies and reuses them.
`--force` resets only invalid/incomplete download cache, never installed models.

Interrupted downloads retain partial data for retry. Handled INT/TERM/HUP clean
only this transaction's staging files and claim; old staging/recovery
directories and unrelated files are not removed. After an uncatchable crash,
inspect the private sibling cache's `install.active`, verify no installer is
running, and move that stale claim aside before retrying. Do not automatically
delete old staging directories. A corrupt installed member or incomplete old
root must be repaired from a trusted backup or retained for diagnosis while
preparing a new root; `--force` is deliberately not a destructive repair tool.

Custom `--recipe FILE` is an explicit trusted advanced input, not automatic
discovery. It requires exactly one named `_model_pt.tar.gz`, HTTPS provenance
and download URLs, a byte size, SHA256 and license/attribution. See a catalog
entry for the schema; use a new resource ID for changed content. A checksum
establishes identity, not scientific suitability or permission to redistribute.

</details>

## Quick Start

Use the bundled model catalog to inspect model names before selecting any downloads. No reads or draft assembly are needed.

```sh
taf-medaka-v2.3.0-r1 medaka-models --list
```

Review the catalog in the terminal. It includes models that are not installed, and listing them does not download them.

## Usage

### Additional examples

TAFFISH help and upstream help are separate:

```sh
taf-medaka --help
taf-medaka -- --help
taf-medaka -- --version
taf-medaka medaka_version_report
taf-medaka medaka_consensus -h
```

Run from a directory containing your input files:

```sh
taf-medaka medaka_consensus -i reads.fastq -d draft.fasta -o polished -t 4 -m r1041_e82_400bps_sup_v5.2.0
taf-medaka medaka_variant -i reads.fastq -r reference.fasta -o variants -t 4 -m r1041_e82_400bps_sup_variant_v5.0.0
```

The first workflow writes `polished/consensus.fasta` and intermediates;
the second writes VCF and alignment/probability intermediates under `variants/`.
Use a new output directory unless you intentionally want upstream reuse;
`-f` requests upstream overwrite. Model choice must match the basecaller.
Automatic selection requires suitable metadata; an unavailable selected model
fails with preparation instructions. The CPU runtime can be slow and
memory-intensive for large genomes or read-level models.

Command mode preserves all packaged entry points. Write
`taf-medaka medaka tools list_models`, not `taf-medaka tools list_models`.
The latter would attempt to execute a program named `tools`.

### TAFFISH help

```sh
taf-medaka-v2.3.0-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/medaka/2.3.0-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

Inputs are nanopore reads in FASTA or FASTQ and a draft or reference in FASTA. The output directory holds the consensus FASTA or VCF along with intermediate files. Use a new directory to protect earlier results.

## Technical Details

Release: [v2.3.0-r1](https://github.com/taffish/medaka/tree/v2.3.0-r1) · [Package manifest](https://github.com/taffish/medaka/blob/bdb819e4b73a298f9256d297d95652740c31de67/taffish.toml) · Image: `ghcr.io/taffish/medaka:2.3.0-r1`

<details>
<summary>Package overview</summary>

TAFFISH packaging of [Medaka 2.3.0](https://github.com/nanoporetech/medaka/releases/tag/v2.3.0)
for ONT consensus polishing and haploid variant calling. Package: `2.3.0-r1`;
command: `taf-medaka`; image: `ghcr.io/taffish/medaka:2.3.0-r1`.
Native Linux amd64 and arm64, Python 3.12 and CPU PyTorch 2.9.1.
There is no GUI, service, GPU acceleration or external reference dataset.

</details>

<details>
<summary>Installation notes and alternatives</summary>

With TAFFISH and a supported container backend installed, use the Hub:

```sh
taf update
taf install medaka
```

Automatic resource discovery also needs host Python 3. See the
[TAFFISH documentation](https://taffish.com) for core/backend installation.

</details>

<details>
<summary>Paths and supported scope</summary>

The upstream shell workflows have unquoted path handling. Use input, model and
output paths without spaces or shell metacharacters for `mini_align`,
`medaka_consensus*` and `medaka_variant`; this packaging does not patch those
scripts. The resource-root environment variables accept spaces (but not colon
or comma); use shell quotes around variable assignments. For custom Python
code, prefer a script file to nested shell quoting.

Included commands: `medaka`, `medaka_consensus`, `medaka_consensus_joint`,
`medaka_variant`, `medaka_counts`, `medaka_data_path`,
`medaka_version_report`, `mini_align`, `medaka-models`, Python,
minimap2, samtools, bgzip, tabix and bcftools.
The optional abPOA extension is included. BCFtools 1.16 is built without GSL or
optional plugins; the required `sort` workflow is retained.
Dorado, Flye, Clair3, EPI2ME, GPU/CUDA, notebooks and independent viewers are
separate products, not hidden runtime dependencies of this container.

</details>

<details>
<summary>Build provenance and verification boundary</summary>

[Dockerfile](docker/Dockerfile) pins the multi-architecture base digest and
official Python artifact URLs/SHA256. Build dependencies are separately locked;
no floating dependency resolver or CUDA stack is used for installation.
Debian repositories remain live: dependency revisions and upstream availability
can change. This is not a promise of indefinite bit-for-bit reproducibility.

The image retains locks, `requirements.freeze.txt`, Debian package versions,
the upstream license and the resource-only diff under
`/opt/medaka/share/doc/medaka`.
Build-time checks are limited to identity, imports and help. Bounded offline
runtime checks exercise alignment, model loading and neural consensus; they are
packaging tests, not validation of accuracy for a user's research data.
The small ONT test fixture is derived from the same official source; its
provenance is recorded in `docker/fixture/provenance.json`.

The representative extra bacterial model is 5,935,299 bytes. Preparation
reserves source cache plus staged model (twice its size) and 64 MiB headroom;
the cache remains separate from the read-only library. Other catalog members
have their own exact size in `--dry-run`. Testing this representative member
does not establish every model's scientific suitability or large-genome accuracy.

The tested uncompressed images are 1,054,815,799 bytes on arm64 and
1,406,533,769 bytes on amd64. CPU PyTorch and the Python scientific runtime
account for most of the footprint; no CUDA runtime or whole model catalog is
bundled. Native builds and real-wrapper checks cover Docker and Podman on
arm64, and Docker, Podman and Apptainer on amd64. Checks include consensus,
haploid variants, offline model reuse, explicit model preparation, interrupted
installation recovery, idempotence and rejection of corrupt shared libraries.
These are packaging and integration checks, not a scientific accuracy benchmark.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: Oxford Nanopore Technologies PLC. Public License Version 2.0.

### License boundary

Medaka and the official model catalog use the **Oxford Nanopore Technologies
PLC. Public License Version 2.0**, including its Research Purposes and Nanopore
Data restrictions. This is not an unrestricted general-purpose software license.
Using this container does not grant rights beyond the upstream license.
Read [the complete license](src/MEDAKA-LICENSE.txt) before using, adapting or
redistributing it. Each shared official model includes the same notice and source
attribution. Other included components retain their respective licenses.
The TAFFISH wrapper code is Apache-2.0 (the repository LICENSE); that packaging
license does not replace or relax the Medaka/model license above.

Installation uses the fixed official wheel and preserves its model weights.
The sole Medaka source
adaptation changes resource lookup: missing named models fail explicitly instead
of silently downloading into the package or home directory. It does not alter
model loading, inference, thresholds, model selection or scientific algorithms.
The guarded patch is generated by
[patch-resource-resolution.py](docker/patch-resource-resolution.py); its exact
diff is retained at `/opt/medaka/share/doc/medaka/resource-resolution.patch`.

### Citation

Oxford Nanopore Technologies. *Medaka: Sequence correction provided by ONT Research.*
[Upstream project](https://github.com/nanoporetech/medaka).

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
