# 来源说明：基础镜像固定 digest；固定身份不保证 registry 永久保留。
# 若失效，先核对官方保留状态，以新的 app release 重新锁定和验证，不静默换源。
ARG SDK_IMAGE=mcr.microsoft.com/dotnet/sdk:8.0-bookworm-slim@sha256:f7e28a0a3f6f9235929ec19274fd0ddf8534e9159f99fac602ac73304f1ce99f
ARG RUNTIME_IMAGE=mcr.microsoft.com/dotnet/runtime-deps:8.0-bookworm-slim@sha256:c4e7603bcf65f6be5cc854ebd20d4cbe12bb70bb598fbd0486d35a9d828c1f41
FROM --platform=$BUILDPLATFORM $SDK_IMAGE AS build
ARG TARGETARCH
ARG MSDIAL_COMMIT=4432a58e605153bd82b469a30c6f14dd5e25e3f1
ARG MSDIAL_SHA256=16bc0d9c2973b3e2ceb39ba1934e605785f69658db7cacb88d4ca5e869141da9
ENV DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 NUGET_PACKAGES=/tmp/msdial-nuget
WORKDIR /tmp/msdial-source
# APT 是滚动维护的 Debian 仓库；镜像 digest 不固定其未来依赖集合/可用性。
# 包下架或解析变化时核对官方包目录并创建后继 release；不以删除功能绕过。
RUN test "$TARGETARCH" = amd64 \
    && apt-get update \
    && apt-get install -y --no-install-recommends python3 ca-certificates curl git binutils \
    && rm -rf /var/lib/apt/lists/*
COPY docker/NuGet.Config docker/msdial-cli-input.patch docker/collect-notices.py /build/
# 固定官方 commit + SHA256；codeload 仍可能下架。校验失败必须停止，不换成 main/latest。
RUN curl -fL --retry 3 --connect-timeout 20 \
      "https://codeload.github.com/systemsomicslab/MsdialWorkbench/tar.gz/$MSDIAL_COMMIT" -o /tmp/msdial-source.tar.gz \
    && printf '%s  %s\n' "$MSDIAL_SHA256" /tmp/msdial-source.tar.gz | sha256sum -c - \
    && tar -xzf /tmp/msdial-source.tar.gz --strip-components=1 \
    && git apply --check /build/msdial-cli-input.patch \
    && git apply /build/msdial-cli-input.patch
# 原始科学算法未改。补丁仅修复 msn 的 CLI 输入类型校验及成功返回码转换。
# NuGet mapping 将浮动 RawDataHandler 限定为本 commit 内自带包；其它 NuGet 包及
# transitive resolution 仍依赖上游服务保留。保留本次解析与内容 hash，不宣称永久冷构建。
RUN dotnet publish tests/MSDIAL5/MsdialCoreTestApp/MsdialCoreTestApp.csproj \
      -p:DebugSymbols=false -p:DebugType=None \
      -p:ErrorOnDuplicatePublishOutputFiles=false -p:SkipLibraryDownload=true \
      -p:RestoreConfigFile=/build/NuGet.Config -p:RuntimeFrameworkVersion=8.0.32 \
      -o /opt/msdial --configuration "Release vendor unsupported" \
      --runtime linux-x64 --framework net8 --self-contained \
    && mkdir -p /opt/msdial/share/source /opt/msdial/share/provenance \
    && cp LGPL.txt THIRD-PARTY-LICENSE-README.md README.md /opt/msdial/share/source/ \
    && cp /tmp/msdial-source.tar.gz /build/msdial-cli-input.patch /build/NuGet.Config /opt/msdial/share/source/ \
    && python3 /build/collect-notices.py /tmp/msdial-nuget \
       tests/MSDIAL5/MsdialCoreTestApp/obj/project.assets.json /opt/msdial/share/notices \
    && printf 'upstream_version=5.5.260817\nupstream_commit=%s\nsource_sha256=%s\nconfiguration=Release vendor unsupported\nruntime=linux-x64 .NET 8.0.32 self-contained\npatch=CLI validation and exit status only; analysis algorithms unchanged\n' \
       "$MSDIAL_COMMIT" "$MSDIAL_SHA256" > /opt/msdial/share/provenance/source.txt \
    && chmod 0755 /opt/msdial/MSDIALCUI \
    && strip --strip-unneeded /opt/msdial/SQLite.Interop.dll \
    && rm -f /opt/msdial/NCDK.xml /opt/msdial/createdump /opt/msdial/libcoreclrtraceptprovider.so \
       /opt/msdial/libmscordaccore.so /opt/msdial/libmscordbi.so \
    && rm -rf /opt/msdial/x64 /opt/msdial/x86

FROM $RUNTIME_IMAGE
# APT 有保留/解析漂移风险；只清理非运行期索引，不删除许可或必要 runtime。
RUN apt-get update && apt-get install -y --no-install-recommends bash python3 ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY --from=build /opt/msdial /opt/msdial
COPY docker/msdial-smoke docker/msdial-resources /usr/local/bin/
COPY docker/resources.json /opt/msdial/share/resources.json
COPY docker/notices/ /opt/msdial/share/notices/supplemental/
COPY docker/testdata/ /opt/msdial/share/testdata/
COPY docker/make-synthetic.py /opt/msdial/share/testdata/make-synthetic.py
COPY docker/Dockerfile /opt/msdial/share/source/Dockerfile
RUN chmod 0755 /usr/local/bin/msdial-smoke /usr/local/bin/msdial-resources \
    && ln -s /opt/msdial/MSDIALCUI /usr/local/bin/MSDIALCUI \
    && ln -s /opt/msdial/MSDIALCUI /usr/local/bin/msdial \
    && mkdir -p /work /library-install /opt/taffish/databases/msdial \
    && cp /usr/share/common-licenses/GPL-3 /usr/share/common-licenses/LGPL-2.1 /opt/msdial/share/notices/supplemental/ \
    && tar -xzf /opt/msdial/share/source/msdial-source.tar.gz --strip-components=4 -C /opt/msdial/share/notices/supplemental/ \
       MsdialWorkbench-4432a58e605153bd82b469a30c6f14dd5e25e3f1/src/Common/NCDK/FaulonSignatures/LICENCE.txt \
       MsdialWorkbench-4432a58e605153bd82b469a30c6f14dd5e25e3f1/src/Common/NCDK/Beam/LICENSE \
       MsdialWorkbench-4432a58e605153bd82b469a30c6f14dd5e25e3f1/src/Common/NCDK/Numerics/LICENSE.txt \
    && python3 /opt/msdial/share/testdata/make-synthetic.py /opt/msdial/share/testdata/synthetic \
    && dpkg-query -W > /opt/msdial/share/provenance/debian-packages.tsv
ENV PATH=/opt/msdial:$PATH DOTNET_EnableDiagnostics=0 \
    TAFFISH_ENV=TAFFISH TAFFISH_NAME=msdial \
    TAFFISH_UPSTREAM_NAME=MS-DIAL TAFFISH_UPSTREAM_VERSION=5.5.260817
WORKDIR /work
# 仅稳定身份/help/极小 MSP 自检；完整原始数据流程/只读 SIF/资源恢复在 runtime 验证。
RUN msdial-smoke identity && msdial-smoke core && msdial-smoke resources
