taf-medaka 2.3.0-r1

CPU consensus polishing and haploid variant calling for ONT research data.
Input: nanopore FASTA/FASTQ and a draft/reference FASTA.
Output: consensus FASTA or VCF, plus intermediates, in the chosen output folder.

Usage:
  taf-medaka --help
  taf-medaka -- --help
  taf-medaka -- --version
  taf-medaka medaka_consensus -h
  taf-medaka medaka_version_report

Common commands:
  taf-medaka medaka_consensus -i reads.fastq -d draft.fasta -o polished -t 4 -m r1041_e82_400bps_sup_v5.2.0
  taf-medaka medaka_variant -i reads.fastq -r reference.fasta -o variants -t 4 -m r1041_e82_400bps_sup_variant_v5.0.0
  taf-medaka medaka tools list_models

  Use a new output directory; upstream -f overwrites prior outputs.
  Use the model matching your basecaller. Automatic choice needs read metadata.
  Use paths without spaces or shell metacharacters for upstream shell workflows.
  Command mode needs "medaka tools ...", not just "tools ...".

Models:
  Four models are bundled: hac v6.1.0 / sup v5.2.0 consensus and
  hac / sup variant v5.0.0. list_models also lists NOT-installed model names.
  Missing extra models fail; analysis never silently downloads them.

  Inspect an exact download plan (no writes or network):
    taf-medaka medaka-models --model r1041_e82_400bps_bacterial_methylation_v2 --dry-run

  Prepare a persistent personal library:
    mkdir -p "$HOME/.local/share/taffish/models/medaka"
    export TAFFISH_MEDAKA_MODEL_INSTALL_ROOT="$HOME/.local/share/taffish/models/medaka"
    TAFFISH_MEDAKA_MODEL_AUTO_MOUNT=0 taf-medaka medaka-models --model r1041_e82_400bps_bacterial_methylation_v2 --allow-network
    unset TAFFISH_MEDAKA_MODEL_INSTALL_ROOT
    taf-medaka medaka-models --model-root /medaka-models --verify

  Offline: replace --allow-network with --archive-dir . and supply the original
  named archive in the working directory. Repeat an install to verify/reuse it.
  --force resets download cache ONLY; it never replaces installed models.
  Interrupted downloads can be retried. A stale install.active after a crash
  requires inspection; do not delete it while an installer may be running.

Resource settings:
  TAFFISH_MEDAKA_MODEL_PATH selects a prepared root (mounted read-only).
  Without it, discovery checks personal, /usr/local/share/taffish and
  /opt/taffish roots; all use models/medaka/medaka-2.3.0-31e396157d6e.
  Host Python 3 validates the entire library; corrupt siblings also fail.
  TAFFISH_MEDAKA_MODEL_AUTO_MOUNT=0 disables discovery for setup/manual paths.
  TAFFISH_MEDAKA_MODEL_INSTALL_ROOT mounts an existing writable parent for setup.
  Root paths may contain spaces (quote assignments), but not colon or comma.
  Extra inputs outside the working directory require an explicit backend bind.

Backend:
  TAFFISH_CONTAINER_BACKEND=docker taf-medaka medaka --version
  TAFFISH_CONTAINER_BACKEND=podman taf-medaka medaka --version
  TAFFISH_CONTAINER_BACKEND=apptainer taf-medaka medaka --version

Limits:
  CPU only; large jobs can need substantial memory/time. Load trusted models.
  ONT Public License v2 restricts use to Research Purposes and Nanopore Data.
  See README for full licensing, shared-library setup and recovery details.
