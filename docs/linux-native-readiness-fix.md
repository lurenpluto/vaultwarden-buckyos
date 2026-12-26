# BKO-VW-011：安装就绪门禁与失败恢复

日期：2026-12-27。结论：**源码已修复，并在全新本地独立 Zone 通过标准 native PIKG 回归**。204 未连接、未修改；原容器版保留。没有提交、推送或对外提单。

[机器证据](../evidence/20261227-linux-native-readiness.json) · [增量补丁](../patches/buckyos-install-readiness.patch) · [修复前复现](linux-native-zone-validation.md)

## 问题与修改

修复前，普通非 RDB App 发布节点配置即完成安装。入口 `exit 42` 的 0.0.4 任务也是 Succeeded，安装记录和 last_successful 指向故障包，实际没有进程、网关 500，必须人工回滚。

本轮复用现有能力：

- scheduler 用 `aggregate_deployment` 核对完整部署身份、NodeConfig 和有效健康报告。配置发布后保持 `Scheduled`；运行应用达到期望健康实例数后才写 `Installed/Completed`，旧 task/generation/包、过期或未来时间的报告不能完成任务。
- 明确部署/启动失败，或 `Scheduled` 后 180 秒仍未就绪，返回不可重试的 `ActivationFailed`。升级前使用既有 `AppUpgradeSnapshot` 保存旧 spec/安装记录；有匹配的上一条 `Installed` 记录时，按 spec 修订号 CAS 恢复并重新调度。没有可恢复基线的首装保留失败状态供排查。并发的新部署不会被旧失败任务覆盖。
- Control Panel 接受普通应用的 `Scheduled` 状态，激活等待窗口为 210 秒；成功后才完成任务并执行已有包保留清理。复用现有重启恢复与任务对账入口，不新增轮询服务。
- 关闭自动启动的安装不要求进程运行；静态网页等待内容落地与网关证据；按需启动模型包保留原配置完成语义；RDB 升级仍沿用原数据验证与激活记录。

没有增加依赖、服务、协议字段、持久数据结构或 schema 版本。既有 Node Updater reader 可读取同一 snapshot 格式。同步中文 SDK/调度流程文档及运维、应用开发、发布手册；只更新中文 doc/sdk 原稿。

代码入口：`src/kernel/scheduler/src/install_plan_executor.rs`、`install_plan_upgrade.rs`、`install_plan_recovery_tests.rs`，以及 `src/frame/control_panel/src/app_install_deployer.rs`。`buckyos-api/src/app_lifecycle.rs` 仅更新既有说明，不改共享类型。

## 实际回归

全新 `native-lab.test` / `ood1`，mount/net/PID/UTS 独立，只有 loopback 与 TEST-NET dummy 网卡，无外网出口、无 Docker socket。标准 provision 激活；owner 通过网关的 SDK 密码登录；标准 CLI 写 native 策略、fetch/验包、install/upgrade/rollback、status/task get、start/stop。没有手工写应用 spec/安装记录，没有替换 Repo 或包定位，没有手工触发故障恢复。

复用上轮**完全相同字节**的 0.0.2、0.0.3 和故障 0.0.4 PIKG。Vaultwarden ELF 为 1.38.0，Web Vault 仍含原 VW-CLIENT-001 修复。本轮没有修改第三方源码。

| 场景 | 任务结果与实际运行 | 数据 |
| --- | --- | --- |
| 0.0.2 冷安装 | Succeeded；进程先启动、网关先 200，任务随后成功；status 为 READY、当前部署 healthy | 创建专用合成账号和第 1 条记录 |
| 停止/启动与升级前备份 | 标准启停成功；停止后备份，再关闭注册 | 1 用户、1 条记录，quick_check=ok |
| 0.0.2 → 0.0.3 正常升级 | Succeeded；新包对应实际进程，READY | 原条目保留，并新增第 2 条 |
| 0.0.3 → 故障 0.0.4 | **Terminal / Failed，ACTIVATION_FAILED**；自动恢复旧 0.0.3 spec 与安装记录，last_successful 仍是原健康部署 | 重新登录可见两条记录；未回退到升级前数据库 |
| 自动恢复后的网关 | 1 秒采样观察到约 6 秒的 500 窗口后恢复 200；真实旧包进程重新启动 | quick_check=ok，配置/密钥/测试文件摘要不变 |
| 标准显式 rollback 至 0.0.2 | Succeeded 后 READY | 两条记录仍在 |
| 再次升级至 0.0.3 | Succeeded 后 READY；失败任务没有卡住后续安装 | 两条记录仍在 |
| 运行进程 SIGKILL | 只终止通过 UID/包路径校验的实验进程，**7.048 秒**自动重启，出现不同 PID，网关恢复 | 新登录、同步与摘要再次通过 |
| 最终停机 | 标准 stop 完成，进程退出，保存最终副本；随后关闭整个实验命名空间 | 最终副本 1 用户、2 条记录，quick_check=ok |

故障回执包含 `spawn_failed` 及本次包路径/进程，标准 `task get` 回读为 Failed，不能与 CLI 连接失败混淆。恢复后的 `desired_deployment` 和 `last_successful_deployment` 与正常 0.0.3 基线相同，没有把 0.0.4 记为成功。

HTTP 首页、`/api/config`、修复 JS 为 200，未认证 `/api/sync` 为 401，WebSocket 101/SignalR 检查通过。实际进程 UID/GID 65534、NNP=1、seccomp=2，无平台 App token。该 UID 仅用于无其他业务的隔离实验，共享 OOD 仍应配置专用账户。

## 自动化与构建

- 安装状态机专项 28 项通过，包含本轮新增的 7 个测试；缺失/过期/旧身份/未知健康、配置不匹配、失败首装、超时和失败回退、并发替换、关闭自动启动、静态网关证据、重启后继续对账均覆盖。
- scheduler 全包 139 项 + 集成测试 22 项通过（已包含上述专项，不能重复相加）。Control Panel 安装相关 59 项通过。
- 标准 `buckyos-build.py --target=x86_64-unknown-linux-gnu -s scheduler control_panel` 通过，包含 SDK/CLI 准备；Rust 1.95.0。新二进制摘要见机器证据，相关日志保留在 private。
- `git diff --check`、增量补丁反向适用检查、公开 JSON/链接与敏感内容检查通过。

没有执行全 workspace Cargo 测试或完整发布构建。非 native 容器/静态网页的实际 Zone 回归、真实 RDB 数据迁移未执行，仅相关单测通过。实验复用上轮其余核心二进制；精简 rootfs 仍有缺失可选服务日志，不作为完整系统健康验收。环境准备漏复制官方 `storage/named_store.json`，补齐后重做预检；CLI 参数顺序/文件语法修正属于实验准备，不记为平台故障。

## 边界与继续保留的问题

安装时观察到就绪，不保证进程未来不会崩溃，也不替代业务验收。没有新建任务的同版本 `satisfied` 响应不执行新的健康检查。旧代码写出的历史 Installed 记录不会被本次修复追溯认证为健康。

失败任务结束、旧配置恢复、旧进程真正健康是不同的时点；必须回读状态与业务。恢复只切换程序配置，**不降级或复制应用私有数据库**。本次各包共用同一 Vaultwarden ELF，未测试跨服务端 schema 的降级；有迁移需求时仍需应用感知的兼容检查和备份。

- **BKO-VW-012**：跨部署退避未改。本次首次故障即恢复，未累积上轮 40 秒退避，不能据此关闭该问题。
- **BKO-VW-013**：PID/start_time 仍为 0；本轮另外检查真实 `/proc`。退出码与按尝试关联日志仍待补齐，历史旧日志混入证据保留。
- **staging 清理警告**：冷安装、正常升级、故障升级和再次升级均出现 `staging handle expired`；任务真实结果和数据不受影响，先保留为待确认的清理幂等性/状态语义问题，不把警告当安装失败。
- DOMAIN 仍通过停止应用后写私有 config.json 设置；配置输入能力 BKO-VW-004 保留。两条数据为不含真实秘密的 opaque API 夹具，不是 Web Vault 解密、客户端同步或附件 API 验收。

后续统一反馈 012/013 及清理告警；继续本地 native 的卸载 retain/delete、客户端/附件与恢复、动态库闭包。HTTPS/SN、跨 OOD、Windows、204 独立实例仍待后续安排；本轮不扩大部署范围。

## 重跑与留存

本补丁接在 `buckyos-linux-native.patch` 和 `buckyos-native-zone-notes.patch` 后，基线仍为 `a99e27235a4604507e87bcdb9cf94e9d27cdde4e`。补丁摘要及源文件摘要见机器证据；旧报告与补丁未覆盖。

原始命令封装、日志、平台 rootfs、PIKG、虚构凭据、升级前及最终备份放在忽略目录 `private/linux-native-readiness-20261227/`。脚本是隔离测试材料，保留 `/tmp/vw-native-011-20261227` 路径，重跑时应新建隔离目录，不能直接作用于宿主安装。宿主无 `/opt/buckyos`，实验服务全退出，Docker 清单与实验前一致。
