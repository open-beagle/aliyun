# syntax=docker/dockerfile:1.7
#
# dlss5-nr — DLSS 5 Neural Rendering (Vulkan direct-snippet) on Linux.
#
# Based on https://github.com/fernandaspets/dlss5-nr-recipe (MIT).
# Every input below is a PUBLIC source pinned by revision or sha256.
# No NVIDIA proprietary runtime DLLs are baked into this image — mount the
# verified nvngx_dlssnr.dll at /work/runtime/nvngx_dlssnr.dll at run time.

FROM ubuntu:24.04

ARG DEBIAN_FRONTEND=noninteractive
ARG TZ=Asia/Shanghai
ARG DLSS5_NR_VERSION="0.1.2"
ARG RECIPE_REPO="https://github.com/fernandaspets/dlss5-nr-recipe.git"
ARG RECIPE_SHA="e0a62950767709bcbd2f6f29ba4afe9b075a2933"
ARG GE_PROTON_URL="https://github.com/GloriousEggroll/proton-ge-custom/releases/download/GE-Proton11-9/GE-Proton11-9-x86_64.tar.gz"
ARG GE_PROTON_SHA256="b2cf4a632a70ec321cdb9904fa396a2a45d4061129f9fdc89d8a27ea5ceeb9d6"
ARG DXVK_NVAPI_REPO="https://github.com/jp7677/dxvk-nvapi"
ARG DXVK_NVAPI_SHA="0f26995d8126617d4d99f62c9571715fc7765da1"

LABEL github_repo="https://github.com/fernandaspets/dlss5-nr-recipe" \
      recipe_sha="${RECIPE_SHA}" \
      version="${DLSS5_NR_VERSION}"

ENV TZ=${TZ}

# 0. Azure mirror + toolchain + wine i386 deps + container-side ffmpeg/opencv for K8s Pods.
RUN set -eux; \
    if [ -f /etc/apt/sources.list.d/ubuntu.sources ]; then \
        sed -i 's/archive.ubuntu.com/azure.archive.ubuntu.com/g' /etc/apt/sources.list.d/ubuntu.sources; \
        sed -i 's/security.ubuntu.com/azure.archive.ubuntu.com/g' /etc/apt/sources.list.d/ubuntu.sources; \
    fi; \
    if [ -f /etc/apt/sources.list ]; then \
        sed -i 's/archive.ubuntu.com/azure.archive.ubuntu.com/g' /etc/apt/sources.list; \
        sed -i 's/security.ubuntu.com/azure.archive.ubuntu.com/g' /etc/apt/sources.list; \
    fi; \
    dpkg --add-architecture i386; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        tzdata \
        mingw-w64 meson ninja-build pkg-config python3 python3-numpy python3-opencv ffmpeg \
        git curl ca-certificates \
        xvfb x11-utils libx11-6 libxext6 libxrender1 libxcb1 \
        libfreetype6 fontconfig fonts-dejavu-core \
        libvulkan-dev vulkan-tools procps \
        libc6:i386 libx11-6:i386 libxext6:i386 libxcb1:i386 libfreetype6:i386 \
        libxrender1:i386 libgcc-s1:i386; \
    ln -snf "/usr/share/zoneinfo/${TZ}" /etc/localtime; \
    echo "${TZ}" > /etc/timezone; \
    rm -rf /var/lib/apt/lists/*; \
    apt-get clean

# 1. GE-Proton 11-9 — the wine runtime, pinned by release URL + sha256.
RUN set -eux; \
    curl -sSL "$GE_PROTON_URL" -o /tmp/ge.tar.gz; \
    echo "$GE_PROTON_SHA256  /tmp/ge.tar.gz" | sha256sum -c -; \
    mkdir -p /opt/proton /work/compat; \
    tar -xzf /tmp/ge.tar.gz -C /opt/proton --strip-components=1; \
    mv /opt/proton/files /opt/proton_files; \
    rm -rf /tmp/ge.tar.gz

# 2. Fetch pinned upstream dlss5-nr-recipe sources (public MIT; zero proprietary DLLs).
RUN set -eux; \
    git clone --filter=blob:none "$RECIPE_REPO" /tmp/recipe; \
    git -C /tmp/recipe checkout "$RECIPE_SHA"

# 3. dxvk-nvapi @ pinned rev + upstream patch (NVX CUDA-interop NvAPI family + DRS log settings).
RUN set -eux; \
    git clone --filter=blob:none --recurse-submodules --shallow-submodules "$DXVK_NVAPI_REPO" /src/dxvk-nvapi; \
    git -C /src/dxvk-nvapi checkout "$DXVK_NVAPI_SHA"; \
    git -C /src/dxvk-nvapi apply --check /tmp/recipe/patches/0001-nvx-cuda-interop-and-drs-log.patch; \
    git -C /src/dxvk-nvapi apply /tmp/recipe/patches/0001-nvx-cuda-interop-and-drs-log.patch; \
    cd /src/dxvk-nvapi; \
    meson setup build-win64 --cross-file build-win64.txt --buildtype release; \
    meson compile -C build-win64; \
    cp build-win64/src/nvapi64.dll /work/nvapi64-custom.dll; \
    rm -rf /src/dxvk-nvapi

# 4. The gate — single file, mingw, no NGX SDK needed (ABI is declared inline).
RUN x86_64-w64-mingw32-g++ -std=c++17 -O2 -Wno-cast-function-type -Wno-attributes \
      -I/usr/include -static /tmp/recipe/src/nvngx.dll_gate4.cpp -o /work/nvngx.dll_gate4.exe

# 5. The runner + prefix setup + optical-flow / frame helpers.
#    Allow verified NVIDIA-signed runtimes (310.8.0.0 & 310.9.16.0) or explicit EXPECT_SHA override.
COPY patch_run_gate.py /tmp/patch_run_gate.py
RUN set -eux; \
    cp -r /tmp/recipe/scripts/. /work/; \
    python3 /tmp/patch_run_gate.py; \
    chmod +x /work/setup_prefix.sh /work/run_gate.sh /work/render_film.sh; \
    mkdir -p /work/srbin /work/out /work/frames /work/runtime; \
    rm -rf /tmp/recipe /tmp/patch_run_gate.py

WORKDIR /work
ENTRYPOINT ["/work/run_gate.sh"]
