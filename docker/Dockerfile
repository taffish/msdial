# Immutable Microsoft base identities; if a registry drops a digest, verify the
# replacement in a new release. Do not fall back to a floating tag.
ARG SDK_IMAGE=mcr.microsoft.com/dotnet/sdk:8.0-bookworm-slim@sha256:f7e28a0a3f6f9235929ec19274fd0ddf8534e9159f99fac602ac73304f1ce99f
ARG RUNTIME_IMAGE=mcr.microsoft.com/dotnet/runtime:8.0-bookworm-slim@sha256:67e16b7d568208713e05db7f7bcc81827679a636222160bf57bb148acd23622e
FROM --platform=$BUILDPLATFORM $SDK_IMAGE AS build
ARG TARGETARCH
ARG MSDIAL_COMMIT=b0305d327c9b77816496c8bcc2bfdb7f259f6b97
ARG SOURCE_SHA256=ff2e37b81a4e8158380b29379cc16534fee3f213679e9bbf1ccd2cc82f8a497b
ARG LINUX_SHA256=ff677bf9ff5d2193f46422b0edaaa7ed00a68c139adc9d94fdbaaf0c44e4b011
ENV DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
WORKDIR /build/source
# Debian APT metadata and mirrors are live even with a pinned base. Retest a
# replacement as a new release; never remove dependencies to hide a fetch error.
RUN test "$TARGETARCH" = amd64 && apt-get -o Acquire::Retries=3 update \
    && apt-get -o Acquire::Retries=3 install -y --no-install-recommends python3 curl git ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY docker/NuGet.Config docker/msdial-cli-input.patch docker/package-release.py /build/
# GitHub may withdraw assets. Verify both immutable inputs before using them;
# never silently substitute main, latest, an older reader or a different asset.
RUN curl -fLsS --retry 3 --connect-timeout 20 "https://codeload.github.com/systemsomicslab/MsdialWorkbench/tar.gz/$MSDIAL_COMMIT" -o /build/msdial-source.tar.gz \
    && curl -fLsS --retry 3 --connect-timeout 20 "https://github.com/systemsomicslab/MsdialWorkbench/releases/download/MSDIAL-v5.5.261105/MSDIAL.console.v5.5.261105-linux-net8.zip" -o /build/linux.zip \
    && printf '%s  %s\n' "$SOURCE_SHA256" /build/msdial-source.tar.gz "$LINUX_SHA256" /build/linux.zip | sha256sum -c - \
    && tar -xzf /build/msdial-source.tar.gz --strip-components=1 \
    && python3 -m zipfile -e /build/linux.zip /build/official \
    && git apply --check /build/msdial-cli-input.patch && git apply /build/msdial-cli-input.patch
# Never resolve a scientific package from NuGet or stamp a substitute build date.
# Use the official app libraries as references; only build the CLI project.
RUN --network=none python3 /build/package-release.py references /build/official /build/references.targets \
    && dotnet build tests/MSDIAL5/MsdialCoreTestApp/MsdialCoreTestApp.csproj -c "Release vendor unsupported" \
      -p:TargetFrameworks=net8.0 -p:TargetFramework=net8.0 -p:DirectoryBuildTargetsPath=/build/references.targets \
      -p:RestoreConfigFile=/build/NuGet.Config -p:RestorePackagesWithLockFile=false -p:RestoreLockedMode=false \
      -p:NuGetLockFilePath=/build/cli.lock.json -p:UseAppHost=false -p:DebugType=None -p:SourceRevisionId=$MSDIAL_COMMIT -o /build/cli \
    && python3 /build/package-release.py assemble /build/official /opt/msdial /build/cli tests/MSDIAL5/MsdialCoreTestApp/obj/project.assets.json \
    && mkdir -p /opt/msdial/share/source /opt/msdial/share/notices/upstream \
    && cp /build/msdial-source.tar.gz /build/msdial-cli-input.patch /build/NuGet.Config /build/package-release.py /opt/msdial/share/source/ \
    && cp --parents src/Common/NCDK/FaulonSignatures/LICENCE.txt src/Common/NCDK/Beam/LICENSE src/Common/NCDK/Numerics/LICENSE.txt /opt/msdial/share/notices/upstream/ \
    && printf 'upstream_version=5.5.261105\nupstream_commit=%s\nsource_sha256=%s\nlinux_sha256=%s\nreader=1.3.9725.142\nruntime=Microsoft.NETCore.App 8.0.33 linux-x64\npatch=MSN CLI validation and exit status only\n' \
       "$MSDIAL_COMMIT" "$SOURCE_SHA256" "$LINUX_SHA256" > /opt/msdial/share/provenance/source.txt

FROM $RUNTIME_IMAGE
# APT is a rolling retention boundary. Keep the package inventory; a changed
# mirror or package is not permission to skip verification or drop features.
RUN apt-get -o Acquire::Retries=3 update && apt-get -o Acquire::Retries=3 install -y --no-install-recommends bash python3 ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY --from=build /opt/msdial /opt/msdial
COPY docker/msdial-smoke docker/msdial-resources /usr/local/bin/
COPY docker/resources.json /opt/msdial/share/resources.json
COPY docker/notices/ /opt/msdial/share/notices/
COPY docker/testdata/ /opt/msdial/share/testdata/
COPY docker/make-synthetic.py /opt/msdial/share/testdata/make-synthetic.py
COPY docker/Dockerfile /opt/msdial/share/source/Dockerfile
RUN chmod 0755 /usr/local/bin/msdial-smoke /usr/local/bin/msdial-resources \
    && ln -s /opt/msdial/MSDIALCUI /usr/local/bin/MSDIALCUI && ln -s /opt/msdial/MSDIALCUI /usr/local/bin/msdial \
    && mkdir -p /work /library-install /opt/taffish/databases/msdial \
    && cp /usr/share/common-licenses/GPL-3 /usr/share/common-licenses/LGPL-2.1 /opt/msdial/share/notices/ \
    && python3 /opt/msdial/share/testdata/make-synthetic.py /opt/msdial/share/testdata/synthetic \
    && dpkg-query -W > /opt/msdial/share/provenance/debian-packages.tsv
ENV PATH=/opt/msdial:$PATH DOTNET_EnableDiagnostics=0 TAFFISH_ENV=TAFFISH TAFFISH_NAME=msdial \
    TAFFISH_UPSTREAM_NAME=MS-DIAL TAFFISH_UPSTREAM_VERSION=5.5.261105
WORKDIR /work
# Cheap identity and tiny MSP only. Raw data, shared resources, read-only SIF
# and interruption tests run after building, not in CI's build layer.
RUN --network=none msdial-smoke identity && msdial-smoke core && msdial-smoke resources
