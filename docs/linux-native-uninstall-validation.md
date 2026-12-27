# Linux native：卸载、保留数据与重装

2026-12-27。**retain 后重装和业务数据 delete 后空库重装通过；native 监督日志仍残留，完整清理语义待确认。** 本轮只操作本地独立 Zone 的复制件，204 未连接，容器基线未改动。

> 后续更新：014 已本地修复，真实轮转 retain/delete 及网页客户端/附件/空实例恢复通过，见 [后续报告](linux-native-client-recovery-validation.md)。本文保留修复前现象和原始验收边界。

[机器证据](../evidence/20261227-linux-native-uninstall.json) · [平台问题](platform-findings.md) · [前一轮就绪修复](linux-native-readiness-fix.md)

## 已提交的基线

- BuckyOS `36732066e6b12e7f91f4a0204faf87650e397642`：Linux native 最小实现、隔离、标准生命周期和 BKO-VW-011 就绪/恢复，共 39 个文件。
- 实验仓库 `9a513eeed8a93c8ade695f7472b23aba9eb5032b`：包定义、历轮测试、脱敏证据与平台建议，共 27 个文件。
- 两项均为本地提交，未推送。本轮新增验收记录及文档更新尚未提交。私有资料、构建产物及无关生成目录未进入提交。

运行 rootfs 复用上轮就绪修复已验证的二进制，摘要见机器证据；本轮没有更改或重建运行实现。提交前只对新 native API 文件做四行格式调整。相关服务目标 Clippy 通过，带已有警告；all-target Clippy 被原有下载器测试三处 IO lint 阻断，全仓 fmt 还存在大量未改文件的格式差异，详见 [提交检查](../evidence/20261227-linux-native-commits.json)。不宣称完整 workspace 检查通过。

## 隔离与入口

从 `private/linux-native-readiness-20261227/` 的停机状态复制到新的 `/tmp/vw-native-uninstall-20261227`，原资料保持不变；不是重新 provision 一个空 Zone。虚构 Zone `native-lab.test`、节点 `ood1`，mount/net/PID/UTS 分离，仅 loopback 和 TEST-NET dummy 网卡，无默认路由、无 Docker socket。初始应用 0.0.3，1 个合成账号、2 条 opaque API 记录，注册关闭。

owner 使用原 SDK 经网关登录，正式 CLI 执行 status/start/stop、uninstall、fetch/plan/install，卸载后再通过标准 system-config 读节点报告。不直接改应用 spec、任务结果或安装记录。两次卸载前都保存停机副本；额外放置五类目录哨兵和相邻应用目录哨兵，验证清理归属。

实际入口（仅在上述隔离环境中）：

```text
buckyos app uninstall did:bns:vaultwarden-native-probe.lab --data retain --dry-run
buckyos app uninstall did:bns:vaultwarden-native-probe.lab --data retain
buckyos --input /mnt/lab/install-input.json app fetch /mnt/lab/vaultwarden-native-0.0.3.pikg --plan /mnt/lab/reinstall-retain-plan.json
buckyos app install /mnt/lab/vaultwarden-native-0.0.3.pikg --plan /mnt/lab/reinstall-retain-plan.json
buckyos app uninstall did:bns:vaultwarden-native-probe.lab --data delete --dry-run
buckyos app uninstall did:bns:vaultwarden-native-probe.lab --data delete
```

所有命令由私有封装补齐 Zone、网关 endpoint、owner 会话和等待时间。delete 后重装使用另一份新 plan，不重放旧 plan；没有新增另一套安装工具。

## 实际结果

| 场景 | 标准任务与实体结果 | 数据与业务 |
| --- | --- | --- |
| 从运行状态 retain 卸载 | Terminal/Succeeded；节点报告无 errors，进程退出，原入口不再提供 Vaultwarden | data/cache/logs/storage/tmp 五类目录和哨兵保留；SQLite quick_check=ok，1 用户/2 条记录，配置、密钥、测试文件摘要不变 |
| retain 后同包重装 | fresh_install、Terminal/Succeeded，READY/1 个健康实例 | 原账号重新登录、两条记录同步及 payload 校验通过；HTTP、401、WebSocket/SignalR、修复 JS 与非 root 运行检查通过 |
| 从运行状态 delete 卸载 | Terminal/Succeeded；节点回执列出五个实际删除路径，无 errors；进程退出，原入口不可用 | 数据库、配置、密钥、测试文件与五类实例目录均不存在；相邻文件和独立备份摘要未变 |
| delete 后同包重装 | fresh_install、Terminal/Succeeded，READY/1 个健康实例 | 新库 0 用户/0 条记录、新密钥；旧配置、测试文件和哨兵均不存在；旧账号登录 400，无 access token；HTTP/401/WebSocket 通过 |
| 最终卸载全新空实例 | 再次 delete，Terminal/Succeeded；延后回读仍无进程、数据库和实例目录 | 备份仍完整；另确认监督日志及两个历史包目录残留，见下文 |

retain 和 delete 首轮任务分别约 16.1 秒和 21.1 秒完成；以机器报告中的 TaskManager 起止时间为准，不当成性能指标。delete 重装后包默认 DOMAIN 回到 localhost，符合旧 config.json 已移除的事实；实例配置输入 BKO-VW-004 仍待解决，没有为让探针通过而恢复旧配置。

本轮只是 opaque API 夹具，不是客户端解密、附件 API 或原生客户端验收。首次空库探针假定登录失败的 error 字符串为 `invalid_grant`，实际是空字符串；修正探针为核对 HTTP 400、无令牌和独立数据库空库断言后通过，未修改应用或平台。

## 新的平台观察

**BKO-VW-014：native delete 未处理监督日志，回执没有说明保留。** 最终卸载前后，`local/app_native/logs/<runtime_key>.log` 均为 15,150 字节，inode 和 SHA-256 完全相同；进程记录已删除，failure 记录不存在。业务目录下的 `logs/apps/<runtime_key>` 确实删除，两类日志不能混为一谈。

源码对应 `NativeProcess::supervisor_log` 和 `AppLoader::remove_instance`：后者停止进程、清空失败记录并删除实例拥有的五类目录，但没有删除或在 kept_paths 中登记独立 stdout/stderr 文件。残留已实测；是否属于按策略保留的诊断资料，需要平台明确。若 delete 应包含应用输出，应复用现有精确路径删除与回执处理，避免扩大为清空整个 supervisor 状态树；若有意保留，应公开保留期限并在结果中列出。尚未修改实现或提外部 issue。

**历史包缓存回收待确认。** 当前 0.0.3 的解包目录被删除，节点回执正确列出；旧 0.0.2 和失败 0.0.4 的两个解包目录仍在，普通文件合计 466,082,009 字节。这些是程序包，不是本轮业务数据库。现有 remove_instance 遍历当前 NodeConfig 的 packages；全局包引用/缓存回收策略尚未核对完整，不直接定性为必须删除所有 Repo/NamedStore 对象，也不手工删除这些缓存来掩盖现象。

012 的跨部署退避、013 的进程/退出码/日志关联及 staging 清理告警继续保留，本轮未修复；完整“无残留卸载”验收因此不标为完成。

## 留存与后续

最终关闭实验命名空间；宿主 `/opt/buckyos` 不存在，无实验服务进程，Docker 清单与实验前一致。原始 rootfs、脚本、CLI 回执、合成凭据和备份保存于忽略目录 `private/linux-native-uninstall-20261227/`。归档中两份本轮备份各 1 用户/2 条记录、quick_check=ok；旧升级前及最终备份也保留。25 个归档备份文件及 4 个运行二进制摘要与输入一致。SQLite 完整性检查最终在临时副本进行，避免只读连接更新归档的共享内存辅助文件；归档再次逐文件核验通过。公开证据不包含密码、令牌、私钥内容或原始日志。

没有新增依赖、运行协议或存储格式；同步中文 native 指南、内部说明和三份相关 cmd_skills。仅新增真实生命周期验收和文档，未重复运行与本轮无代码变更无关的 Rust 测试或完整发布构建。

下一轮建议先明确 014 的删除/保留语义并补最小修复回归，再推进 native Web Vault 客户端、附件与从备份恢复到独立实例，同时核对动态库闭包。跨 schema 升降级、离线节点卸载、并发重装和共享包 GC、204/SN、Windows 均未由本轮覆盖。仍保留容器基线，不扩大节点部署范围。
