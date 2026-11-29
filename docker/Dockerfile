# The digest fixes the official CPU runtime, native components and model bytes.
# Registry removal can break rebuilds: restore the same verified image archive;
# adopting a new digest is an update requiring license and runtime revalidation.
FROM hkubal/clair3:v2.0.6@sha256:90b598bf94858948e3de4f51b1cafdf389f18e8e0e14a8fd871c49823749f2d0 AS upstream

# Debian's tag and active APT repositories can change independently of Clair3.
# On fetch failure, diagnose availability first; do not bypass verification or
# silently relock dependencies. A new base/package set needs a new validation.
FROM debian:13-slim AS base

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

ENV DEBIAN_FRONTEND=noninteractive
ENV CONDA_PREFIX=/opt/conda/envs/clair3_v2
ENV CONDA_DEFAULT_ENV=clair3_v2
ENV PATH=/opt/conda/envs/clair3_v2/bin:/opt/bin:/usr/local/bin:/usr/bin:/bin
ENV PYTHONDONTWRITEBYTECODE=1

RUN set -eux; \
    apt-get -o Acquire::Retries=5 update; \
    apt-get -o Acquire::Retries=5 install -y --no-install-recommends \
      bash \
      ca-certificates \
      coreutils \
      curl \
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
      'Clair3 2.0.6 packaged for TAFFISH from the fixed official hkubal/clair3:v2.0.6 CPU image.' \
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

COPY docker/clair3-check.py /opt/clair3/share/testdata/clair3-check.py
COPY docker/RERIO-LICENSE.txt /opt/clair3/share/licenses/RERIO-LICENSE.txt
COPY src/resource_validation.py src/resource_catalog.json docker/RERIO-LICENSE.txt /opt/clair3/share/
COPY docker/clair3-models /usr/local/bin/clair3-models
COPY docker/test-resources.py docker/resource_fixture.py /opt/clair3/share/testdata/

# Keep model inference and end-to-end calling out of the build gate. They are
# exercised by offline runtime smoke and the real-wrapper acceptance matrix.
RUN set -eux; \
    chmod 0755 /opt/clair3 /opt/clair3/share /usr/local/bin/clair3-models; \
    chmod 0644 /opt/clair3/share/resource_validation.py /opt/clair3/share/resource_catalog.json /opt/clair3/share/RERIO-LICENSE.txt; \
    clair3-models --help; \
    chmod 0755 /opt/clair3/share/testdata/clair3-check.py; \
    python3 /opt/clair3/share/testdata/clair3-check.py buildtime; \
    python3 /opt/clair3/share/testdata/clair3-check.py inventory; \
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
