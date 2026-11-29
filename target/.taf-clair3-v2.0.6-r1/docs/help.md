clair3 2.0.6-r1

Purpose:
  Call germline small variants from aligned reads using the upstream CPU workflow.
  Compatible pre-trained PyTorch models are already installed under /opt/models.

Usage:
  taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform ont --model_path /opt/models/ont --output calls
  taf-clair3 run_clair3.sh --help
  taf-clair3 run_clair3.sh -v

Common tasks:
  HiFi: use --platform hifi --model_path /opt/models/hifi.
  Pileup only: add --pileup_only. Generate gVCF: add --gvcf.
  Signal-aware ONT: use --enable_dwell_time with a matching *_with_mv model
  and a BAM containing Dorado move-table tags. Choose the model for your data.

Required inputs:
  --bam_fn        Coordinate-sorted, indexed BAM/CRAM.
  --ref_fn        Matching FASTA and its .fai index.
  --model_path    Directory containing pileup.pt and full_alignment.pt.
  --threads       Positive thread budget; --platform is ont, hifi or ilmn.
  --output        Writable, preferably new output directory.

Key outputs:
  merge_output.vcf.gz and .tbi: final calls and tabix index.
  With --pileup_only: pileup.vcf.gz and .tbi, not merge_output.vcf.gz.
  run_clair3.log: execution log. --gvcf also produces merge_output.gvcf.gz.

Backend-specific use:
  Native Linux amd64; Docker/Podman automatically request amd64.
  Docker:    TAFFISH_CONTAINER_BACKEND=docker taf-clair3 run_clair3.sh -v
  Podman:    TAFFISH_CONTAINER_BACKEND=podman taf-clair3 run_clair3.sh -v
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer taf-clair3 run_clair3.sh -v
  On ARM hosts Docker/Podman require amd64 emulation, not native ARM support.
  GPU is unsupported here; use the separate official GPU runtime if needed.

Shared models (optional):
  Bundled models need no download. For extra models, select an ID explicitly:
  taf-clair3 clair3-models --list
  taf-clair3 clair3-models --model r1041_e82_400bps_hac_v600 --dry-run
  mkdir -p "$HOME/.local/share/taffish/models/clair3"
  TAFFISH_CLAIR3_MODEL_AUTO_MOUNT=0 TAFFISH_CLAIR3_MODEL_INSTALL_ROOT="$HOME/.local/share/taffish/models/clair3" taf-clair3 clair3-models --model r1041_e82_400bps_hac_v600 --allow-network
  Downloads require --allow-network; --archive-dir DIR installs verified offline files.
  --model-root sets a persistent container path; --verify checks the entire library.
  --force resets selected cache only, never an installed model or stale lock.
  Host Python 3 validates auto-discovered roots. Override: TAFFISH_CLAIR3_MODEL_PATH.
  Discovery order: override, personal, /usr/local/share, /opt/taffish; all use
  taffish/models/clair3/rerio-pytorch-20261128. Bad roots fail without fallback.
  Read-only mount: /clair3-models; choose --model_path /clair3-models/<model-id>.
  Set TAFFISH_CLAIR3_MODEL_AUTO_MOUNT=0 for preparation or manual binding.
  Docker:    TAFFISH_CONTAINER_BACKEND=docker taf-clair3 clair3-models --verify --model-root /clair3-models
  Podman:    TAFFISH_CONTAINER_BACKEND=podman taf-clair3 clair3-models --verify --model-root /clair3-models
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer taf-clair3 clair3-models --verify --model-root /clair3-models
  Manual fallback: bind a verified model directory at /shared-model:ro using
  TAFFISH_DOCKER_RUN_ARGS / TAFFISH_PODMAN_RUN_ARGS="-v $MODELS:/shared-model:ro"
  or TAFFISH_APPTAINER_RUN_ARGS="--bind $MODELS:/shared-model:ro"; pass
  --model_path /shared-model. MODELS is a physical absolute host path.

Immediate notes:
  Known upstream defect: do NOT combine --gender male with --par_regions_bed;
  2.0.6 misclassifies PAR boundary bases. The wrapper does not repair or block it.
  Omitting the BED treats all chrX/chrY as haploid; it is not an equivalent fix.
  Use simple paths, sample names and working directories without spaces or shell
  metacharacters: the upstream pipeline contains unquoted shell commands.
  Use a fresh output directory after failure; existing output may be overwritten.
  Rerio-derived ONT models have separate research/Nanopore-data license limits.
  Only use trusted compatible models; v1 TensorFlow checkpoints are not v2 models.

More help:
  taf-clair3 -- --help
  https://github.com/taffish/clair3
  https://github.com/HKU-BAL/Clair3

Wrapper options:
  taf-clair3 --help       Show this TAFFISH help.
  taf-clair3 --version    Show wrapper version.
  taf-clair3 --compile    Print the generated wrapper shell.
