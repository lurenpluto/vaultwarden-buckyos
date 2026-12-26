# Linux native PIKG：能力核对与最小改造方案

> 本页保留实现前的能力核对快照；后续本地代码与实测见 [最小链路验证](linux-native-local-validation.md)。本轮实现没有连接或改动 204。

日期：2026-12-27。范围：Linux x86_64 OOD 上的独立实验应用；保留当前 0.1.1 容器版、既有虚构数据和网关/SN。Windows 延后，ARM64 暂不声明支持。

结论：现有 PIKG 能装入真实 ELF 和 Web Vault 文件，平台也已有 native 进程生命周期基础；普通第三方二进制 App 的调度、入口和执行身份尚未接通。本轮完成源码核对、离线封包和节点只读检查，没有安装 native App，也没有修改平台实现。

## 基线和实测结果

| 项目 | 本轮结果 | 边界 |
| --- | --- | --- |
| 平台源码 | `a99e27235a4604507e87bcdb9cf94e9d27cdde4e`，0.7.1 | 与运行节点分开记录 |
| 授权测试 OOD | 0.7.1，分发 build `a8b04f04c17c7b966fdadc5113c0bf2685887cb4:linux:x86_64`；Ubuntu 26.04.1，glibc 2.43 | 不等同当前源码已部署 |
| 运行检查 | 当前源码的只读 check.py 在目标执行，Activated / Running，退出 0 | 未做重启或故障注入 |
| 容器基线 | Vaultwarden 1.38.0 / Web Vault 2026.11.5，healthy；三个应用容器的 ID、启动时间均未变 | 未读写业务库 |
| 离线 native 子包 | CLI/SDK 0.7.233，doctor healthy=true、build、pack、info 全部通过 | target compatibility 未检查；没有安装预检 |
| 归档内容 | `amd64_linux_app`；ELF 摘要与容器内一致，执行位 0755；304 个 Web Vault 文件（389 个归档条目含目录）保留 | 原服务端未修改；网页仍含 VW-CLIENT-001 修复 |
| 宿主机依赖 | 当前官方 ELF 在容器中依赖完整；按宿主机库路径解析，缺 `libmariadb.so.3`、`libpq.so.5` | 未执行宿主机服务；补这两个名字不代表传递依赖已全部解决 |
| 目录权限 | 当前容器应用数据根目录是 0777，父路径为 0755 | 未检查所有文件权限，不能据此断言文件内容均可读；非 root 并不等于应用隔离 |

离线探针版本 `0.0.1`，合成 DID `did:bns:vaultwarden-native-probe.lab`，未签名；包 SHA-256 为 `68854725dc7eb5651ce7fdf6a31f511c826a5f189f5fc64c42a9db86cf63b2fd`，145909083 字节。它仅证明文件可以封装，未附尚待定义的 native 启动契约和缺失运行库，不是可部署版本。模板见 [native-probe](../packaging/native-probe/README.md)，脱敏结果见 [机器报告](../evidence/20261227-linux-native-audit.json)。包和原始回执留在 `private/linux-native-audit-20261227/`。

额外的 Cookbook check 未通过：本机 Node 24.12.0 的 `execFile` 调用该分发包 Node launcher 时，子进程退出 0、stdout/stderr 均空；直接执行、文件重定向和 Python 子进程则得到有效 JSON。已保留最小观察，尚未定位原因或用目标原装 launcher 复测，不能记成包损坏或平台 native 安装失败。第一次 doctor 因从另一工作目录调用、payload 超出 CLI 读路径而 healthy=false；改在探针工程根目录运行后通过，属于工具使用边界。

## 现有链路：复用什么、缺什么

以下路径均相对 BuckyOS 仓库；以本轮源码为准。

| 环节 | 已有实现 | 本轮确认的缺口 |
| --- | --- | --- |
| PIKG / AppDoc | `src/kernel/buckyos-api/src/app_doc.rs` 的 `amd64_linux_app` / `aarch64_linux_app` 及 selector；CLI 的 path 来源和 tar.gz 子包 | CLI 没有 native init 类型，但手写现有元数据可打包；缺受检的二进制启动契约 |
| 准入与确认 | `src/kernel/buckyos-api/src/product.rs` 已识别 NativeBinary；Full 的 user_service_apps 放行；`pikg_trust.rs` 将 dapp 判为 NodeCode，已有风险确认 | 不应另造认证流程；需在现有安装计划中明确 host-native、执行身份、目标支持和目录边界，并由执行端再次校验 |
| 调度资格 | `src/kernel/scheduler/src/system_config_agent.rs::create_service_spec_by_app_config` | 普通无 script 的 App 被设置 need_container=true；仅有 native 包不能据此获得 native 节点资格 |
| 运行模式 | `src/kernel/scheduler/src/app.rs::app_run_mode`、`build_app_service_config` | 普通 App 除无容器节点的 script 外默认 Container；有容器节点要求镜像/agent/script，Native 分支仍要求 script |
| 节点加载 | `src/kernel/node_daemon/src/app_loader.rs::resolve_runtime` | Native 普通 App 只接到 NativeScript；HostScript 仍调用 Worker 容器。已有平台 `_app` 字段不证明宿主机 ELF 可运行 |
| 进程生命周期 | `src/kernel/node_daemon/src/native_app.rs` | 可复用 PID+启动时间、部署身份、端口就绪、5～300 秒失败退避、日志、10 秒有界进程树停止和重启后接管；无需另一套守护进程 |
| 进程身份 | `service_pkg.rs::spawn_detached_with`；`src/kernel/node_executor/src/spawn.rs::drop_privileges` | NativeProcess 当前启动不降权且继承父环境，节点 daemon 是 root；Executor 已有降权做法，但它的私有函数/任务协议不是 App 常驻进程 API |
| 端口 / 路由 | scheduler 的 service_ports、AppInfo；`boot_gateway.yaml` 的 forward_to_app / forward_to_service | 同节点已转向 127.0.0.1:分配端口，与 Docker 无关；接通实例上报即可复用，当前未对 native 实测 |
| 数据 / 升级 | app_data_dir、DeploymentIdentity、正式 stop/start/upgrade/rollback/uninstall 链路 | 新运行时必须接全操作和权限处理；不能复用容器分支的全局可写目录策略，也不能把 SQLite 当 managed RDB |

Lite Deno 自有脚本只有有限文件、网络和环境权限，没有 `--allow-run`；不通过给 Deno 放开 subprocess 来伪装二进制 native 支持。`ServicePkg` 的 kernel_pkg.toml/按名字找程序属于系统服务路径，也不把 Vaultwarden 注册成内核服务绕过 App 准入。

## 最小改造建议（尚未实现）

建议拆成三个可审查变更。第一版只做受信任、单写实例的 Linux App，不增加 Windows、自动迁移或多活。

### A：明确 native 选择、启动契约和节点放置

- 保留 `AppType::AppService`、现有平台子包、`AppRunMode::Native` 和 `NodeExecutionSpec`。显式声明 host-native，不能因为节点安装了 Docker 就忽略 native 请求，也不能把现有 `_app` 包的旧行为全部悄悄改变。
- 优先复用 `service_config_tips.runtime_caps` 传递显式选择。建议新增已知 capability 的语义；名称和版本门槛在实现时冻结，当前模板未填入猜测字段。旧节点不认识该能力时必须在预检拒绝，不能依赖它忽略配置再部署失败。
- 启动契约建议是包内一个带 schema_version 的小清单，仅声明包内相对入口和 argv；目录、端口、UID/GID 来自平台。对比固定 `start` 约定，清单更容易在安装前检查入口、版本和路径越界；沿用现有 PIKG 封装，不新增 AppDoc 顶层类型。禁止绝对路径、越出包的符号链接、shell 拼接参数和以包内容指定 root。
- 调度器同时处理 need_container、精确 OS/arch 子包选择、Native 模式和节点能力校验；full Linux 有 Docker 也应能选 native。容器包、Deno、Agent 和 Model 保持原语义；不做不同架构的二进制回退。
- 实验实例绑定指定 OOD，复用现有 node_affinity / 节点标签匹配。当前普通 App 未提供完整的持久数据节点放置契约，必须补齐指定目标的输入和回读，不能把 `single` 当作“永远在原节点”。节点离线时显示等待，不去另一节点新建空 SQLite。

### B：接入现有 NativeProcess，补执行身份与文件边界

- 在 AppLoader 增加内部二进制运行分支，复用 package 下载/验包、部署身份、NativeProcess 和 reconciler。部署、启动、状态、停止、升级、回滚、删除、诊断预览均需覆盖；仅增加 start 不算完成。
- 复用 Node Executor 的降权原则及已有 libc 能力，给该分支提供明确的非 root 服务账户、受控补充组和 no-new-privileges；账户绑定由平台控制，不借用 owner 的登录账户或 Agent 的 host_account 授权。降权失败即停止，不能退回 root。是否抽出共享函数应在实现时审查，避免引入另一个作业系统。
- 清理继承的 daemon 环境，按白名单传入服务需要的变量；复用 native_runtime_env 的宿主机路径和 BUCKYOS_SERVICE_PORT，但不无条件给第三方程序传不需要的设备/应用凭据。入口以前台进程运行，包装脚本最后 exec，平台继续管理 PID 与进程树。
- 新实例数据、缓存、日志、临时目录按实例创建并限定所有权；程序和网页包只读。复用已有应用目录布局，检查父目录可遍历，不 chmod 现有容器或整个用户 home。既有持久目录可能是 0777，不能把“自己目录 0700 + 专用 UID”宣传为完整沙箱。
- **进入共享 OOD 前的硬门槛**：验证进程不能写系统配置、原容器数据、其他应用目录或只读程序包。优先核对已有 Linux 隔离机制能否为该子进程提供只读宿主文件视图、仅开放自身可写目录；当前所查 NativeProcess/Executor 路径未接这类文件系统限制。可研究 Linux mount namespace，但这属于待实现能力，不能声称现有 Executor 的路径策略会约束任意 ELF。若需要新依赖或通用沙箱组件，先明确方案和授权；未达到门槛时继续在独立测试环境验证，不在共享 204 裸跑。
- 就绪先复用已分配 TCP 端口；发布验收另外检查 `/alive`、业务登录和附件。TCP 可连接不等于数据库、认证和同步均正常。记录退出/端口冲突等原因，不能自动杀掉不属于本实例的占端口进程。

### C：Vaultwarden 包适配及验收

- 保留目前已验证的服务端与修复网页作为对照。第一轮优先评估从同一镜像提取所需私有动态库，完整验证 loader、传递依赖、ABI、CA 和许可证；库随应用包部署，不用 apt 改共享 OOD，不把整套容器 glibc 直接覆盖宿主库。
- 另一条减小依赖的路线是 SQLite-only 源码构建。上游当前 [Cargo.toml](https://github.com/dani-garcia/vaultwarden/blob/main/Cargo.toml) 的 sqlite feature 可使用 bundled SQLite，mysql/postgresql 分开选择。本轮只核对该能力，没有拉取源码、构建或新增依赖；切到 main 构建会成为新的服务端基线，不能再宣称字节等同现有 1.38.0 官方镜像。Git 引入仍明确 main，构建结果记录实际 commit。
- 适配入口把分配的 BUCKYOS_SERVICE_PORT 映射到 ROCKET_PORT，ROCKET_ADDRESS 设为 127.0.0.1，DATA_FOLDER 指向本实例 BUCKYOS_DATA_DIR，WEB_VAULT_FOLDER 指向只读包。使用专用临时目录和 umask 077。不能继续监听固定 8080，也不抢占当前容器宿主端口。
- DOMAIN 使用 native 实验实例独立 HTTPS 域名。短期可从实例私有配置读取少量 Vaultwarden 原有配置，严格校验 URL，注册默认关闭；不开放 admin、不把口令写入 AppDoc。通用结构化实例配置仍跟踪 BKO-VW-004 / #958，不在 native MVP 中扩成完整配置中心。
- native 和容器必须不同 AppId、OS 运行身份、数据目录、端口及入口。第一轮从空目录初始化；后续恢复只用一致性备份写到新目录，绝不让两个进程同时打开原 SQLite 或共享可写附件目录。

## Gateway / SN 不需要为 native 重做

期望链路仍是：Bitwarden 客户端 → 原有 HTTPS/SN/RTCP → OOD gateway → `www` 的本机分配端口 → native Vaultwarden。Vaultwarden 自行认证；已有 guest/public 路由和 WebSocket 转发继续复用，端口仅 loopback，不额外公网开放。

本阶段限定服务与网关位于同一个测试 OOD，不能由此推断仅 loopback 监听的服务已具备跨节点直达能力。BKO-VW-002 的 well-known、009 的显式 Host 端口、010 的 SN 可观测性保留为独立问题；native 支持不依赖先解决它们，也不能将容器版 SN 通过直接算给 native。

## 验证顺序与停止条件

1. **已完成：离线能力探针。** 真正的 ELF/网页打入 Linux 子包，校验摘要、执行位、平台 selector；记录运行库缺失。无在线 install/plan、无 native 服务运行。
2. **下一步：平台最小实现的本地验证。** 正反例覆盖 Linux/错误架构/不支持节点、普通容器保持原模式、缺入口和越界路径、非 root/环境清理/目录权限、端口冲突、崩溃退避、主动停止、升级失败。使用合成服务和临时状态目录；NativeProcess 重建接管在隔离夹具中测，不重启共享 OOD 的 node-daemon。
3. **随后：正式链路的隔离环境验收。** 正式 PIKG inspect/owner 确认/submit、状态 READY 与真实业务探针；验证 native stop/start、重建接管、数据保留、回滚与 retain/delete，保存前后摘要。老包兼容与准入拒绝均有回归。
4. **204 并行实验。** 只有平台变更通过前述验证并明确 rollout 影响后，再按正式升级流程部署必要平台组件；不能为单 App 调试直接替换正在运行的共享 scheduler/node-daemon。保持容器对照，独立 native App 用虚构账号验证公网登录、双端同步、附件、备份恢复。延用既有独立 RTCP 夹具做长离线，不能断共享隧道、网卡或全局防火墙。

任一隔离、ABI、数据目录或节点能力检查失败就停在该层。204 的基础服务/对照应用不得因为 native 演练重启；涉及平台统一升级的窗口要单独安排。无容器 Windows 和多 OOD 自动迁移不进入本轮验收。

## 变更面与兼容要求

- 实现入口主要在 `src/kernel/buckyos-api/src/{app_doc,app_mgr,app_schema,product,pikg_trust}.rs`、`src/kernel/scheduler/src/{app,system_config_agent}.rs`、`src/kernel/node_daemon/src/{app_loader,native_app,service_pkg}.rs`；安装预检/确认检查 `src/frame/control_panel/src/app_installer.rs` 和 websdk 消费方。
- 本轮未更改上述文件。优先避免改变 AppDoc/NodeExecutionSpec/NativeProcessRecord 的已有形状；新增包内清单也属于协议，需明确版本及旧包行为。若后续改变已发布的持久配置、账户绑定或进程记录结构，按平台规则升格式版本、更新 readers.toml，并提供从上一正式版迁移和测试，不能塞默认值掩盖未知旧格式。
- 不把 Vaultwarden SQLite 格式纳入平台 managed RDB；应用升级由上游处理，包回滚不自动等同数据回滚。原数据库、附件与必要密钥/配置的备份恢复继续作为应用责任验证。
- 同一实现变更检查 `sdk/zh_CN/app-script-host.md`、`sdk/zh_CN/app-port-existing.md`、`doc/zh_CN/reuse-for-apps.md`、buckyos_app_dev / buckyos_dev_release / buckyos_admin 手册，以及 Cookbook；仅改中文定稿。SDK 的 doctor 应区分“包有效”和“目标可运行”。
- 不新增内核服务、Cargo workspace 成员或 gateway/SN 配置；若实现需要新增通用组件或依赖，先形成具体审查项。本轮未运行 Cargo/build/DV，它们对尚未修改的平台实现不构成新通过证据。

平台跟踪继续收敛到 [BKO-VW-001](platform-findings.md#bko-vw-001通用-native-托管) / 既有 #769，配置和数据边界分别关联 BKO-VW-004/005。此轮未新建或评论 GitHub issue。
