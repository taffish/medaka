# The base is fixed; Debian repositories remain live upstream services.
# URL/hash locks guarantee artifact identity, not permanent upstream availability.
# A later rebuild may receive newer Debian revisions or fail on removed artifacts.
FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS builder
ARG TARGETARCH
ENV DEBIAN_FRONTEND=noninteractive PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_CACHE_DIR=1 \
    PIP_DEFAULT_TIMEOUT=180 PIP_RETRIES=5 PYTHONDONTWRITEBYTECODE=1
RUN apt-get -o Acquire::Retries=3 update \
 && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
      build-essential curl ca-certificates zlib1g-dev libbz2-dev liblzma-dev libcurl4-openssl-dev libdeflate-dev \
 && rm -rf /var/lib/apt/lists/*
COPY docker/*requirements-*.txt /locks/
RUN set -eu; \
    case "$TARGETARCH" in amd64) export SSE2=1 ;; arm64) ;; *) exit 2 ;; esac; \
    python -m venv /opt/medaka; \
    /opt/medaka/bin/python -m pip --isolated install --timeout 180 --retries 5 --no-deps --require-hashes \
      -r "/locks/build-requirements-$TARGETARCH.txt"; \
    /opt/medaka/bin/python -m pip --isolated install --timeout 180 --retries 5 --no-deps --no-build-isolation --require-hashes \
      -r "/locks/requirements-$TARGETARCH.txt"; \
    /opt/medaka/bin/python -m pip check
# Medaka calls bcftools sort. Preserve 1.16 from its fixed official archive,
# disabling optional GSL (which changes bcftools from its MIT option to GPL).
ADD --checksum=sha256:90bf647c9ad79e10a243b8058c873de057fd7012e250d5ae6574839787a2ecd6 \
    https://github.com/samtools/bcftools/releases/download/1.16/bcftools-1.16.tar.bz2 /tmp/bcftools.tar.bz2
RUN set -eu; \
    mkdir /tmp/bcftools; tar -xjf /tmp/bcftools.tar.bz2 -C /tmp/bcftools --strip-components=1; \
    cd /tmp/bcftools; \
    ./configure --prefix=/opt/medaka --disable-libgsl --disable-bcftools-plugins; \
    make -j2; install -m 755 bcftools /opt/medaka/bin/bcftools; \
    mkdir -p /opt/medaka/share/doc/bcftools; \
    cp LICENSE /opt/medaka/share/doc/bcftools/LICENSE; \
    cp htslib-1.16/LICENSE /opt/medaka/share/doc/bcftools/HTSLIB-LICENSE; \
    printf '%s\n' 'bcftools 1.16; --disable-libgsl --disable-bcftools-plugins' \
      'Source: https://github.com/samtools/bcftools/releases/download/1.16/bcftools-1.16.tar.bz2' \
      'SHA256: 90bf647c9ad79e10a243b8058c873de057fd7012e250d5ae6574839787a2ecd6' \
      > /opt/medaka/share/doc/bcftools/BUILD.txt

FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
ENV DEBIAN_FRONTEND=noninteractive PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 \
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
    PATH=/opt/medaka/bin:${PATH} MEDAKA_HOME=/opt/medaka \
    TAFFISH_ENV=TAFFISH TAFFISH_NAME=medaka
RUN apt-get -o Acquire::Retries=3 update \
 && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
      bash curl ca-certificates libgomp1 libstdc++6 libbz2-1.0 liblzma5 libcurl4 libdeflate0 \
      minimap2 samtools tabix \
 && rm -rf /var/lib/apt/lists/*
COPY --from=builder /opt/medaka /opt/medaka
COPY --from=builder /locks /opt/medaka/share/doc/medaka/locks
COPY LICENSE /opt/medaka/share/doc/medaka/TAFFISH-LICENSE
COPY docker/DEPENDENCY-NOTICES.txt /opt/medaka/share/doc/medaka/DEPENDENCY-NOTICES.txt
COPY src/resource_validation.py src/resource_catalog.json src/MEDAKA-LICENSE.txt /opt/medaka/share/taffish/
COPY docker/medaka-models docker/resource_fixture.py docker/test-resources.py docker/test-resource-safety.py \
     docker/taf-medaka-smoke /opt/medaka/share/taffish/
COPY docker/fixture/ /opt/medaka/share/taffish/fixture/
COPY docker/taffish_medaka_resources.py /opt/medaka/lib/python3.12/site-packages/
COPY docker/patch-resource-resolution.py /opt/medaka/share/taffish/
RUN set -eu; \
    /opt/medaka/bin/python /opt/medaka/share/taffish/patch-resource-resolution.py \
      /opt/medaka/lib/python3.12/site-packages/medaka/models.py \
      /opt/medaka/share/doc/medaka/resource-resolution.patch; \
    cp /opt/medaka/share/taffish/MEDAKA-LICENSE.txt /opt/medaka/share/doc/medaka/LICENSE; \
    /opt/medaka/bin/python -m pip freeze --all > /opt/medaka/share/doc/medaka/requirements.freeze.txt; \
    dpkg-query -W > /opt/medaka/share/doc/medaka/debian-packages.txt; \
    chmod 755 /opt/medaka/share/taffish/medaka-models /opt/medaka/share/taffish/taf-medaka-smoke; \
    printf '%s\n' /opt/medaka/lib/python3.12/site-packages > /usr/local/lib/python3.12/site-packages/taffish-medaka.pth; \
    for exe in medaka medaka_consensus medaka_consensus_joint medaka_variant medaka_counts medaka_data_path medaka_version_report mini_align bcftools; do \
      ln -s "/opt/medaka/bin/$exe" "/usr/local/bin/$exe"; \
    done; \
    ln -s /opt/medaka/share/taffish/medaka-models /usr/local/bin/medaka-models; \
    ln -s /opt/medaka/share/taffish/taf-medaka-smoke /usr/local/bin/taf-medaka-smoke
# Build gates cover deterministic identity/imports/entry points only.
# Inference and transaction/race tests run after build on native backends;
# no QEMU-sensitive numerical or timing assertions are build requirements.
RUN /opt/medaka/bin/python -c "import medaka, torch, pysam, mappy, spoa, parasail, pyabpoa; assert medaka.__version__ == '2.3.0'; assert torch.__version__ == '2.9.1+cpu' and torch.version.cuda is None" \
 && /opt/medaka/bin/python -m pip check \
 && medaka --help >/dev/null \
 && medaka-models --help >/dev/null
WORKDIR /tmp
