# medaka

TAFFISH wrapper for [medaka](https://github.com/nanoporetech/medaka) 2.2.2,
Oxford Nanopore Technologies' neural-network toolkit for consensus polishing
and haploid variant calling from nanopore sequencing reads.

## Package Identity

- name: `medaka`
- command: `taf-medaka`
- kind: `tool`
- TAFFISH version: `2.2.2-r1`
- container image: `ghcr.io/taffish/medaka:2.2.2-r1`
- upstream: `nanoporetech/medaka` tag `v2.2.2`
- runtime: Python 3.12, medaka 2.2.2, CPU PyTorch, pyabpoa, bundled medaka models
- upstream license: Oxford Nanopore Technologies PLC. Public License Version 1.0

## What Is Included

This image installs the official `medaka==2.2.2` PyPI wheel and the required
external command-line tools for end-to-end medaka workflows:

- `minimap2`
- `samtools`
- `bgzip`
- `tabix`
- `bcftools`

The upstream medaka package provides:

- `medaka`
- `medaka_consensus`
- `medaka_consensus_joint`
- `medaka_variant`
- `medaka_counts`
- `medaka_data_path`
- `medaka_version_report`
- `mini_align`

`pyabpoa` is also installed because medaka otherwise reports that some partial
order alignment features may be unavailable.

The official PyPI wheel includes medaka model tarballs under the package data
directory. Use `taf-medaka medaka tools list_models` to inspect available model
names.

## CPU Runtime

r1 intentionally installs the CPU PyTorch runtime. It does not pull the CUDA
PyTorch stack and does not configure Docker/Podman/Apptainer GPU runtime
arguments. This keeps the base package more portable across `linux/amd64` and
`linux/arm64`.

Upstream medaka can use GPUs when the matching CUDA/cuDNN/PyTorch environment
is available. TAFFISH can package that later as a GPU-specific release or
separate app if it becomes part of a stable workflow. In this r1 image,
GPU-dependent acceleration is outside the support boundary.

## Usage

Show TAFFISH package help:

```sh
taf-medaka --help
```

Show upstream medaka help and version:

```sh
taf-medaka -- --help
taf-medaka -- --version
```

List bundled medaka models:

```sh
taf-medaka medaka tools list_models
```

Show packaged versions:

```sh
taf-medaka medaka_version_report
```

## Consensus Polishing

```sh
taf-medaka medaka_consensus \
  -i reads.fastq \
  -d draft.fasta \
  -o medaka-consensus \
  -t 8 \
  -m r1041_e82_400bps_sup_v5.2.0
```

`medaka_consensus` expects nanopore basecalls in FASTA/FASTQ and a draft
assembly in FASTA. If `-m` is not supplied, medaka may attempt automatic model
selection from the input data. Automatic model selection works best when reads
retain basecaller model metadata.

The polished assembly is written under the output directory, typically as
`consensus.fasta` unless upstream options change the prefix or output type.

## Haploid Variant Calling

```sh
taf-medaka medaka_variant \
  -i reads.fastq \
  -r reference.fasta \
  -o medaka-variant \
  -t 8
```

`medaka_variant` writes VCF outputs under its output directory. The upstream
script uses `mini_align`, medaka inference, `medaka vcf`, `bcftools sort`, and
`medaka tools annotate`.

## Command Mode Notes

The app keeps TAFFISH command mode enabled. Non-option-leading arguments are
treated as commands inside the container:

```sh
taf-medaka medaka tools list_models
taf-medaka medaka_consensus -h
taf-medaka mini_align -h
taf-medaka python -c '"import medaka; print(medaka.__version__)"'
```

Because `medaka` has its own subcommands, do not write:

```sh
taf-medaka tools list_models
```

That would ask TAFFISH command mode to run a container executable named
`tools`. Use the explicit upstream command instead:

```sh
taf-medaka medaka tools list_models
```

## Inputs And Outputs

Typical inputs are nanopore FASTQ/FASTA reads, a draft assembly FASTA for
consensus polishing, and a reference FASTA for variant calling. BAM inputs can
be useful when they preserve basecaller tags needed for automatic model
selection.

Typical outputs include sorted/indexed BAM intermediates, HDF5 probability
files, polished consensus FASTA/FASTQ, and VCF files. Medaka writes outputs to
the directory specified by upstream options such as `-o`; TAFFISH does not add
an extra output directory layer for this tool app.

## Boundaries

r1 is an offline medaka runtime with bundled models and required alignment/HTS
helper binaries. It does not download models, references, or datasets at
runtime.

The image does not bundle Flye, Dorado, Clair3, EPI2ME workflows, CUDA
libraries, cuDNN, GPU container hooks, notebook servers, or external reference
datasets. Long read-level models and large human-genome polishing jobs can be
slow or memory-heavy on CPU; use explicit model names, thread counts, and batch
sizes suitable for the machine.

Smoke tests validate version binding, model registry availability, packaged
helper binaries, and a minimal `mini_align` path. They do not run a full neural
network consensus/variant workflow, because even tiny synthetic inference tests
would be slower and less stable for Hub index smoke than a command/runtime
contract check.

## License

Upstream medaka is distributed under the Oxford Nanopore Technologies PLC.
Public License Version 1.0. The container also includes third-party Python
packages and Debian packages under their respective licenses.

## Citation

No formal DOI/PMID citation was found in the upstream repository metadata used
for this packaging pass. Cite the upstream project as:

Oxford Nanopore Technologies. medaka: Sequence correction provided by ONT
Research. https://github.com/nanoporetech/medaka
