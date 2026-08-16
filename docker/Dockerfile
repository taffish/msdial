ARG DEBIAN_IMAGE=debian:12-slim

FROM ${DEBIAN_IMAGE} AS assets

ARG MSDIAL_VERSION=5.5.260323
ARG MSDIAL_TAG=MSDIAL-v5.5.260323
ARG MSDIAL_COMMIT=4a9b5cd8f572261bd7ed4ad148cd285f4a63eb6d
ARG MSDIAL_ASSET=MSDIAL.console.v5.5.260323-linux-net8.zip
ARG MSDIAL_ASSET_SHA256=05d7b8a08acf3a4fdb61fcfd6d315764a36dc2afba51fae935971a43c01a3681
ARG MSDIAL_LGPL_SHA256=e2ca10131fd4dcc6b328abc06d12224b5189741de6d01e3a9cb7d5b88dda8306
ARG MSDIAL_README_SHA256=a97e15045dfe8f88ee8ebba05e2b6ea9d669acfd127f1d843254cbd407abaa33
ARG MSDIAL_THIRD_PARTY_SHA256=73d8904301e725571c2e6d963b2b5102630ff676f3145234b0d898d5c612414c

ENV DEBIAN_FRONTEND=noninteractive

RUN set -eux; \
    test "$(dpkg --print-architecture)" = amd64; \
    for attempt in 1 2 3 4 5 6; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            binutils \
            ca-certificates \
            curl \
            unzip; then \
        break; \
      fi; \
      if [ "$attempt" = 6 ]; then exit 1; fi; \
      apt-get clean; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    asset_url="https://github.com/systemsomicslab/MsdialWorkbench/releases/download/${MSDIAL_TAG}/${MSDIAL_ASSET}"; \
    curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /tmp/msdial.zip "$asset_url"; \
    echo "${MSDIAL_ASSET_SHA256}  /tmp/msdial.zip" | sha256sum -c -; \
    mkdir -p /opt/msdial; \
    unzip_status=0; \
    unzip -q /tmp/msdial.zip -d /opt/msdial || unzip_status=$?; \
    test "$unzip_status" -le 1; \
    test -f /opt/msdial/MSDIALCUI; \
    test -f /opt/msdial/MSDIALCUI.deps.json; \
    test -f /opt/msdial/RawDataHandler-Vendor-UnSupported.dll; \
    chmod 0755 /opt/msdial/MSDIALCUI /opt/msdial/*.so /opt/msdial/createdump; \
    grep -F 'RawDataHandler-Vendor-UnSupported' /opt/msdial/MSDIALCUI.deps.json >/dev/null; \
    mkdir -p /opt/msdial/share/doc/msdial /opt/msdial/share/provenance; \
    for file in LGPL.txt README.md THIRD-PARTY-LICENSE-README.md; do \
      curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
        -o "/opt/msdial/share/doc/msdial/${file}" \
        "https://raw.githubusercontent.com/systemsomicslab/MsdialWorkbench/${MSDIAL_COMMIT}/${file}"; \
    done; \
    echo "${MSDIAL_LGPL_SHA256}  /opt/msdial/share/doc/msdial/LGPL.txt" | sha256sum -c -; \
    echo "${MSDIAL_README_SHA256}  /opt/msdial/share/doc/msdial/README.md" | sha256sum -c -; \
    echo "${MSDIAL_THIRD_PARTY_SHA256}  /opt/msdial/share/doc/msdial/THIRD-PARTY-LICENSE-README.md" | sha256sum -c -; \
    strip --strip-unneeded /opt/msdial/SQLite.Interop.dll; \
    rm -rf \
      /opt/msdial/NCDK.xml \
      /opt/msdial/createdump \
      /opt/msdial/libcoreclrtraceptprovider.so \
      /opt/msdial/libmscordaccore.so \
      /opt/msdial/libmscordbi.so \
      /opt/msdial/x64 \
      /tmp/msdial.zip; \
    printf '%s\n' \
      "upstream_repo=https://github.com/systemsomicslab/MsdialWorkbench" \
      "upstream_tag=${MSDIAL_TAG}" \
      "upstream_commit=${MSDIAL_COMMIT}" \
      "upstream_version=${MSDIAL_VERSION}" \
      "release_asset=${asset_url}" \
      "release_asset_sha256=${MSDIAL_ASSET_SHA256}" \
      "release_asset_created_at=2026-04-21T07:41:22Z" \
      "release_asset_updated_at=2026-04-21T07:41:27Z" \
      "release_assembly_license=CC-BY-4.0" \
      "source_license=LGPL-3.0" \
      "runtime=.NET 8 self-contained linux-x64" \
      "raw_data_handler=RawDataHandler-Vendor-UnSupported" \
      "native_platform=linux/amd64" \
      "scope=official Linux console release asset" \
      "gui_boundary=official GUI is Windows-only WPF and is not included" \
      "pruned=Windows-only libinchi.dll, XML API docs, createdump, trace provider, and debugger-interface libraries" \
      "runtime_binary_sha256=$(sha256sum /opt/msdial/MSDIALCUI | awk '{print $1}')" \
      > /opt/msdial/share/provenance/source.txt

FROM ${DEBIAN_IMAGE}

LABEL org.opencontainers.image.title="msdial" \
      org.opencontainers.image.description="TAFFISH wrapper for the official MS-DIAL Linux console runtime" \
      org.opencontainers.image.source="https://github.com/systemsomicslab/MsdialWorkbench" \
      org.opencontainers.image.version="5.5.260323" \
      org.opencontainers.image.licenses="CC-BY-4.0"

ARG MSDIAL_VERSION=5.5.260323
ARG MSDIAL_COMMIT=4a9b5cd8f572261bd7ed4ad148cd285f4a63eb6d
ARG MSDIAL_ASSET_SHA256=05d7b8a08acf3a4fdb61fcfd6d315764a36dc2afba51fae935971a43c01a3681

ENV DEBIAN_FRONTEND=noninteractive

RUN set -eux; \
    test "$(dpkg --print-architecture)" = amd64; \
    for attempt in 1 2 3 4 5 6; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            bash \
            ca-certificates \
            coreutils \
            grep \
            libicu72 \
            libssl3 \
            libstdc++6 \
            zlib1g; then \
        break; \
      fi; \
      if [ "$attempt" = 6 ]; then exit 1; fi; \
      apt-get clean; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

COPY --from=assets /opt/msdial /opt/msdial
COPY docker/msdial-smoke /usr/local/bin/msdial-smoke
COPY docker/testdata /opt/msdial/share/testdata

RUN set -eux; \
    chmod 0755 /usr/local/bin/msdial-smoke; \
    ln -s /opt/msdial/MSDIALCUI /usr/local/bin/MSDIALCUI; \
    ln -s /opt/msdial/MSDIALCUI /usr/local/bin/msdial; \
    dpkg-query -W -f='${Package}\t${Version}\t${Installed-Size}\n' \
      > /opt/msdial/share/provenance/debian-packages.tsv; \
    command -v MSDIALCUI >/dev/null; \
    command -v msdial >/dev/null; \
    grep -Fx "upstream_commit=${MSDIAL_COMMIT}" /opt/msdial/share/provenance/source.txt >/dev/null; \
    grep -Fx "release_asset_sha256=${MSDIAL_ASSET_SHA256}" /opt/msdial/share/provenance/source.txt >/dev/null; \
    msdial-smoke identity; \
    msdial-smoke core

ENV PATH=/opt/msdial:${PATH} \
    TAFFISH_ENV=TAFFISH \
    TAFFISH_NAME=msdial \
    TAFFISH_VERSION=${MSDIAL_VERSION} \
    TAFFISH_RELEASE=1

WORKDIR /work
