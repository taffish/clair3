#!/usr/bin/env bash
set -euo pipefail

mode="${1:-all}"

check_helpers() {
  run_clair3.sh -v 2>&1 | grep -Fx "Clair3 v2.0.2" >/dev/null
  run_clair3.sh --help 2>&1 | grep -F -- "--bam_fn" >/dev/null
  run_clair3.sh --help 2>&1 | grep -F -- "--enable_dwell_time" >/dev/null
  python3 - <<'PY'
import importlib.util
mods = ["torch", "numpy", "h5py", "hdf5plugin", "numexpr", "tqdm", "cffi", "torchmetrics"]
missing = [m for m in mods if importlib.util.find_spec(m) is None]
if missing:
    raise SystemExit("missing python modules: " + ",".join(missing))
print("clair3-python-runtime-ok")
PY
  python3 --version 2>&1 | grep -F "Python 3.11" >/dev/null
  pypy3 --version 2>&1 | grep -F "Python 3.11" >/dev/null
  samtools --version 2>&1 | grep -F "samtools 1.23" >/dev/null
  whatshap --version 2>&1 | grep -F "2.8" >/dev/null
  longphase --version 2>&1 | grep -F "Version: 1.7.3" >/dev/null
  parallel --version 2>&1 | grep -F "GNU parallel" >/dev/null
  bgzip --help 2>&1 | grep -F "Version:" >/dev/null
  tabix --help 2>&1 | grep -F "Version:" >/dev/null
}

check_models() {
  for model in ont hifi ilmn r1041_e82_400bps_sup_v520 r1041_e82_400bps_sup_v520_with_mv; do
    test -s "/opt/models/${model}/pileup.pt"
    test -s "/opt/models/${model}/full_alignment.pt"
  done
  count="$(find /opt/models -maxdepth 2 -type f \( -name 'pileup.pt' -o -name 'full_alignment.pt' \) | wc -l | tr -d ' ')"
  test "$count" -ge 10
}

check_empty_call() {
  tmp="/tmp/taf-clair3-empty-call-$$"
  rm -rf "$tmp"
  mkdir -p "$tmp/input" "$tmp/out"
  cd "$tmp/input"
  python3 - <<'PY' > ref.fa
print(">chr1")
print("ACGT" * 300)
PY
  samtools faidx ref.fa
  printf '@HD\tVN:1.6\tSO:coordinate\n@SQ\tSN:chr1\tLN:1200\n' > empty.sam
  samtools view -bS empty.sam > input.bam
  samtools index input.bam
  run_clair3.sh \
    --bam_fn="$tmp/input/input.bam" \
    --ref_fn="$tmp/input/ref.fa" \
    --threads=4 \
    --platform=ont \
    --model_path=/opt/models/ont \
    --output="$tmp/out" \
    --include_all_ctgs \
    --ctg_name=chr1 \
    --pileup_only \
    --chunk_size=1000 \
    > "$tmp/run.log" 2>&1
  test -s "$tmp/out/merge_output.vcf.gz"
  test -s "$tmp/out/merge_output.vcf.gz.tbi"
  zcat "$tmp/out/merge_output.vcf.gz" | grep -F "##fileformat=VCF" >/dev/null
  zcat "$tmp/out/merge_output.vcf.gz" | grep -F "#CHROM" >/dev/null
  rm -rf "$tmp"
}

case "$mode" in
  helpers)
    check_helpers
    ;;
  models)
    check_models
    ;;
  empty-call)
    check_empty_call
    ;;
  all)
    check_helpers
    check_models
    check_empty_call
    ;;
  *)
    echo "usage: clair3-smoke.sh [helpers|models|empty-call|all]" >&2
    exit 2
    ;;
esac
