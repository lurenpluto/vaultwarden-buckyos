# Linux native：独立 Zone 正式安装与生命周期验收

日期：2026-12-27。完成本地独立 Zone 的标准 PIKG 安装、启停、包版本升级、显式回滚、数据保留和 HTTP/WebSocket 网关验证；故障升级暴露平台成功判定与恢复缺口，不能视为完整生命周期验收全通过。全程没有连接或改动 204，容器版保留。机器结果见 [脱敏报告](../evidence/20261227-linux-native-zone.json)。

## 环境与边界

- BuckyOS `a99e27235a4604507e87bcdb9cf94e9d27cdde4e` / 0.7.1，加上上一轮未提交的 Linux native 实现；这轮没有修改平台 Rust 实现。
- 经 `src/buckyos-build.py` 构建 10 个相关正式服务、SDK/CLI 0.7.235；Rust 1.95.0，GNU release。默认 musl 构建因缺完整 C/C++ 工具链中止，未安装新依赖。配套 gateway 使用当前依赖中的 main 源码 `6d3746bfe4e63b683804fc8396a98d4f8171b352`，单独编译 debug 产物。完整发布包、所有系统服务和全量 Cargo 测试未运行；未构建的可选服务存在缺失/旧产物启动错误，本轮不宣称全系统健康验收。
- mount/net/PID/UTS 四类命名空间，独立 `/opt/buckyos`、`/tmp`、`/run`；屏蔽宿主 Docker socket，只有回环与 TEST-NET-1 dummy 接口，无外网出口。使用全新 `did:web:native-lab.test`、owner `lab`；`provision activate` 标准离线首次激活。宿主没有安装 BuckyOS。
- App `did:bns:vaultwarden-native-probe.lab`，使用已存在的 nobody UID/GID 65534，仅作为隔离实验绑定；正式部署仍须专用 OS 账号。包版本 0.0.2 / 0.0.3 均为同一原版 Vaultwarden 1.38.0 与修复网页；没有升级 Vaultwarden 引擎或执行数据库 schema 迁移。0.0.4 唯一功能差异为入口立即 `exit 42`。
- 安装策略为标准 `LOCAL_DEVELOPER`：未签名、高风险 node-code，经测试 owner 的真实短时 sudo 会话与 CLI 确认；没有禁用准入或直接写 AppSpec，没有验证发行签名、Catalog/BNS 发布链路。

## 实际链路和结果

Owner 的 SDK 密码认证经本地网关 3180；标准 CLI 执行 `system-config set-file` 配置 native 身份绑定，`app fetch --plan`、`app install --plan` 进入 staging、验包、Repo、scheduler 和 node-daemon 解包启动。不是上轮替换包定位与策略读取的 AppLoader fixture。

| 场景 | 实际结果 |
| --- | --- |
| 0.0.2 冷安装 | 任务 Succeeded；随后回读 serving 0.0.2 / READY、1 个实例；真实 ELF 由平台解包启动 |
| 带数据 stop/start | 任务完成后确认旧进程消失；启动后新登录同步成功，1 个账号/1 条记录与文件摘要保留 |
| 0.0.2 → 0.0.3 | 标准 `app install` 本地新 PIKG 升级成功；实际 serving 0.0.3 / READY，旧记录保留 |
| 0.0.3 → 0.0.2 | 标准 `app rollback` 成功；升级后新增的第二条记录仍在，证明程序回滚没有把业务数据恢复到升级前快照 |
| 故障 0.0.4 | **任务错误地作为成功运行的依据**：CLI 为 ok / task Succeeded，记录为 installed 且 last_successful 指向故障包；实际无 Vaultwarden 进程，状态 start_failed / NOT_READY、0 ready，网关 500；没有自动回滚 |
| 故障后显式 rollback | 命令接受并回到 0.0.2；旧失败退避仍生效。任务于 19:17:44 UTC 完成，旧版进程到 19:18:17.505 UTC 才启动，相差 33.505 秒。随后 READY、新登录同步两条记录、文件摘要全部通过 |
| 网关 | App 域名 HTTP 首页/配置/修复 JS 200，未登录 sync 401；WebSocket 101 与 SignalR 握手通过；没有自建反向代理或改应用网关路由 |
| 收尾 | 平台 stop 后 desired/deployment 均 stopped、ready instance 为 0；停止状态的 READY 表示期望状态满足，不表示服务在线。最终一致快照保存后退出整个实验命名空间，宿主挂载、端口、容器状态回到实验前 |

最终进程 UID/GID 四组值均为 65534，NoNewPrivs=1、Seccomp=2，无 BUCKYOS_APP_TOKEN。ELF SHA-256 为 `493a8db74b01082baa7a8ce1f36294c7dd2af09e2eeb1b6d6388f4d54d3057b9`；网关返回的 VW-CLIENT-001 JS 摘要为 `3448c77e56e276fa3275302d1284ce43ca76aa6a1e24b757cd1311a92be9854a`，与上一轮相同。

## 数据与配置

测试通过正常注册、登录、保存 cipher 和认证 sync API 完成，使用合成账号及 opaque 字段，不是客户端加解密或真实 Web Vault 可解锁验收。注册路径按 [Vaultwarden 1.38.0 identity 实现](https://github.com/dani-garcia/vaultwarden/blob/1.38.0/src/api/identity.rs)核对；准备阶段旧注册路径、缺验证 token/密钥字段/版本头的错误单独留档，不记成平台故障。

数据在 `data/home/lab/.local/share/vaultwarden-native-probe.lab.bns.did/`，0700、UID/GID 65534。SQLite quick_check 始终 ok；最终 1 用户、2 cipher；密钥、配置和私有二进制文件夹具的 SHA-256 在启停/升级/两次回滚后相同。该文件夹具不是 Vaultwarden 附件 API 验收。升级前和最终停机副本保存在 private，未重跑恢复浏览器。

冷安装默认 `/api/config` 仍公布 `http://localhost:10016`。实验停止 App 后在其私有 `config.json` 设置真实测试域名，并临时开放注册创建账号；随后关闭注册并重启，再进行带数据的生命周期测试。这是应用标准配置文件的人工运维步骤，不代表平台已有实例参数表单或 DOMAIN 自动注入，继续记 BKO-VW-004。

## 平台问题与最小改进方向

1. **BKO-VW-011：普通 App 的安装完成与运行成功未闭合（高优先）**。`scheduler/src/install_plan_executor.rs::complete_install_execution` 只在 `rdb_upgrade.is_some()` 时调用就绪检查；普通私有 SQLite App 写完节点配置即 Completed。`control_panel/src/app_servcie_mgr.rs` 又从 Installed 推导 last_successful。应复用现有部署身份、节点观测和状态机：auto_start 的应用确认对应 generation、AppDoc/包身份及实际就绪后才完成激活；停装应用单独判定。启动失败要保留已验证的健康基线并提供明确恢复结果；数据恢复与程序回滚分开。不能把一次 TCP 监听等同于业务/数据库迁移验证。
2. **BKO-VW-012：失败退避没有按部署版本区分（中优先）**。`node_daemon/src/native_app.rs` 的失败状态按实例保存，回滚仍继承故障包的 40 秒退避。建议新部署/显式回滚获得一次立即尝试机会，同版本崩溃仍保留退避；增加失败版本→健康回滚的回归。若改持久字段，必须同时满足版本标记和 Node Updater reader 规则。
3. **BKO-VW-013：native 运行证据不完整（中优先）**。`app_mgr.rs::report_state` 将 PID/start_time 写为 0；无输出的故障入口有时引用同一日志文件里旧 Vaultwarden 的尾部作为本次错误，未暴露实际 exit 42。应上报真实进程身份，按启动尝试或日志偏移关联日志并保留退出码。

以上保存为本地待提议题，未创建外部 issue。0.0.3 成功升级还出现一次 `staging handle expired` 清理警告；任务和数据均成功，先记待确认的 SDK/服务端清理竞态，不据此认定部署失败。可选系统服务的 stop 设置、缺失模块日志属于本实验精简环境观察，未扩大为本轮缺陷结论。

## 重跑依据与下一步

关键顺序（源包、计划路径均为测试命名空间内路径）：

```bash
buckyos app fetch /mnt/lab/vaultwarden-native-0.0.2.pikg --plan /mnt/lab/plan-002.json
buckyos app install /mnt/lab/vaultwarden-native-0.0.2.pikg --plan /mnt/lab/plan-002.json
buckyos app status did:bns:vaultwarden-native-probe.lab
buckyos app stop did:bns:vaultwarden-native-probe.lab
buckyos app start did:bns:vaultwarden-native-probe.lab
buckyos app install /mnt/lab/0.0.3/dapp_dist/vaultwarden-native-0.0.3.pikg
buckyos app rollback did:bns:vaultwarden-native-probe.lab
```

实际调用附加明确 Zone/网关 endpoint、短时 owner token-file、non-interactive/yes、5m timeout；首次 fetch 的 input 指定 node_id=ood1、os=linux、arch=x86_64。token、密码及原始回执不公开。首次引导的自制 TOML 模板曾因紧邻 JSON 花括号触发模板语法错误，格式化后标准 boot 成功；不计平台安装失败。

原始命名空间脚本、包、CLI 回执、rootfs、停机备份和构建日志保存在 `private/linux-native-zone-20261227/`，仅是实验重跑材料，不是另一套生产安装器。归档脚本保留原 `/tmp` 路径，重跑须重新创建隔离实验目录，不能直接对宿主 `/opt/buckyos` 执行。上轮完整实现补丁保留，本轮仅更新记录和相关说明。

下一步先处理 BKO-VW-011，再回归 BKO-VW-012/013；随后验证 native 卸载 retain/delete、附件/客户端与恢复。动态库闭包、实例配置、严格子进程收容和资源限制仍未完成。HTTPS/SN、204 独立 native 实例、跨 OOD、Windows 都待后续安排；保持 204 与容器基线不动。

平台说明更新作为 [增量补丁](../patches/buckyos-native-zone-notes.patch)保存，先应用上一轮 native 实现补丁，再应用本补丁；SHA-256 `7175d832d4168308fef944503f90fbf1822381d656b1c3a53af855827cff7f56`。只调整 SDK 中文指南、内部说明和三份内置手册引用，不改协议、共享类型、落盘结构或运行依赖。
