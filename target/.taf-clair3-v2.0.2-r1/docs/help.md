clair3 2.0.2-r1

Purpose:
  Clair3 CPU runtime for germline small-variant calling from aligned long-read
  BAM/CRAM data. This app bundles Clair3 v2.0.2 and its official pre-trained
  PyTorch models under /opt/models.

Usage:
  taf-clair3 --help
  taf-clair3 run_clair3.sh --help
  taf-clair3 run_clair3.sh -v
  taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform ont --model_path /opt/models/ont --output clair3-out
  taf-clair3 run_clair3.sh --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform hifi --model_path /opt/models/hifi --output clair3-out
  taf-clair3 samtools quickcheck sample.bam

Default upstream command:
  /opt/bin/run_clair3.sh

Packaged commands:
  run_clair3.sh    Official shell entrypoint.
  run_clair3.py    Python runner used by run_clair3.sh.
  python3          Python 3.11 runtime with PyTorch CPU and Clair3 modules.
  pypy3            PyPy runtime used by Clair3 helper paths.
  samtools         BAM/CRAM/FASTA helper.
  whatshap         Optional phasing helper.
  longphase        Optional phasing helper.
  parallel         GNU parallel.
  pigz/bgzip/tabix Compression and VCF indexing helpers.

Common workflows:
  ONT calling:
    taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform ont --model_path /opt/models/ont --output clair3-out

  PacBio HiFi calling:
    taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform hifi --model_path /opt/models/hifi --output clair3-out

  Illumina-style model:
    taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform ilmn --model_path /opt/models/ilmn --output clair3-out

  Signal-aware ONT model with Dorado move-table tags:
    taf-clair3 --bam_fn sample.with_mv.bam --ref_fn ref.fa --threads 8 --platform ont --model_path /opt/models/r1041_e82_400bps_sup_v520_with_mv --output clair3-out --enable_dwell_time

Inputs:
  --bam_fn       Coordinate-sorted and indexed BAM/CRAM.
  --ref_fn       Indexed reference FASTA.
  --model_path   Clair3 v2 PyTorch model directory containing pileup.pt and full_alignment.pt.
  --platform     ont, hifi, or ilmn.
  --threads      Total threads for Clair3 scheduling.
  --output       Output directory.

Key outputs:
  merge_output.vcf.gz       Final Clair3 VCF.
  merge_output.vcf.gz.tbi   Tabix index.
  pileup.vcf.gz             Pileup model calls.
  full_alignment.vcf.gz     Full-alignment model calls.
  run_clair3.log            Clair3 run log.

Models:
  Bundled model directories are under /opt/models. Common choices include
  /opt/models/ont, /opt/models/hifi, /opt/models/ilmn,
  /opt/models/r1041_e82_400bps_sup_v520, and
  /opt/models/r1041_e82_400bps_sup_v520_with_mv.

Platform:
  Native container platform is linux/amd64. Docker and Podman runs request
  linux/amd64 automatically. On arm64 hosts this is backend emulation, not
  native arm64 support.

Boundaries:
  This app packages the official CPU Clair3 image runtime, not the CUDA GPU
  image. The --use_gpu option requires a separate GPU-capable image/runtime.
  This app does not align reads, sort/index production BAM files, provide
  reference genomes, or perform somatic/tumor-normal calling.

Detailed documentation:
  https://github.com/HKU-BAL/Clair3

Wrapper options:
  taf-clair3 --help       Show this TAFFISH help.
  taf-clair3 --version    Show TAFFISH wrapper version.
  taf-clair3 --compile    Compile the TAFFISH wrapper.
  taf-clair3 run_clair3.sh --help
                          Show upstream Clair3 help.
