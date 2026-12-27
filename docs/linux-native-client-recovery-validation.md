# Linux native：日志清理、真实客户端与备份恢复

2026-12-27。**BKO-VW-014 已本地修复并回归；native 后端的双浏览器自动同步、附件往返及独立空实例恢复通过。** 只使用本地隔离 Zone 和虚构数据；204 未连接，原容器版保留。验收时的未提交状态保留在机器证据中；随后平台已本地提交 `91eab6aaf`，实验材料随本批提交。未推送或对外提单。

[机器证据](../evidence/20261227-linux-native-client-recovery.json) · [增量平台补丁](../patches/buckyos-native-log-cleanup.patch) · [平台待办](platform-findings.md) · [修复前卸载证据](linux-native-uninstall-validation.md)

## 日志清理契约与最小修复

NativeProcess 托管的 binary、Deno 和 Agent 的 stdout/stderr 是实例日志。标准 `app uninstall --data retain` 保留当前 `<runtime_key>.log` 和 `.log.1`，在现有节点回执 `kept_paths` 列出；`--data delete` 在停止进程后逐文件删除，实际删除项进入 `deleted_paths`，失败进入 `errors`，不存在的文件视为已清理。应用私有 data/cache/logs/storage/tmp 沿用原有规则。

`AppLoader::remove_instance` 复用 `NativeProcess::supervisor_log`、现有父路径验证与 `AppNodeRemovalReport`；只增加 23 行实现，不新增依赖、协议字段或落盘格式。只清理本实例的两个精确文件，不递归删除共享日志目录。叶子符号链接只删除链接；父目录符号链接拒绝处理；同名目录报错并保留子内容。平台服务日志和历史解包缓存具有独立生命周期。

真实 Zone 中先标准停止应用，写入超过 16 MiB 的合成 stdout 夹具，再标准启动触发现有 NativeProcess 轮转。产生 19,616,003 字节的 `.log.1`，随后从运行状态执行标准 retain：当前日志及轮转日志字节数和摘要均未变，回执列出两者。重新安装后执行 delete：两个文件均消失，回执列出实际删除项，无 errors；相邻日志摘要未变。不是手工删除后宣称卸载成功。

单测覆盖三种 NativeProcess 运行方式、retain/delete、缺失文件幂等、相邻文件、叶子/父目录符号链接及同名目录。日志删除失败已验证写入节点 `errors`；**未声称顶层卸载任务会因此失败**：源码中的 Control Panel `removal_outcome` 当前只记录这些 errors，故失败传播/UI 呈现继续作为源码确认、待端到端验证的观察保存，未扩大本轮修复或另提 issue。

## 基线、隔离与真实入口

- BuckyOS `36732066e6b12e7f91f4a0204faf87650e397642` 加本轮未提交改动，版本 0.7.1；只重建 node-daemon，SDK/CLI 使用此前验证的 0.7.233 本地分发。scheduler、Control Panel 和 gateway 复用上一轮二进制，完整摘要在机器证据中。
- Vaultwarden 1.38.0 原版服务端 ELF，native PIKG 0.0.3，包 SHA-256 `62386ded9b1051ec51e662ad02aa30b7ca06d0be3949619d88b7eb8544380710`。未修改第三方服务端；Web Vault 2026.11.5 继续使用已验证的 VW-CLIENT-001 补丁，本轮未再改客户端源码。
- 从上一轮停机 Zone 克隆独立 mount/net/PID/UTS 环境；只含 loopback 与 TEST-NET 网卡，无默认路由，无 Docker socket。是独立运行的 Zone 副本，不冒充本轮重新 provision。应用以 UID/GID 65534、NoNewPrivs=1、seccomp=2 运行，无平台 App token。
- owner 仍经 SDK 和真实 gateway 认证，PIKG fetch/install、启停、uninstall、状态及节点回执走标准 CLI。浏览器业务经过真实应用 gateway 路由，没有直接连接 Vaultwarden 端口。
- 浏览器需要 WebCrypto secure context，因此在隔离网络使用本地测试证书与 TLS TCP 桥接，将 443 解密后原样转给真实 gateway:80，包括 WebSocket。仅信任该证书 SPKI；这不是平台证书签发、正式 HTTPS 或 SN 验收。
- 两端均为本机 Chromium 156.0.8078.4 的独立资料目录；恢复端使用第三份全新资料目录。这里的“native 客户端验证”指网页客户端访问 native 后端，不代表 Bitwarden 原生桌面/手机客户端或浏览器扩展已测。

## 客户端与附件

通过 Web Vault 注册界面正常生成合成账号和客户端密钥，没有直接写入 opaque 密文。仅在无外网路由的实验实例临时开放注册；完成注册后标准 stop、私有 config.json 关闭注册、标准 start，并验证 `/api/config` 显示注册关闭。DOMAIN 人工设为实验 HTTPS 地址；这仍是 BKO-VW-004 的实例配置绕行，不能记为平台配置体验已解决。

| 场景 | 实际结果 |
| --- | --- |
| A 创建条目，B 新登录 | B 能解密原用户名、密码、网址及备注 |
| B 修改备注 → A | A 无手动刷新/Sync 即读到 B 的新标记 |
| A 再修改 → B | B 无手动刷新/Sync 即读到最终双向标记 |
| A 上传附件 → B 下载 | 实际附件 UI 上传/下载，明文 200,704 字节，SHA-256 与原文件一致 |
| 网关与运行身份 | 首页/API 200、未认证 sync 401、WebSocket 101/SignalR 握手、修复 JS 摘要、非 root 身份通过 |

附件 SHA-256：`e7396ad8d2700e607fc3c75f2d1fb4ba063db388b176f7ba1229a5257911c2eb`。测试的 DOM 观察耗时不用于宣称同步延迟指标。本轮没有重新注入长离线故障，原容器/RTCP 的恢复结果保持独立。

## 在线备份与空实例恢复

复用 `scripts/capture-lab-backup.py`，新增 `--expected-email` 和显式 `--include-config`，原容器实验默认行为不变。只接受明确的 `.invalid` 合成账号及固定的 1 用户/1 条记录/1 个附件/0 Send，不是生产多用户备份工具。配置默认仍拒绝，显式启用时按普通文件校验和复制，拒绝符号链接。

```bash
python3 scripts/capture-lab-backup.py \
  --data-dir <实验实例数据目录> --output-dir <新的私有备份目录> \
  --expected-email native-client-20261227@example.invalid --include-config
```

1. 原实例运行期间通过 SQLite Online Backup API 取得快照；验证数据库 integrity_check、备份前后业务表状态、附件和密钥摘要。快照包含 SQLite、一个加密附件、RSA 文件及 config.json 共 4 个文件，不打包 WAL/SHM 或浏览器资料。
2. 标准停止原实例，关闭并归档整个源 Zone，保留原数据。再复制独立 Zone 运行环境，标准 delete 清除该复制件的应用，重新 fetch/install 同一 PIKG。证明此时是 0 用户/0 条记录/0 附件的空库且具有新 RSA 密钥。
3. 标准停止空实例，验证备份四个文件摘要，在临时目录装配恢复数据；以实例 UID/GID 65534、目录 0700/文件 0600 替换该明确的空实例数据目录。先另存空实例状态，不覆盖原实例或旧快照。这是应用感知的文件恢复，不伪造平台原生备份 API。
4. 标准 start 后 READY/1 实例；第三个全新浏览器使用原主密码新登录，解密出完整最终备注和相同密码，并通过 UI 下载原附件，明文摘要相同。不是复制旧浏览器缓存后读本地内容。
5. 最终标准 stop，临时 SQLite 副本 integrity_check=ok；原实例、恢复实例和快照的业务表一致，恢复的配置/密钥/附件摘要匹配。两个位置的 4 文件快照都重新核验通过，原始备份不直接打开 SQLite。关闭所有 namespace 与浏览器后，宿主无实验进程、无 `/opt/buckyos`，Docker 运行清单未变。

源实例和恢复实例分别保留在忽略目录 `private/linux-native-client-20261227/` 与 `private/linux-native-client-restore-20261227/`。凭据、密钥、原始 CLI 回执、浏览器资料和备份只在 private；公开 JSON 仅含白名单结果和摘要。

## 验证、限制与后续

- node-daemon loader 单测：58 passed、2 个原有 ignored，包含新增日志用例；专项用例也单独通过。最初未指定隔离 BUCKYOS_ROOT 的全组测试有 1 项旧 exttool 测试尝试写只读 `/opt/buckyos/tools` 而失败；显式隔离根目录后全部可执行项通过，未改宿主运行环境。
- 标准 `buckyos-build.py --target=x86_64-unknown-linux-gnu -s node_daemon` 构建通过；node_daemon all-target Clippy 通过，均有既有 warning。实验备份脚本 6 项单测通过。没有运行全 workspace 测试或完整发行构建。
- 测试工具适配：Python 3.14 下 browser-use CLI 需先初始化 event loop；下载目录需要显式配置并核对真实文件；读取密码需先触发 UI 显示。均只修正私有夹具，未记为平台或 Vaultwarden 缺陷。
- 继续保留 BKO-VW-012/013、BKO-VW-004、历史包缓存 GC、staging 清理警告以及卸载 errors 的顶层呈现问题。014 本地修复不等于完整缓存回收已验收。
- 下一步优先核对 native 运行库/ABI 闭包与可重现包内容，继续完善跨部署退避和进程诊断；共享 OOD 前还需资源约束与脱离进程组子进程收容的边界验证。204 独立部署等待后续安排。
- 未验证 native 公网/SN、平台证书签发、schema 升降级、跨 OOD 迁移、多活、扩展自动填充、原生客户端或 Windows。不把此次本地两浏览器结果写成两台真实设备的结果。
