taf-medaka 2.2.2-r1

Purpose:
  Medaka 2.2.2 runtime for Oxford Nanopore consensus polishing and haploid
  variant calling. This TAFFISH image is CPU-oriented and includes the
  pyabpoa runtime plus required minimap2, samtools, bgzip, tabix, and bcftools
  helper binaries.

Usage:
  taf-medaka --help
  taf-medaka --version
  taf-medaka -- --help
  taf-medaka -- --version
  taf-medaka medaka tools list_models
  taf-medaka medaka_consensus -i reads.fastq -d draft.fasta -o medaka-out -t 4
  taf-medaka medaka_variant -i reads.fastq -r reference.fasta -o medaka-var -t 4

Default upstream command:
  medaka

Command mode:
  This app keeps TAFFISH command mode enabled. Non-option-leading arguments run
  commands inside the same container.

  Examples:
    taf-medaka medaka tools list_models
    taf-medaka medaka_version_report
    taf-medaka medaka_consensus -h
    taf-medaka mini_align -h
    taf-medaka python -c '"import medaka; print(medaka.__version__)"'

  medaka has its own subcommands. Write taf-medaka medaka tools list_models,
  not taf-medaka tools list_models, because command mode would otherwise try to
  run a container executable named tools.

Common workflows:
  Consensus polishing:
    taf-medaka medaka_consensus \
      -i reads.fastq \
      -d draft.fasta \
      -o medaka-consensus \
      -t 8 \
      -m r1041_e82_400bps_sup_v5.2.0

  Haploid variant calling:
    taf-medaka medaka_variant \
      -i reads.fastq \
      -r reference.fasta \
      -o medaka-variant \
      -t 8

  List bundled models:
    taf-medaka medaka tools list_models

  Show packaged binary versions:
    taf-medaka medaka_version_report

Inputs:
  Consensus polishing expects nanopore basecalls in FASTA/FASTQ and a draft
  assembly FASTA. Variant calling expects nanopore reads and a reference FASTA.
  Automatic model selection works best when reads retain basecaller model tags.

Outputs:
  medaka_consensus writes consensus FASTA/FASTQ files under the output
  directory, typically consensus.fasta. medaka_variant writes VCF outputs under
  its output directory. Existing output directories may be reused unless -f is
  supplied; see upstream help for exact overwrite behavior.

Packaged commands:
  medaka, medaka_consensus, medaka_consensus_joint, medaka_variant,
  medaka_counts, medaka_data_path, medaka_version_report, mini_align, python,
  samtools, minimap2, bcftools, bgzip, tabix.

Models:
  Medaka model tarballs bundled in the official PyPI wheel are included inside
  the Python package. Use medaka tools list_models to inspect the available
  model names. r1 does not download models at runtime.

Platform and acceleration:
  Native linux/amd64 and linux/arm64 builds are intended. r1 installs CPU
  PyTorch. It does not configure CUDA, cuDNN, NVIDIA runtime flags, or GPU
  passthrough. GPU packaging can be added later if needed.

Boundaries:
  r1 is an offline runtime for medaka's packaged CLI workflows. It does not
  bundle Flye, Dorado, Clair3, EPI2ME, CUDA libraries, cuDNN, notebook servers,
  or external reference datasets. Long read-level models and large human-genome
  polishing jobs may be computationally expensive on CPU; use explicit model
  names and batch sizes appropriate to your data.

Upstream:
  project: medaka
  source:  https://github.com/nanoporetech/medaka
  version: v2.2.2
  package: pypi://medaka==2.2.2
  license: Oxford Nanopore Technologies PLC. Public License Version 1.0
