# taf-clair3

TAFFISH tool wrapper for [Clair3](https://github.com/HKU-BAL/Clair3).
Package: `clair3 2.0.6-r1`; command: `taf-clair3`;
image: `ghcr.io/taffish/clair3:2.0.6-r1`. Native platform: `linux/amd64`.
Packaging license: Apache-2.0; upstream software: BSD-3-Clause;
models and dependencies have separate terms below.

## Scope and known upstream limitation

The official CPU runtime and its 21 pre-trained model directories are preserved,
without an algorithm, weight, threshold or PAR patch. The source release is
[v2.0.6](https://github.com/HKU-BAL/Clair3/releases/tag/v2.0.6), commit
`aa4bb3773a54fe1e2ddad5b210dfe92f14945635`; the runtime reports `Clair3 v2.0.6`.
The source image is fixed to
`hkubal/clair3:v2.0.6@sha256:90b598bf94858948e3de4f51b1cafdf389f18e8e0e14a8fd871c49823749f2d0`.

**Do not use `--gender male` together with `--par_regions_bed` in this version.**
The unchanged upstream merge code uses the one-based VCF coordinate directly
against zero-based half-open BED intervals. For BED `[10,20)`, VCF positions
11 through 20 should be inside, but the code treats 10 through 19 as inside.
This can alter genotype conversion or retention at PAR boundaries while
returning exit status 0. The release's training-BED fix is a different path
and does not fix this problem. The wrapper deliberately neither patches the
algorithm nor silently changes arguments. Omitting the BED makes all chrX/chrY
haploid; using the default gender changes the intended ploidy behavior.
Neither is an equivalent workaround. Work requiring correct male PAR handling
must wait for a verified upstream fix or use a separately validated workflow.

The supported packaging scope is CPU germline calling, pileup/full-alignment,
ONT/HiFi/Illumina-style models, explicit local reference files, optional phasing,
and local PyTorch models. No benchmark or clinical accuracy claim is made.
GPU/CUDA/ROCm, distributed training and TensorFlow checkpoint migration are
separate environments, not promises of this CPU package. The upstream source
for these optional modes is retained; TensorFlow is not added just for migration.
Clair-skills is an independent assistant integration, not a runtime dependency.
The documentation's model-input and representation visualizations are published
example images, not an executable GUI or generated HTML report. No browser
service, desktop viewer or port is added.

## Installation and usage

After publication and indexing:

```sh
taf update
taf install clair3 2.0.6-r1
taf-clair3 --help
taf-clair3 -- --help
taf-clair3 run_clair3.sh -v
taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform ont --model_path /opt/models/ont --output calls
```

For an unpublished checkout maintainers can use `taf install --from .`.
Wrapper `--help`, `--version` and `--compile` belong to TAFFISH; use
`-- --help` or `run_clair3.sh --help` for upstream options.
An explicit leading executable enables command mode:

```sh
taf-clair3 samtools quickcheck sample.bam
taf-clair3 whatshap --version
taf-clair3 longphase --version
taf-clair3 --bam_fn hifi.bam --ref_fn ref.fa --threads 8 --platform hifi --model_path /opt/models/hifi --output hifi-calls
taf-clair3 --bam_fn reads.bam --ref_fn ref.fa --threads 8 --platform ilmn --model_path /opt/models/ilmn --output ilmn-calls
```

Add `--pileup_only` for the pileup-only path or `--gvcf` for gVCF output.
Signal-aware ONT calling requires Dorado `mv` tags plus a matching
`*_with_mv` model and `--enable_dwell_time`. Model choice remains the user's
responsibility; a model's availability is not a recommendation for a sample.

## Inputs, output and path safety

Provide a sorted/indexed BAM or CRAM, matching reference FASTA plus `.fai`,
a compatible model directory, platform and thread budget. The app does not
download genomes, align reads, or choose models. CRAM must use its matching
local reference. Keep both input data and indexes readable.

Use simple paths, sample names and working directories: letters, digits, dots,
underscores and hyphens; avoid whitespace, shell metacharacters and leading
option-like names. The unchanged upstream shell pipeline does not quote every
internal path. Outer shell quotation alone does not make those paths safe.

The output includes `merge_output.vcf.gz`, its tabix index, `run_clair3.log`,
intermediate pileup/full-alignment calls, and `tmp/`. With `--gvcf`, the merged
gVCF is `merge_output.gvcf.gz`. With `--pileup_only`, the final output is
`pileup.vcf.gz` plus its index; the workflow exits before final merging, so do
not expect `merge_output.vcf.gz` or a merged gVCF in that mode.
Existing output directories can be reused or overwritten by upstream. For
reproducibility and failure recovery use a new output directory, preserve the
failed logs, and do not treat an interrupted output tree as a complete result.
This is not a transactional database installer.

## Runtime contents and platform

The image retains the official CPU Python 3.11/PyTorch environment, NumPy,
h5py/hdf5plugin, numexpr, tqdm, cffi, torchmetrics, PyPy, Samtools,
Whatshap, LongPhase, GNU Parallel, pigz/bgzip/tabix/zstd, native tensor helpers,
upstream source/docs and model weights. Build-only headers, static archives,
compiler sysroot and caches are removed in a separate pruning stage.
The fixed source image supplies the dependency snapshot; installed package
versions are recorded in `/opt/clair3/share/python-packages.json`.

| Capability | Docker | Podman | Apptainer |
| --- | --- | --- | --- |
| Native CPU | Linux amd64 | Linux amd64 | Linux amd64 SIF |
| ARM host | amd64 emulation if configured | amd64 emulation if configured | Use a native amd64 host |
| Models/reference | Built-in models or explicit read-only bind | Same | Explicit read-only bind into SIF |
| GPU | Not included | Not included | Not included |

Docker/Podman automatically receive `--platform linux/amd64`.
This does not create a native ARM64 image. Ordinary backend selection:

```sh
TAFFISH_CONTAINER_BACKEND=docker taf-clair3 run_clair3.sh -v
TAFFISH_CONTAINER_BACKEND=podman taf-clair3 run_clair3.sh -v
TAFFISH_CONTAINER_BACKEND=apptainer taf-clair3 run_clair3.sh -v
```

The Debian base tag and active package repositories can drift or disappear.
The fixed upstream digest is not a promise of indefinite source availability.
Recover the same verified source image when possible; a replacement digest or
dependency set is a new candidate requiring rebuild and validation, not a reason
to remove integrity checks.

## Models, references and sharing

The normal workflow is offline. The fixed official CPU image bundles 21 model
directories (about 407 MiB uncompressed), including aliases; each has
`pileup.pt` and `full_alignment.pt`. Exact names, byte sizes and SHA256 are
recorded in `/opt/clair3/share/models.json`, bound to the upstream image digest.
The model snapshot is not independently versioned as “model 2.0.6”.

```sh
taf-clair3 find /opt/models -mindepth 1 -maxdepth 1 -type d
taf-clair3 cat /opt/clair3/share/models.json
```

Common paths are `/opt/models/ont`, `hifi`, `hifi_revio`, `hifi_sequel2`,
`ilmn`, `r1041_e82_400bps_sup_v520`, `r1041_e82_400bps_hac_v600` and the
matching `*_with_mv` variants. All bundled bytes are kept; ordinary users can
read them without writable image layers or a per-user installation.

Resource classification:

- Bundled fixed models: already installed, immutable with the image, no downloader.
- User references/BAM/CRAM/indexes and independently trained models: project
  inputs; no reference catalog is selected automatically.
- Additional converted Rerio models: the official selectable
  [catalog](https://www.bio8.cs.hku.hk/clair3/clair3_models_rerio_pytorch/) contains
  separately identifiable chemistry/basecaller members. `clair3-models` freezes
  its 27 members as `rerio-pytorch-20261128`, with HTTPS URLs, exact byte sizes
  and SHA256 for both files. These are TAFFISH measurements of the official
  files, not an upstream signed checksum. A changed remote file fails closed;
  adopting changed bytes requires a new reviewed catalog. Only explicitly
  selected members are installed, never the entire family by default.

Each selected external member consists of both PyTorch files. Check its complete
trusted inventory before use; directory existence alone is not integrity.
The upstream runner does not authenticate arbitrary external model files or
guarantee early rejection before writing an output directory. Never load an
untrusted checkpoint. Missing resources do not trigger a TAFFISH network fallback.

### Explicit model preparation

No network is used unless `--allow-network` is supplied. Review the separate
ONT model terms below first. Choose the model for your sequencing/basecalling
data; the example is not a scientific recommendation. Personal installation:

```sh
MODEL=r1041_e82_400bps_hac_v600
MODEL_PARENT="$HOME/.local/share/taffish/models/clair3"
mkdir -p "$MODEL_PARENT"
taf-clair3 clair3-models --list
taf-clair3 clair3-models --model "$MODEL" --dry-run
TAFFISH_CLAIR3_MODEL_AUTO_MOUNT=0 TAFFISH_CLAIR3_MODEL_INSTALL_ROOT="$MODEL_PARENT" taf-clair3 clair3-models --model "$MODEL" --allow-network
TAFFISH_CLAIR3_MODEL_AUTO_MOUNT=0 TAFFISH_CLAIR3_MODEL_INSTALL_ROOT="$MODEL_PARENT" taf-clair3 clair3-models --verify
```

The default helper root is `/model-install/rerio-pytorch-20261128`, backed by
the explicitly supplied host parent. `--model-root` can select another persistent
container-visible root. `--model ID` is repeatable. For offline transport, use
`--archive-dir DIR` containing both original `.pt` files (one selected member per
invocation); the same size/SHA256 checks apply. `--recipe FILE` accepts an explicit
two-file fixed recipe in the `--list` format for trusted independently obtained
models. A recipe using a catalog ID must exactly match that catalog entry.
Integrity is not evidence that an arbitrary checkpoint is safe or compatible.

Administrators can install once for authorized users by running the same helper
as the owner of a site parent. For example, from an administrator shell with
`taf-clair3` and a supported engine available:

```sh
MODEL=r1041_e82_400bps_hac_v600
install -d -m 0755 /usr/local/share/taffish/models/clair3
TAFFISH_CLAIR3_MODEL_AUTO_MOUNT=0 TAFFISH_CLAIR3_MODEL_INSTALL_ROOT=/usr/local/share/taffish/models/clair3 taf-clair3 clair3-models --model "$MODEL" --allow-network
# Alternative site parent: /opt/taffish/models/clair3 (create it with mode 0755).
```

New resource directories are 0755 and files 0644, owned by the invoking user;
the adjacent cache is private 0700. Do not make the site root writable by ordinary
consumers. Ordinary users reuse the administrator-installed model library read-only.
Existing parent permissions are not changed. The host parent must be visible to
Docker/Podman/Apptainer; choose the backend using
`TAFFISH_CONTAINER_BACKEND=docker`, `podman`, or `apptainer` on these commands.

The helper verifies **every installed member** before reusing or adding one.
Each immutable member has its recipe, source/license notices, file inventory
and a READY digest. It uses an exclusive claim, resumable SHA256-named cache,
bounded HTTPS retries, staged validation and no-replace publication. Space is
checked for source cache plus staged model plus 64 MiB. An intact member is an
idempotent no-op. `--force` only resets invalid/partial selected cache files;
it never deletes/replaces an installed member, an old staging directory or a lock.
Corrupt installed members must be inspected and moved aside by their owner,
or use a new root. An interrupted download retains its partial for retry.
After an uncatchable crash, inspect `install.active` and confirm no installer
is active before manually moving that stale claim aside. Old recovery data is
not automatically removed. Successful caches are retained for offline reuse.

### Read-only discovery and manual bindings

Automatic discovery requires host Python 3 and applies the same whole-library
validator as the installer. Priority is explicit `TAFFISH_CLAIR3_MODEL_PATH`, then
`$HOME/.local/share/taffish/models/clair3/rerio-pytorch-20261128`,
`/usr/local/share/taffish/models/clair3/rerio-pytorch-20261128`, then
`/opt/taffish/models/clair3/rerio-pytorch-20261128`. A valid root symlink is resolved
physically; an empty override, dangling link or corrupt higher-priority root
fails rather than falling back. The whole selected root is mounted read-only at
`/clair3-models`; users still pass `--model_path /clair3-models/<model-id>`.
No per-member cross-root search or implicit download occurs. Missing members
fail; use an explicit override to choose another prepared root. Set
`TAFFISH_CLAIR3_MODEL_AUTO_MOUNT=0` during preparation or to disable discovery.
Without host Python, disable discovery, run `clair3-models --verify` inside the
container on an explicit binding, then use the manual model path below.

```sh
TAFFISH_CONTAINER_BACKEND=docker taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform ont --model_path /clair3-models/r1041_e82_400bps_hac_v600 --output calls
TAFFISH_CONTAINER_BACKEND=podman taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform ont --model_path /clair3-models/r1041_e82_400bps_hac_v600 --output calls
TAFFISH_CONTAINER_BACKEND=apptainer taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform ont --model_path /clair3-models/r1041_e82_400bps_hac_v600 --output calls
```

Set `MODELS` to an existing absolute model directory with a simple physical path.
For a symbolic link, resolve it first with `cd "$MODELS" && pwd -P`; the target
must be visible to the chosen engine. Bind the whole reference directory too
when it is outside the current project, so associated indexes remain visible.

```sh
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-v $MODELS:/shared-model:ro" taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform ont --model_path /shared-model --output calls
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-v $MODELS:/shared-model:ro" taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform ont --model_path /shared-model --output calls
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind $MODELS:/shared-model:ro" taf-clair3 --bam_fn sample.bam --ref_fn ref.fa --threads 8 --platform ont --model_path /shared-model --output calls
```

Automatic model bindings support paths containing spaces, but the upstream
analysis pipeline still has the simple input/output path restriction above.
Colons/commas in resource mount paths are unsupported. A manual project model
does not need the managed-library metadata; it remains the caller's responsibility.
Production/site deployment and scientific suitability are not implied by tiny
shared-root, interruption, write-rejection or checksum tests. Validation status
for this candidate is recorded below; no full scientific benchmark is claimed.

## License and citation

TAFFISH packaging/docs are Apache-2.0. Clair3 software is BSD-3-Clause;
`/opt/clair3/share/licenses/Clair3.LICENSE.md` is retained.
Dependencies keep their original notices. The software license must not be
assumed to cover all model weights.

Rerio-derived ONT models originate from [nanoporetech/rerio](https://github.com/nanoporetech/rerio).
Its [ONT Public License v2.0](https://github.com/nanoporetech/rerio/blob/46cfc0c4cd5e6d60cd47512f6b0a7b52c06cda03/LICENSE.txt)
limits its grant to Research Purposes and Nanopore Data, with its notice and
redistribution conditions. It is not unrestricted BSD/Apache licensing.
The full text is retained in `docker/RERIO-LICENSE.txt` and the image's licenses
directory; the model conversion is attributed to upstream Clair3. Check the
terms applicable to your intended use and source weights; this wrapper grants
no additional model rights. HKU-provided models remain attributed to the
official Clair3 distribution.

Cite Zheng et al., “Symphonizing pileup and full-alignment for deep learning-based
long-read variant calling”, and the mode-specific references in the
[upstream citation guidance](https://github.com/HKU-BAL/Clair3#citation).

## Validation status

Native Linux amd64 construction and real-wrapper acceptance passed on xjp with
Docker, Podman and Apptainer. The same final image passed 135 independent exact
smoke commands (54 Docker, 54 Podman, 27 SIF) and 207 wrapper invocations.
Docker/Podman include ordinary-user, capability-restricted read-only checks;
Apptainer uses its own read-only SIF. Wrapper checks cover nonempty calls,
phasing, CRAM, dwell-time input, corrupt/missing inputs and interrupted-run
recovery. Each backend also passed 32 real installer process scenarios covering
interruption, recovery, idempotence and preservation of existing resources.

The representative external model was installed through HTTPS with range-resume
on Docker and from the same verified offline files on Podman/Apptainer; all
three performed shared-model inference and write rejection. Independent users
also passed read-only consumption. Site-path precedence was checked in isolated
contract paths, not by installing a production system-wide model library.
All 54 catalog source files were hashed, but scientific suitability of all
27 members was not benchmarked. No production or clinical accuracy is implied.

The final amd64 image is 2,192,802,404 bytes (about 2.19 GB), versus
4,180,754,766 bytes for the official source image. All bundled model files and
4,322 retained upstream/model files are byte-identical; build-only material was
removed. Dockerfile checks remain lightweight, without model inference or full
analysis at build time. The source PAR regression remains an explicit accepted
upstream limitation, not a passing test. Manual publication must retain the
scope and warning above; publication and its CI/registry checks are separate.
