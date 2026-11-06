# MS-DIAL 封装回归测试

- `resource-check.py`：必须由构建出的真实 wrapper 调用，传入全新私有测试目录及两份固定
  官方小型 MSP 成员目录。运行生产 `msdial-resources` 子进程，验证首次/重复安装、零字节
  与前缀 partial、坏 hash、失效软链接、硬链接、早期 INT、staging 期 TERM、恢复及旧成员
  不变。信号边界用 Linux inotify 观察，不在生产 helper 中加入测试 hook。
- `discovery-check.py`：将 `src/main.taf` 的原发现逻辑拷贝到私有测试脚本，只替换两处
  系统路径前缀，验证个人、HOME、两个 site 根、override、关闭开关和无静默 fallback。
  这是隔离等效契约，不冒称已往宿主机 `/usr/local/share` 或 `/opt/taffish` 安装资源。
- `resource-boundary-check.py`：源码等效单测精确注入根 marker 写入期 INT、staging 父目录替换与 mkdtemp
  返回前 TERM，验证清理注册窗口、恢复与幂等；与真实 wrapper 子进程测试分层记录。
- `resource-wrapper-check.py`：真实 wrapper 检查有效根软链接、坏/重复 JSON、截断及
  等长损坏、错误成员/READY、未知 inventory、内部软链接和恢复；并调用
  `resource-contract-check.py` 验证 umask 077、新目录 0755、已有私有父目录不被 chmod、
  真实空间不足错误和恢复幂等。相同/不同文件系统的容量合并另作明确标注的 mock 单测。
- `smoke-error-check.py`：仅在私有 PATH 中注入退出 17，确认生产 smoke 报 stage/原退出码/
  日志尾部并清理 scratch。`msn-branches.py` 覆盖 CLI 补丁涉及的四条路由及错误退出。
- `docker/make-synthetic.py`：生成两个极小合成 mzML，无真实样本；LC-MS/EIC 检查关键
  输出及强度，只证明封装最小路径。`docker/testdata/input.msp` 是两条合成谱。
- 固定官方成员为 `MSMS-Pos-MetaboBASE.msp`（6702 B）与 `MSMS-Neg-MassBankEU.msp`
  （51393 B），记录、许可和官方 MD5 在 `docker/resources.json`。不将下载的数据提交到
  app Git，不下载完整大型脂质库，也不默认整个 family。
- 最终 exact manifest 门仍以当前 `taffish.toml` 原文为准：每个探针独立 fresh/offline，
  D/P normal 与 readonly、同候选 OCI 的真实 SIF。Wrapper 持久输出和实际 bind 另验。
- 本轮证据：Hub 的 `docs-for-codex/app-update-evidence/msdial-5.5.261105-r1-20261106.HidGJ4/`。
  首次失败和修正后的结果均保留，不把脚本错误/环境失败记录删除后宣称从未失败。
