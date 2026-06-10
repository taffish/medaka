ARG MEDAKA_VERSION=2.2.2
ARG PYABPOA_VERSION=1.5.6
ARG TORCH_VERSION=2.9.1+cpu
ARG DEBIAN_MIRROR=http://deb.debian.org/debian
ARG DEBIAN_SECURITY_MIRROR=http://deb.debian.org/debian-security
ARG PIP_INDEX_URL=https://pypi.org/simple
ARG PYTORCH_CPU_INDEX_URL=https://download.pytorch.org/whl/cpu

FROM python:3.12-slim-bookworm AS builder

ARG MEDAKA_VERSION
ARG PYABPOA_VERSION
ARG TORCH_VERSION
ARG DEBIAN_MIRROR
ARG DEBIAN_SECURITY_MIRROR
ARG PIP_INDEX_URL
ARG PYTORCH_CPU_INDEX_URL

ENV DEBIAN_FRONTEND=noninteractive
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DEFAULT_TIMEOUT=180
ENV PIP_RETRIES=5
ENV PIP_INDEX_URL=${PIP_INDEX_URL}
ENV PYTHONNOUSERSITE=1
ENV OMP_NUM_THREADS=1
ENV OPENBLAS_NUM_THREADS=1
ENV SSE2=1

RUN set -eux; \
    sed -i \
      -e "s|http://deb.debian.org/debian-security|${DEBIAN_SECURITY_MIRROR}|g" \
      -e "s|http://deb.debian.org/debian|${DEBIAN_MIRROR}|g" \
      /etc/apt/sources.list.d/debian.sources; \
    for attempt in 1 2 3; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            bash \
            build-essential \
            ca-certificates \
            zlib1g-dev; then \
        break; \
      fi; \
      if [ "$attempt" = "3" ]; then exit 1; fi; \
      apt-get clean; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    python -m venv /opt/medaka; \
    /opt/medaka/bin/python -m pip install --upgrade pip setuptools wheel; \
    /opt/medaka/bin/python -m pip install --index-url "${PYTORCH_CPU_INDEX_URL}" "torch==${TORCH_VERSION}"; \
    printf "torch==%s\n" "${TORCH_VERSION}" > /tmp/medaka-constraints.txt; \
    /opt/medaka/bin/python -m pip install -c /tmp/medaka-constraints.txt "medaka==${MEDAKA_VERSION}"; \
    /opt/medaka/bin/python -m pip install "pyabpoa==${PYABPOA_VERSION}"; \
    /opt/medaka/bin/python -m pip check; \
    mkdir -p /opt/medaka/share/doc/medaka; \
    /opt/medaka/bin/python -m pip freeze --all > /opt/medaka/share/doc/medaka/requirements.freeze.txt; \
    printf "%s\n" "${MEDAKA_VERSION}" > /opt/medaka/share/doc/medaka/VERSION; \
    rm -f /tmp/medaka-constraints.txt

FROM python:3.12-slim-bookworm

ARG MEDAKA_VERSION
ARG DEBIAN_MIRROR
ARG DEBIAN_SECURITY_MIRROR

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONNOUSERSITE=1
ENV OMP_NUM_THREADS=1
ENV OPENBLAS_NUM_THREADS=1

RUN set -eux; \
    sed -i \
      -e "s|http://deb.debian.org/debian-security|${DEBIAN_SECURITY_MIRROR}|g" \
      -e "s|http://deb.debian.org/debian|${DEBIAN_MIRROR}|g" \
      /etc/apt/sources.list.d/debian.sources; \
    for attempt in 1 2 3; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            bash \
            bcftools \
            ca-certificates \
            libgomp1 \
            libstdc++6 \
            minimap2 \
            samtools \
            tabix; then \
        break; \
      fi; \
      if [ "$attempt" = "3" ]; then exit 1; fi; \
      apt-get clean; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/medaka /opt/medaka

ENV PATH=/opt/medaka/bin:${PATH}
ENV MEDAKA_HOME=/opt/medaka

RUN set -eux; \
    mkdir -p /usr/local/lib/python3.12/site-packages; \
    printf "/opt/medaka/lib/python3.12/site-packages\n" > /usr/local/lib/python3.12/site-packages/taffish-medaka.pth; \
    for exe in \
      medaka \
      medaka_consensus \
      medaka_consensus_joint \
      medaka_variant \
      medaka_counts \
      medaka_data_path \
      medaka_version_report \
      mini_align; do \
      ln -sf "/opt/medaka/bin/${exe}" "/usr/local/bin/${exe}"; \
    done

RUN set -eux; \
    test "$(python -c 'import medaka; print(medaka.__version__)')" = "${MEDAKA_VERSION}"; \
    medaka --version 2>&1 | grep -F "${MEDAKA_VERSION}" >/dev/null; \
    python -c 'import medaka, torch, pysam, mappy, spoa, parasail, pyabpoa; print(medaka.__version__)' | grep -Fx "${MEDAKA_VERSION}" >/dev/null; \
    python -c 'import torch; assert not torch.cuda.is_available(); print(torch.__version__)' | grep -F "+cpu" >/dev/null; \
    medaka --help 2>&1 | grep -F "usage: medaka" >/dev/null; \
    medaka tools list_models 2>&1 | grep -F "Available:" >/dev/null; \
    data="$(medaka_data_path)"; \
    test -d "$data"; \
    find "$data" -name '*_model_pt.tar.gz' | grep -F "_model_pt.tar.gz" >/dev/null; \
    medaka_version_report >/tmp/taf-medaka-version-report.txt 2>&1; \
    rm -f /tmp/taf-medaka-version-report.txt; \
    command -v medaka_consensus >/dev/null; \
    command -v medaka_variant >/dev/null; \
    command -v medaka_consensus_joint >/dev/null; \
    command -v mini_align >/dev/null; \
    command -v samtools >/dev/null; \
    command -v minimap2 >/dev/null; \
    command -v bcftools >/dev/null; \
    command -v bgzip >/dev/null; \
    command -v tabix >/dev/null

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=medaka
