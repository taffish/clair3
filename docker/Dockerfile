FROM hkubal/clair3:v2.0.2@sha256:14796ed1c93367d352d7f421e9689fb3bec4b6b7d12979c5387ed65ffe3b641e AS upstream

FROM debian:13-slim AS base

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

ENV DEBIAN_FRONTEND=noninteractive
ENV CONDA_PREFIX=/opt/conda/envs/clair3_v2
ENV CONDA_DEFAULT_ENV=clair3_v2
ENV PATH=/opt/conda/envs/clair3_v2/bin:/opt/bin:/usr/local/bin:/usr/bin:/bin

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      bash \
      ca-certificates \
      coreutils \
      findutils \
      gawk \
      grep \
      gzip \
      procps \
      sed \
      tar; \
    rm -rf /var/lib/apt/lists/*

FROM base AS runtime-pruned

COPY --from=upstream /opt/conda/envs/clair3_v2 /opt/conda/envs/clair3_v2
COPY --from=upstream /opt/bin /opt/bin
COPY --from=upstream /opt/models /opt/models

RUN set -eux; \
    mkdir -p /opt/clair3/share/doc/clair3 /opt/clair3/share/licenses /opt/clair3/share/testdata; \
    cp /opt/bin/README.md /opt/clair3/share/doc/clair3/README.md; \
    cp /opt/bin/LICENSE.md /opt/clair3/share/licenses/Clair3.LICENSE.md; \
    printf '%s\n' \
      'Clair3 2.0.2 packaged for TAFFISH from the official hkubal/clair3:v2.0.2 CPU image.' \
      'The final image keeps the Clair3 CPU runtime and bundled /opt/models pre-trained PyTorch models.' \
      > /opt/clair3/share/doc/README.taffish.txt; \
    chmod 0755 /opt/bin/run_clair3.sh /opt/bin/run_clair3.py /opt/bin/clair3.py; \
    rm -f /opt/bin/libclair3.o /opt/bin/libclair3.c /opt/bin/libhts.a; \
    rm -rf /opt/conda/envs/clair3_v2/include; \
    rm -rf /opt/conda/envs/clair3_v2/x86_64-conda-linux-gnu; \
    rm -rf /opt/conda/envs/clair3_v2/libexec; \
    rm -rf /opt/conda/envs/clair3_v2/lib/gcc; \
    rm -rf /opt/conda/envs/clair3_v2/man; \
    rm -rf /opt/conda/envs/clair3_v2/share/man; \
    rm -rf /opt/conda/envs/clair3_v2/share/doc; \
    rm -rf /opt/conda/envs/clair3_v2/share/info; \
    rm -rf /opt/conda/envs/clair3_v2/lib/pkgconfig; \
    rm -rf /opt/conda/envs/clair3_v2/lib/cmake; \
    rm -rf /opt/conda/envs/clair3_v2/lib/python3.11/site-packages/torch/include; \
    rm -rf /opt/conda/envs/clair3_v2/lib/python3.11/site-packages/torch/test; \
    rm -rf /opt/conda/envs/clair3_v2/lib/python3.11/site-packages/pysam/include; \
    find /opt/conda/envs/clair3_v2 -type f \( -name '*.a' -o -name '*.pyc' \) -delete; \
    find /opt/conda/envs/clair3_v2 /opt/bin -type d -name '__pycache__' -prune -exec rm -rf '{}' +

FROM base

COPY --from=runtime-pruned /opt/conda/envs/clair3_v2 /opt/conda/envs/clair3_v2
COPY --from=runtime-pruned /opt/bin /opt/bin
COPY --from=runtime-pruned /opt/models /opt/models
COPY --from=runtime-pruned /opt/clair3 /opt/clair3

COPY docker/clair3-smoke.sh /opt/clair3/share/testdata/clair3-smoke.sh

RUN set -eux; \
    chmod 0755 /opt/clair3/share/testdata/clair3-smoke.sh; \
    run_clair3.sh -v 2>&1 | grep -Fx "Clair3 v2.0.2" >/dev/null; \
    run_clair3.sh --help 2>&1 | grep -F -- "--bam_fn" >/dev/null; \
    run_clair3.sh --help 2>&1 | grep -F -- "--model_path" >/dev/null; \
    for exe in run_clair3.sh python3 pypy3 samtools whatshap longphase parallel pigz bgzip tabix bash; do \
      command -v "$exe" >/dev/null; \
    done; \
    /opt/clair3/share/testdata/clair3-smoke.sh helpers; \
    /opt/clair3/share/testdata/clair3-smoke.sh models; \
    /opt/clair3/share/testdata/clair3-smoke.sh empty-call; \
    for bin in /opt/bin/libclair3.so /opt/bin/preprocess/realign/realigner /opt/bin/preprocess/realign/debruijn_graph "$(command -v samtools)" /opt/bin/longphase; do \
      ldd "$bin" > /tmp/clair3.ldd 2>/tmp/clair3.ldd.err || cat /tmp/clair3.ldd.err; \
      if grep -F "not found" /tmp/clair3.ldd /tmp/clair3.ldd.err; then exit 1; fi; \
    done; \
    test ! -e /opt/conda/envs/clair3_v2/x86_64-conda-linux-gnu; \
    test ! -e /opt/conda/envs/clair3_v2/libexec; \
    test ! -e /opt/conda/envs/clair3_v2/lib/gcc; \
    test ! -e /opt/conda/envs/clair3_v2/lib/python3.11/site-packages/torch/include; \
    test ! -e /opt/conda/envs/clair3_v2/lib/python3.11/site-packages/torch/test; \
    test ! -e /opt/conda/envs/clair3_v2/lib/python3.11/site-packages/pysam/include; \
    rm -rf /tmp/taf-clair3-* /tmp/clair3.ldd /tmp/clair3.ldd.err /root/.cache; \
    find /opt/conda/envs/clair3_v2 -type f -name '*.pyc' -delete; \
    find /opt/conda/envs/clair3_v2 /opt/bin -type d -name '__pycache__' -prune -exec rm -rf '{}' +

WORKDIR /data

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=clair3
