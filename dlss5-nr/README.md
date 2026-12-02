# DLSS5-NR

> 🚨 **【强制性规则】绝对禁止直接在触发分支上发起任何提交或修改！**  
> 所有配置变更、镜像版本升级必须且只能在 `main` 分支完成。触发分支仅作为 CI/CD 自动构建的专用触发分支。

---

## 🚫 严禁事项与操作铁律

1. **禁止直接 Commit**：不得擅自在构建分支修改 Dockerfile、README 或工作流。
2. **禁止产生脏 Merge 提交**：若出现 `refusing to merge unrelated histories` 报错，**严禁**使用常规 `git merge` 或乱加参数强行合并，必须统一使用 `git reset --hard main` 强制对齐主干历史！
3. **保持提交历史纯粹**：触发分支的 HEAD 必须镜像级对齐 `main` 分支。

---

## Github 地址

- 上游项目：https://github.com/fernandaspets/dlss5-nr-recipe

## 🔄 标准迭代与强制对齐命令

### Bash

```bash
git switch dlss5-nr && \
  git reset --hard main && \
  git push origin dlss5-nr --force && \
  git switch main
```

### PowerShell

```powershell
git switch dlss5-nr ;`
  git reset --hard main ;`
  git push origin dlss5-nr --force ;`
  git switch main
```

## 📌 概述与镜像构建说明

本目录用于构建 DLSS 5 Neural Rendering（Linux Vulkan 直连验证）基础实验镜像，基于 `ubuntu:24.04` 与上游 `fernandaspets/dlss5-nr-recipe`（固定提交 `e0a62950767709bcbd2f6f29ba4afe9b075a2933`）定制构建，主要包含：

- 替换 Ubuntu 24.04 默认源为 Azure 镜像源（`azure.archive.ubuntu.com`），并配置 `Asia/Shanghai` 时区；
- 预置固定 SHA256 校验的 `GE-Proton11-9` Wine 运行时与 CUDA 桥接库（`nvcuda.dll.so`）；
- 基于固定提交的 `jp7677/dxvk-nvapi` 应用 `0001-nvx-cuda-interop-and-drs-log.patch` 补丁编译 `nvapi64-custom.dll`，提供 `VK_NVX_binary_import` / `VK_NVX_cuda_kernel_launch` 与 DRS 日志环境变量控制；
- 使用 `mingw-w64` 编译 `nvngx.dll_gate4.exe`（支持 `nr` 单帧门禁与 `film` 批量帧渲染模式，支持读取 `/work/frames/mv_%06u.raw` 反向光流运动矢量）；
- 容器内集成 `ffmpeg`、`python3-numpy`、`python3-opencv` 与 `split_frames.py` / `join_frames.py` / `flow_worker.py`，支持在 Kubernetes 验证 Pod 内直接完成拆帧、光流估算、NR 渲染与合成。
- **合规声明**：镜像内**不包含**任何 NVIDIA 专有闭源运行时 DLL；运行时需通过外部只读卷将合法获取且 SHA256 校验通过的 `nvngx_dlssnr.dll` 挂载至 `/work/runtime/nvngx_dlssnr.dll`（默认放行官方签名 `310.8.0.0` `e16bcf15...` 与 `310.9.16.0` `2bc19bc0...`，亦可通过 `EXPECT_SHA` 环境变量指定）。

GitHub Actions 工作流位于 `.github/workflows/dlss5-nr.yml`，推送 `dlss5-nr` 分支或手动触发工作流时执行构建。当前构建版本为 `0.1.1`，仅构建 `linux/amd64` 镜像，并推送到：

- `registry.cn-qingdao.aliyuncs.com/wod/verdantflare-app:dlss5-nr-0.1.1`

## 目录结构

```text
dlss5-nr/
├── Dockerfile         # 基于 ubuntu:24.04 与固定 SHA 上游 recipe 的完整构建定义
├── patch_run_gate.py  # 构建期补丁：放行已验证官方签名哈希并支持 EXPECT_SHA 覆盖
└── README.md          # 组件说明与标准触发流转文档
```

## 运行要求与验证示例

- 宿主机要求：x86_64 Linux + RTX 50 系列 GPU（Blackwell / SM120）+ NVIDIA 驱动（需支持 `VK_NVX_binary_import`，实测 615.71.09+）+ `nvidia-container-toolkit`（需注入 `graphics,compute,utility,display` 能力以挂载宿主机 `/usr/lib/x86_64-linux-gnu/nvidia/wine/`）。
- 容器内验证命令示例（挂载 `nvngx_dlssnr.dll` 至 `/work/runtime/nvngx_dlssnr.dll`）：

```bash
# 1. CreateFeature 门禁验证（默认 ENTRYPOINT）
docker run --rm --gpus all \
  --security-opt seccomp=unconfined --cap-add SYS_ADMIN \
  -e NVIDIA_DRIVER_CAPABILITIES=graphics,compute,utility,display \
  -v /path/to/runtime:/work/runtime:ro \
  -v /usr/lib/x86_64-linux-gnu/nvidia/wine:/usr/lib/x86_64-linux-gnu/nvidia/wine:ro \
  registry.cn-qingdao.aliyuncs.com/wod/verdantflare-app:dlss5-nr-0.1.1
```
