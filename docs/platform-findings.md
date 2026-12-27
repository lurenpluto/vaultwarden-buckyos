# BuckyOS 平台问题与改进建议

## BKO-VW-015：Desktop 打开不允许内嵌的第三方页面

2026-12-27 用户报告浏览器桌面打开 Vaultwarden 后出现“拒绝连接”。本轮公网首页/健康/配置均 200，匿名同步 401；SAMEORIGIN 与 CSP frame-ancestors 仍排除跨域 Desktop。未修改或重启 OOD，未做 Desktop 登录回放。见 [只读证据](../evidence/20261227-desktop-embedding-readonly.json)。

应用的嵌入策略保持有效；新增平台需求聚焦电脑端打开方式声明、友好提示和新标签页入口。现有 mobile_browser_open 与手机菜单可以复用，#863 已关闭；#895 的 ready 后超时与此相关但不同。已提交 [#980](https://github.com/buckyos/buckyos/issues/980)，关联 #863/#895；[提交正文](issue-submissions/desktop-embedding-fallback.md)与[回执](../evidence/20261227-desktop-embedding-issue-submission.json)已保存并逐字回读。未改平台源码，等待负责人设计审核和版本交付，不直接删除应用响应头来适配。

## 2026-12-27 跨 Zone 自由安装补充

本轮分别给 [#958 实例配置](https://github.com/buckyos/buckyos/issues/958#issuecomment-8121792826)、[#955 镜像冷装](https://github.com/buckyos/buckyos/issues/955#issuecomment-8121793669)补充具体分发目标、阻塞与验收要求，逐字回读一致。平台须经过设计审核和正式版本交付；两个 Zone 同包冷装、独立数据和 owner 受控初始化仍待实测。

[本地首次账号初始化](first-account-initialization.md)复用上游邀请、注册与登录，补充超时、恢复与管理入口收尾。该工具不等于平台 owner 鉴权、实例配置、PIKG 冷装已支持；不能直接挂到公网作为匿名初始化入口。本轮没有新平台缺陷、没有扩大平台原型、没有操作 204。

> **评审状态更新（2026-12-27）**：[统一评审与提交](platform-issue-review.md)以线上 #769/#858/#919 的既有决定重新划分问题。历史“已修复”仅指本地候选验证；011 是完成语义/恢复机制提案，014 的已证漏删属于新增 Binary 原型。平台是否采纳、如何实现和何时发布由负责人审核。已创建 [#975](https://github.com/buckyos/buckyos/issues/975), [#976](https://github.com/buckyos/buckyos/issues/976), [#977](https://github.com/buckyos/buckyos/issues/977), [#978](https://github.com/buckyos/buckyos/issues/978), [WebSDK #30](https://github.com/buckyos/buckyos-websdk/issues/30)，并向 [#769](https://github.com/buckyos/buckyos/issues/769#issuecomment-8118365872)、[#958](https://github.com/buckyos/buckyos/issues/958#issuecomment-8118366207) 补充证据；5 条 issue 与 2 条评论均逐字回读一致。未发布平台补丁。
证据等级：源码确认、容器实测、Zone 实测、公网/SN 实测。未验证的猜测不写成缺陷。每条记录必须保存复现入口、基线、实际/期望、临时处理及平台建议；修复后追加回归结果，不删除原始现象。

2026-12-26 已完成 [Issue 分流与提交](issue-triage.md)：#955/#956/#957 为 3 个 Bug，#958 为容器实例配置议题；已向 #769/#806 补充证据并回读。Cookbook 源目录 main 已提交 `b6015c1`，154 项离线测试通过，尚未推送。后续产品实验已通过独立数据恢复，并补到容器重建遗留空匿名卷的证据；现已提交 [#978](https://github.com/buckyos/buckyos/issues/978)。后文各阶段的“未提单/已修复”保留为当时状态，以本页顶部和统一评审中的最新状态为准。

| ID | 主题 | 当前证据 | 对本阶段的影响 |
| --- | --- | --- | --- |
| BKO-VW-001 | Linux native 执行契约与生命周期 | 独立 Zone 安装就绪、失败恢复、retain/delete 业务数据与重装通过 | 014 本地已修复；204/SN、运行依赖闭包与包缓存 GC 待验收 |
| BKO-VW-002 | 应用域名的 `/.well-known/*` 被系统接管 | 容器 200、节点与 SN 入口 404 已复现 | 影响应用完整路由及客户端关联能力 |
| BKO-VW-003 | 第三方客户端与 BuckyOS 网关登录的边界 | Zone/SN 未认证 401、跨网络双端 Web Vault 已实测；iPhone 登录/手动同步/同域自动填充/双向附件通过，扩展待验证 | 应用入口允许 guest，Vaultwarden 自行认证 |
| BKO-VW-004 | 第三方服务配置缺少统一的结构化输入 | 当前文档/代码边界确认 | DOMAIN 等配置需选定可复现的传递方式 |
| BKO-VW-005 | 有状态单实例的数据位置与升级恢复 | native 升级/失败恢复、retain/delete、真实网页客户端及空实例附件恢复通过 | schema 迁移、跨节点和 native 公网/SN 仍待验证 |
| BKO-VW-006 | 上游镜像声明的匿名卷可能在重建后遗留 | 本地和 Zone 重建遗留均已复现 | 需要明确第三方镜像卷声明的管理策略 |
| BKO-VW-007 | Cookbook 隐藏明确的登录错误 | 真实错误、合成 SDK 与终端测试 | 提示已修复；账号本身未修改 |
| BKO-VW-008 | Docker 29 嵌套 OCI index 的加载与身份判断 | Zone 启动失败，源码对应，预载原镜像后恢复 | 自动首装被阻断，当前有人工预载步骤 |
| BKO-VW-009 | Host 显式默认端口无法匹配应用 | 节点与 SN 入口实测 | 默认浏览器格式可用，显式 :443 返回 403 |
| BKO-VW-010 | SN 路径、会话归属与隔离演练 | 认证业务及隔离 RTCP 自动重建实测 | 补充诊断/演练建议；本轮未确认新平台转发故障 |

## 2026-12-27 独立 native Zone 补充

标准冷安装、启停、包版本升级/显式回滚和数据保留通过；失败升级闭环不通过。实际证据、源码位置和边界见 [独立 Zone 报告](linux-native-zone-validation.md)。本轮没有连接 204，没有新建外部 issue。

| ID | 优先级 | 已确认现象 | 建议 |
| --- | --- | --- | --- |
| BKO-VW-011 | 高 | 故障入口 exit 42，安装任务 Succeeded、last_successful 指向故障包，实际 NOT_READY/无进程/网关 500，无自动回滚 | 复用部署身份和节点健康观测，区分配置提交、激活成功和已验证健康基线；普通应用也有失败恢复语义 |
| BKO-VW-012 | 中 | 显式回滚继承故障包的 40 秒退避；任务完成 33.505 秒后旧版进程才启动 | 新部署/回滚可立即尝试，同版本失败继续退避；持久结构变化须走版本/reader 规则 |
| BKO-VW-013 | 中 | native 状态 PID/start_time=0；静默退出可能引用旧版本日志尾部，exit 42 未直接返回 | 真实进程身份、退出码及按启动尝试关联日志 |

BKO-VW-001 已从执行夹具推进到正式本地安装；BKO-VW-004 的 DOMAIN 配置仍通过应用私有 config.json 人工设置。BKO-VW-005 新增两条数据在升级及两次回滚后保留，但仅包版本变化，没有 Vaultwarden schema 迁移、附件 API 或卸载删除验收。一次成功升级的 staging lease 清理过期警告先留待核对，不视为部署失败。新问题只作本地议题候选，后续需独立修复与回归，尚未提单。

## BKO-VW-011 修复回归（2026-12-27）

[修复报告](linux-native-readiness-fix.md)和[机器证据](../evidence/20261227-linux-native-readiness.json)：复用部署健康汇总、Scheduled 和安装快照，0.0.4 任务现在为 Failed / ACTIVATION_FAILED，自动恢复 0.0.3；网关约 6 秒恢复，两条新旧数据和私有文件摘要保留。正常升级、显式回滚、再升级及 7.048 秒进程崩溃自愈通过。源码已本地提交 `36732066e`，未推送或部署到 204；以上修复前现象继续保留。

012 的跨版本退避、013 的 PID/启动时间/退出码及日志关联未修改；不能因本轮只累积一次短退避就关闭 012。staging handle expired 在四次本地文件安装操作重复出现，仍未确认根因，保存为清理幂等性/状态语义观察；后续统一反馈。没有新增 issue 或外部评论。

## BKO-VW-012/013 修复回归与 ABI 补充（2026-12-27）

[本轮报告](linux-native-runtime-recovery.md)、[机器证据](../evidence/20261227-linux-native-runtime-recovery.json)与`patches/buckyos-native-backoff-diagnostics.patch`（本地候选，未纳入本次文档提交）已保留，新改动未提交或部署到 204，未对外提单。上面的现象仍作为修复前证据。

- 012：复用失败 detail 字符串关联部署，结构不变。同部署四次失败自然累积退避后执行标准 rollback，健康版本比旧截止时间提前 30 秒启动；不同部署不继承等待，同部署仍退避。
- 013：现有 PID/start_time 反映真实存活且匹配部署的进程；登记 child 的退出码按身份缓存，exit 42/signal 9 准确；按启动尝试轮转，静默失败显示 `<empty>`，不带旧日志。supervisor 重启后的历史退出码可能 unavailable，单次长期日志大小仍未限制。
- ABI：原包借用开发宿主 libpq 的缺口已消除，16 个非 glibc 库及许可证随包，要求 GLIBC 2.39；204 glibc 2.43 实际装载通过。运行设备报告尚无 host_native，需要先配套更新平台，不能只上传应用包。
- 原业务数据、恢复后客户端解密和附件摘要通过。完整 workspace/Windows 未测；service_pkg 六项现有夹具因宿主 multicall sleep 改名而失败，独立复现已存档。
- 014 已提交 `91eab6aaf`，实验材料 `cffa12c`；历史缓存 GC、staging 清理告警、卸载错误顶层呈现、配置、资源限制和孤儿收容继续保留。

## BKO-VW-014：native delete 的监督日志清理边界（2026-12-27）

- 证据等级：本地独立 Zone 实测，基线 BuckyOS `36732066e` / Vaultwarden 1.38.0 / native PIKG 0.0.3。见 [卸载报告](linux-native-uninstall-validation.md)和[机器证据](../evidence/20261227-linux-native-uninstall.json)。
- 复现：标准 `app uninstall ... --data delete` 返回 Terminal/Succeeded，节点无 errors；五类实例目录删除，重装新库 0 用户/0 条记录，旧账号失效。随后对空实例再次 delete，`local/app_native/logs/<runtime_key>.log` 的 15,150 字节、inode、摘要前后完全相同，回执没有列出保留日志。
- 源码：`NativeProcess::supervisor_log` 独立于 `logs/apps/<runtime_key>`；`AppLoader::remove_instance` 停进程、clear_failure 和删除实例路径，未处理监督日志。进程记录已删除，不能把日志残留误写成进程仍运行。
- 分类：日志残留已确认；删除契约/诊断保留策略待确认，作为本地议题候选，未对外提单。建议 delete 时用现有精确路径删除和报告机制处理；若有意保留，则应返回 kept_paths 并说明保留期限。禁止以递归清空共享状态树作为临时修补。
- 临时处理：不手工删除或遮盖残留；整个隔离环境停机归档，原始日志仅留 private。未连接 204，容器不动。
- 关联观察：当前包被移除，但 0.0.2 与故障 0.0.4 两个历史解包目录仍在，普通文件共 466,082,009 字节；这是程序缓存，不是业务数据。共享引用/GC 策略待核对，不直接要求删光 Repo/NamedStore 内容。
- BKO-VW-005 本轮新增 retain 后原账号/两条记录可读、delete 后空库/新密钥、独立备份与相邻目录保留证据；不等同客户端解密、附件恢复或完整无残留卸载。

### 014 修复与客户端恢复补充

见 [本轮报告](linux-native-client-recovery-validation.md)及[机器证据](../evidence/20261227-linux-native-client-recovery.json)。上述为修复前证据；本轮明确 stdout/stderr 随应用数据 disposition，复用精确文件删除、父路径校验和现有节点回执，覆盖 NativeBinary/NativeScript/NativeAgent。真实轮转 `.log.1` 为 19,616,003 字节；retain 内容不变且列明 kept_paths，delete 两文件消失且列明 deleted_paths，相邻日志不变。58 项 loader 测试通过、2 项原有 ignored；定向构建和 all-target Clippy 通过。修改尚未提交或部署 204，没有对外提单。

BKO-VW-005 新增真实客户端证据：同机独立浏览器双向自动同步、200,704 字节附件往返；在线快照含数据库/附件/密钥/配置，恢复目标先证明为空，再由全新浏览器登录解密并核对附件明文摘要。BKO-VW-004 仍通过人工私有 config.json 设置 HTTPS DOMAIN/关闭注册，未声称平台配置输入已完善。平台证书及 native 公网/SN 未测。

**卸载错误呈现待验证（源码观察）**：节点清理错误会进入 `AppNodeRemovalReport.errors`，本轮单测验证路径异常会正确记录；当前 `Control Panel::removal_outcome` 只将这些错误写日志，不加入 pending。尚未在完整 CLI 任务中故意制造清理失败；不把“节点报错可读”写成“顶层任务一定失败”，后续检查 owner 可见结果与部分成功语义。暂不新增编号或 issue。

历史解包缓存 GC、BKO-VW-012/013、staging 告警、资源约束及子进程收容继续保留，原始证据不删除。

## BKO-VW-001：通用 native 托管

- 基线：BuckyOS `a99e27235`。
- 现状：`AppRunMode::Native` 的普通应用路径要求 script 包；`HostScript` 启动容器。Lite 自有 Deno 脚本不开放 subprocess 权限。
- 期望：owner 安装受信任的二进制服务时，明确入口、参数、OS 账户、目录、端口和升级语义。
- 当前安排：保留容器对照，先做 Linux x86_64 native；Windows 无 WSL 阶段延后。
- 2026-12-27 补充：真实 ELF/修复网页以 amd64_linux_app 子包通过 CLI 0.7.233 的 doctor/build/pack/info，执行位和摘要保留。仅证明封装有效，未做在线安装预检/提交或 native 启动。
- 调度缺口：need_container、app_run_mode、build_app_service_config 均需接通；加载器的 Native 普通 App 仍只接受 script。不能只增加启动函数或修改包 key。
- 执行基础：NativeProcess 已有部署身份、PID 防复用、端口就绪、退避、日志和进程树停止。generic spawn 没有降权且继承环境；Linux 节点 node-daemon 为 root。Node Executor 的降权逻辑可借鉴，但其工具路径策略不能自动约束任意 ELF。
- 隔离观察：现有实验容器数据根目录权限为 0777，父目录 0755；未修改，也未据此推断所有文件可读。专用非 root UID 本身不足以证明 native 无法写入其他应用，必须有文件边界验证；不把这项尚未隔离运行的风险写成已发生越权。
- 应用适配：官方服务端 ELF 在目标宿主机缺 libmariadb.so.3 和 libpq.so.5；属于镜像二进制外移时的运行依赖，不能当成 BuckyOS 必须全局安装数据库客户端库的要求。
- 建议和验收：[Linux native 最小方案](linux-native-pikg-plan.md)。进入共享 OOD 前先完成平台实现和隔离夹具回归；原容器不升级、不停机、不共用 SQLite。既有 #769 保留，本轮没有新增提单或评论。

### 2026-12-27 native 本地实现补充

最小链路已在未提交的本地源码接通，见 [验证报告](linux-native-local-validation.md)。复用 AppDoc 能力要求、节点绑定/affinity 和 NativeProcess；新增版本化入口、非 root 身份与文件隔离，未改 gateway/SN。实际 AppLoader 的文件越界反例、端口冲突、接管、撤销绑定、崩溃退避，以及原版 Vaultwarden 的网页/API/空 SQLite 重启已通过。

本轮发现：CLI app.json 未透传既有 req_capbilities，已保留配套补丁；Tokio 信号初始化需要匿名 UNIX stream pair，已按最小范围放行并回归，外部 UNIX socket 与 datagram pair 仍拒绝。NFS ZIP 返回类型及本机旧锁文件 API 不匹配作为独立构建前置事项记录。

仍未验收：正式 owner 安装与在线包加载、升级失败/回滚、retain/delete、真实业务备份恢复及 native SN。新增待补能力：cgroup 资源约束、脱离进程组子进程/孤儿收容、管理员账户与实例配置体验。此模式只用于受信任前台服务实验，不是通用容器沙箱。原 #769 与 BKO-VW-004/005 关联保留，没有新建或评论 issue，没有连接 204。

## BKO-VW-002：应用完整域名路由

- 源码入口：`buckyos/src/rootfs/etc/boot_gateway.yaml::get_service_info_from_req`。
- 实际：`/.well-known/*` 被转给 system-config，不受当前 Host 已选中应用的影响。
- 上游对应：`vaultwarden/src/api/web.rs` 的 `/.well-known/apple-app-site-association`。
- 复现：分别访问容器直连和应用域名的同一路径，检查 HTTP 状态、Content-Type、JSON 的 `webcredentials.apps`；保留两份响应。
- 期望：第三方独立应用域名下，该路由到达 Vaultwarden，同时系统自身域名的发现接口仍正常。
- 临时处理：尚未修改任何网关配置。
- 容器对照：2026-12-26 本地镜像返回 200 和有效 `webcredentials` JSON，见 evidence/20261226T074913Z-b08f70-container-smoke.json。尚未做 Zone 侧对照。
- 建议：owner 可声明第三方应用域名的路径归属，精确区分系统发现接口和应用接口；避免应用直接覆盖整份网关配置。
- 2026-12-26 Zone 实测：容器 /apple association 返回 200，有 webcredentials；相同请求经节点网关、默认公网、固定 SN IPv4 均返回 404。完整路径为 `/.well-known/apple-app-site-association`。普通 Web/API 正常，尚未修改网关规则。
- 回归范围：Vaultwarden 路径、Zone DID 解析、SSO、现有 App SDK 路由。

## BKO-VW-003：应用自行认证

- 2026-12-26 后续：第二台真实电脑从其他网络通过公网 Web Vault 登录、读取和编辑，第一端刷新前后均读到修改，OOD 数据库更新时间一致。证明当前 public/guest 入口可承载应用自己的真实网页认证与同步；不把它外推为扩展/手机兼容或本次会话已固定走 SN。

- 源码：`system_config_agent.rs::app_guest_allowed`、`boot_gateway.yaml::check_oauth`。
- 已有能力：访问范围的 guest Allow 可让无 BuckyOS Cookie 的请求到达应用。AppDoc 的 `allow_guest` 是初始设置，升级不会自动覆盖运行期策略。
- 期望：未认证 `/api/sync` 返回 Vaultwarden 的 401，而不是重定向到 BuckyOS 登录页面；合法客户端 Token 原样到达应用。
- 分类：集成配置约束，不预先定性为平台缺陷。
- 建议：安装/入口界面明确“由应用认证”的含义，避免把“入口允许访客”误读成业务数据公开。

## BKO-VW-004：服务配置输入

- 当前依据：`sdk/zh_CN/app-port-existing.md` 的环境变量章节及 AppLoader。
- 当前可用：镜像 ENV、入口脚本、`container_param` 的 `-e`。文档明确 `bash_envs`、`start_param` 目前不作为容器参数执行。
- 本实验需要：最终 `DOMAIN`、实验注册策略；管理令牌等敏感项不写入镜像或共享配置。
- 2026-12-26 核对：App 安装器直接复制 AppDoc 的 `service_config_tips.container_param`；Cookbook 的 `serviceConfig` 是验包断言，不是安装参数注入。当前选择生成含非敏感 `-e DOMAIN=https://...` 的目标专用私有包；通过离线校验，尚未实测安装风险确认和容器实际环境。
- 代价：同一应用迁移到另一个域名需要不同包内容；不适合作为最终的多用户发布方式。后续优先研究实例配置读取或正式配置输入，不把私有包方式当作平台通用能力。
- Zone 实测补充：容器中的 DOMAIN 与实际分配的 HTTPS 域名一致，ROCKET_PORT=8080，SIGNUPS_ALLOWED=false；guest/public 路由下 /api/sync 原样返回 Vaultwarden 401，无 BuckyOS 登录重定向。
- 建议：以后提供带敏感性、默认值、校验和变更/重启语义的配置声明。是否新增协议字段留待实验后决定。

## BKO-VW-005：数据与升级

- 2026-12-26 后续产品实测：1 个测试账号、1 个条目和1 个附件经公网 Web Vault 写入；停止实验容器后约 5.26 秒自动重建，新登录、字段和附件均保留。在线备份恢复到独立目录，全新浏览器能用原主密码登录并下载原附件，摘要一致。见 [产品验收记录](product-validation.md)。没有发现数据丢失；下面原有待验证项中的升级、卸载与跨节点部分仍未完成。
- 能力建议收敛：明确应用私有数据与 managed RDB 的备份边界；提供应用感知的备份/恢复入口，记录数据路径、镜像版本、快照时间和最近一次恢复结果；明确单写实例节点放置和跨 OOD 恢复切换。此次私有 SQLite 备份由实验脚本执行，不能宣称平台已有统一自动备份能力。

- 待验证：容器重建是否继续使用原数据；应用升级后配置是否保留；`single` 实例是否可能被重新调度到没有数据的节点；卸载保留是否可恢复。
- 本地验证只覆盖适配后的数据目录和 SQLite 初始化状态，不代表 BuckyOS 的调度与卸载流程已通过。
- 2026-12-26：本地停止、删除、重建容器后可以重新打开同一数据库；quick_check=ok。实际密码库条目与附件尚未创建。
- 建议：为本地持久数据明确节点放置规则；区分包回滚和数据回滚。Vaultwarden 数据升级由上游处理，不接入 BuckyOS managed RDB 冒充兼容性。
- 最终验收：测试账号、虚构条目和附件在重建/升级/恢复后仍可访问；备份包含数据库、附件和必要配置。

## 环境事项

本机没有 BuckyOS Zone、Docker socket 需要 sudo、uv 首次运行需要更新现有开发环境，均属于本次环境准备记录，不作为上述平台缺陷。

## BKO-VW-006：上游镜像隐式卷

- 2026-12-26 Zone 新证据：11:45 UTC 停止该实验容器后，BuckyOS 自动重建。旧 /data 匿名卷仍存在、0 个引用容器、目录为空。此项从源码/本地风险升级为真实 Zone 复现。证据保存后再次核对为空且无引用，仅删除该实验旧卷；新实例卷和数据 bind 保留。尚未验证卸载 retain/delete，不外推到所有卷都可删除。机器结果见 evidence/20261226-product-validation.json。

- 日期/基线：2026-12-26，Docker 29.9.2，Vaultwarden 1.38.0，BuckyOS a99e27235。
- 复现：镜像的 `Config.Volumes` 包含 `/data`；实验把 DATA_FOLDER 改为 bind mount 的 `/buckyos-data`，但 Docker 仍为 `/data` 分配匿名卷。执行 `docker rm -f` 后匿名卷保留。
- 实测：最初两轮共创建三个空匿名卷，创建时间分别为 15:48:37、15:49:13、15:49:14，与实验容器对应；先逐个核对为空，再按明确卷 ID 删除，没有运行 volume prune。
- 平台对应：`app_loader.rs::remove_current_docker_container` 使用 `docker rm -f`；卸载路径同样如此，数据删除分支另删已知 App 实例命名卷。没有看到对镜像隐式匿名卷的记录/回收。尚未在真实 Zone 运行该复现，不把源码对应写成线上故障。
- 影响：重复启动/升级可能积累不被应用生命周期记录的卷。如果第三方程序仍向隐式卷写数据，还可能产生“应用目录以外的数据”问题。
- 本实验处理：脚本只对自己创建的临时容器使用 `docker rm -v`，记录匿名卷 ID 并确认删除，bind mount 中的测试状态保留。最终报告：`evidence/20261226T075118Z-a2278b-container-smoke.json`。
- 平台建议：安装前检查镜像声明的 VOLUME，让每项明确映射到受管数据/缓存/临时目录，或记录实例实际创建的卷并纳入保留/删除策略。不要未经数据分类就全局加 `-v`，以免删除用户原本依赖的状态。
- 验收：真实 Zone 上多次重建不产生无归属卷；卸载 retain/delete 与数据目录、声明卷的行为一致。
- Zone 实测补充：BuckyOS 创建的 Vaultwarden 容器确实另有 /data 匿名卷，而业务数据位于 BUCKYOS_DATA_DIR 的 bind mount。尚未执行该实例的删除/重建，不能将本机遗留复现写成 Zone 已遗留。

## BKO-VW-007：登录错误可观测性

- 两次首次登录由 verify-hub 明确拒绝 Invalid password；用户随后确认最初口令输入有误并成功重试。这不是应用配置错误，也没有发现认证算法缺陷。
- Cookbook cli.mjs 只显示 DeliveryError，SDK RPCError 被统一写成“未完成，请核对文件、CLI、SDK 与目标服务”，使用户误以为包或环境配置出错。
- 修复：只把已知的 RPCError `RPC call error: Invalid password` 映射为明确的 BuckyOS owner 登录密码提示，其他任意服务端错误仍不直接回显。最初变更在 Cookbook 的 codex/pikg-auth-errors 工作树，补丁见 patches/cookbook-auth-error.patch；已同步节点实验目录，原文件保留在 private/。随后按用户授权在原源目录 main 提交 b6015c1，重跑 154 项离线测试通过，未推送。
- 验证：32 项 PIKG 回归、154 项 Cookbook 离线测试通过。真实分发 SDK 0.7.233 配合模拟传输验证普通登录/注销、nonce、目标、180 秒二次确认和错误映射；没有使用真实口令。PTY 合成测试覆盖 ASCII、中文、粘贴、长输入及 stdout 管道，输入一致且未回显。

## BKO-VW-008：嵌套 OCI index 与镜像 ID

- 基线：生成端 Docker 29.9.2；OOD Docker 29.1.3，containerd snapshotter；CLI/SDK 0.7.233；平台源代码 a99e27235 和实际日志均命中同一路径。
- 现象：PIKG 内容校验通过，控制面板安装任务完成并生成路由；node-daemon 部署循环报 `docker image layout ... missing field config`，没有运行实例。安装任务完成不能等同应用 ready。
- 归档结构：Docker manifest.json 指向 config 摘要 5284593f…；index.json 指向 f7a0126b… 的 OCI index，下一层包含 linux/amd64 image manifest 和 attestation manifest。Docker inspect 的镜像 ID 是 f7a0126b…，不是 config 摘要。
- 源码：app_loader.rs::inspect_docker_image_layout 将 index.manifests[0] 的 blob 直接按 OciImageManifest 读取，未处理嵌套 index；prepare_docker_image 随后只接受 expected_digest == layout.config_digest。后一个限制是源码确认，本次首先被前一个错误阻断，不能写成两次线上错误。
- 临时处理：对原 PIKG 子包核对 SHA-256，直接用 Docker load 导入；image inspect 确认 ID 与原 AppDoc 完全相同，再恢复原镜像标签。没有重打包、修改包缓存、直接 docker run 或重启 node-daemon。下一轮 reconciler 自动创建了健康容器。原有两个应用持续运行。
- 建议：基于归档的 config 身份解析 OCI descriptor/index 的关联链，正确区分 image index、manifest、config；支持构建证明，不把证明误当作第二个可运行镜像。加载后再按实际 Docker 身份核对。保持既有 Docker archive 格式可读，设置递归/循环边界。
- 回归：经典 Docker archive、单 manifest OCI、嵌套 index + attestation、无标签导出、错 config、错摘要、缺 blob 和循环 index；新节点冷安装和升级均需真实验证。当前未修改或部署平台加载器。

## BKO-VW-009：默认端口的 Host 处理

- 复现：HTTPS WebSocket 的 Host 为 `app.zone` 时返回 101 并完成 SignalR 握手；只改为 `app.zone:443` 即返回 403。无 query、token query、access_token query 均有同样差异；使用的值都是虚构匿名连接标识。
- 定位：网关模板按 REQ.host 精确匹配 Zone 后缀，显式端口未归一化。容器直连正常；不是已经证实的 WebSocket 转发缺失，也不是查询参数被网关当成登录凭据。
- 实验探针调整为浏览器通常采用的默认端口省略格式；节点和固定 SN IPv4 的 WebSocket 101 + messagepack SignalR 均通过。显式端口反例单独保留。
- 建议：解析并校验 HTTP authority 后区分 hostname 与 port，覆盖 Host 和 HTTP/2 :authority 的默认端口、非默认端口、大小写、尾点与异常输入。未调整现场网关配置。


## BKO-VW-010：SN 路径与会话关联诊断

- 基线：2026-12-26，OOD 运行 BuckyOS 0.7.1 build `a8b04f04c17c7b966fdadc5113c0bf2685887cb4:linux:x86_64`；Vaultwarden 1.38.0 / Web Vault 2026.11.5。详细过程及机器结果见 [SN 验收记录](sn-reconnect-validation.md)。
- 实测成功：浏览器固定 SN IPv4 后完成真实登录、条目写入、认证 WebSocket 和附件往返；唯一探针在 OOD 日志匹配，gateway 持有到配置 SN 的 RTCP socket。约 30 秒客户端断连后自动重连并补同步。未确认新的 SN 转发故障。
- 当前诊断成本：默认公网连接可能选择 IPv6；单看域名成功或 relay_sn 配置不足以确认路径。本轮组合浏览器远端地址、代理上游 socket、唯一探针、OOD INFO 日志与进程 socket 才完成证据链；未取得 SN 服务端日志或请求到 RTCP stream 的统一关联 ID。这里记录本次可获得证据的边界，不宣称现有内部连接管理接口完全没有相关能力。
- 建议：优先复用 gateway 连接管理与现有日志，提供应用级诊断视图/命令，展示实际 direct/SN 路径、选定 relay、连接状态、最近连接/断开时间及原因。HTTP 请求与中继会话可使用脱敏关联 ID，补充状态码、耗时和可选的重试状态；不记录认证令牌、Cookie、正文或敏感查询参数。
- 验收建议：同一应用的直连、固定 SN、重连三组结果可分辨；能够把一次请求与相关中继连接关联，断开后可以说明是传输失败、客户端尚未重试还是业务认证失败。版本和证据可导出，默认脱敏。
- 边界：OOD 相关请求的日志来源是 loopback、XFF 为空，尚未验证应用收到的可信客户端 IP 及限流行为，继续保留 V2-04，不据此直接提限流 Bug。
- 分类/处理：平台可观测性改进建议，待核对现有诊断入口后再决定是否提 issue；本轮没有改平台实现、网关配置或新建 GitHub issue。

## 本轮客户端行为与实验方法记录

已部署 Web Vault 在通知连接关闭后随机等 2～5 分钟才重连，连接成功后补偿同步；实际网络恢复后约 168 秒成功。90 秒观察窗口不足不能记为平台不可恢复。该行为归属应用客户端，后续适配可显示最近同步时间和重试状态。它与 BKO-VW-010 的平台诊断建议分开跟踪。

CDP offline 没有切断既有 WebSocket，首次成功提示文字断言也与实际页面不符；两次均属于实验工具问题。修正后只计入一次真实 30 秒 TCP 断连验收。当前没有做 OOD 共享 SN 隧道故障注入或长时稳定性结论。

## 后续隔离 RTCP 实验与客户端问题

隔离的同版本 RTCP 两端通过 30 秒和 6 分钟断连后的自动重建；六分钟轮恢复链路后约 22.2 秒 HTTPS 可用。但当前 Web Vault 第一次重连超时后没有继续重试，平台恢复后再观察 351.531 秒仍未补同步；手动刷新后数据、双向更新和原附件正常。真实公网 SN 共享隧道未中断。详见 [RTCP 隔离实验](rtcp-recovery-validation.md)。

BKO-VW-010 新证据：现场连接列表可显示两端地址、协议和速率，但本轮未找到按应用归属安全断开共享 RTCP 控制连接的入口。实验需自建独立网络空间、合成 ZoneLocker 和命名设备，保留默认认证策略。建议维护可复用的版本配套演练夹具，并把平台隧道重建与应用 WebSocket 重连分别显示；不要为单应用演练直接中断共享控制连接。

**VW-CLIENT-001（应用客户端，非平台 Bug；已修复并部署）**：真实源码、编译脚本和上游当前 main 均确认计时器触发后未清理订阅，失败分支被“已有计时器”判断挡住。两行补丁、13 项回归通过；六分钟离线时首次重连超时，之后自行再次连接并补同步，无刷新。0.1.1 正式升级及新浏览器登录、原条目与附件保留通过。详见 [修复验收](client-retry-fix.md)。没有新建 GitHub issue。

## 2026-12-26 修复后的平台结论

- BKO-VW-005：新增 0.1.0 → 0.1.1 正式升级证据。owner 经正式 PIKG 入口认证，只有实验应用重建，原数据路径、唯一账号/条目/附件保留。失败回滚、卸载保留和跨 OOD 切换仍未验证。
- BKO-VW-008：本轮仍提前用 Docker 预载原包镜像，升级通过不能消除自动装载缺陷，也不算冷安装通过。
- BKO-VW-010：第二轮六分钟隔离 RTCP 自动恢复通过；90 组离线对照中正式服务均正常。平台 HTTP 恢复后网页又等待约 139 秒才自动同步，来自保留的客户端随机重试。诊断应分别显示传输恢复和应用重连状态。
- SDK 可为主动接入的应用提供连接状态与重试辅助；第三方网页必须自行消费这类能力。既有 Desktop Agent Browser 通道只服务自己的协议，不能直接替换 Web Vault 的 SignalR 逻辑。网关自动重放写请求或强制刷新页面不作为本问题的修复。

本轮没有修改平台实现、共享类型、协议或持久格式，也未新增平台 issue。

## 上游反馈与实验仓库归档

VW-CLIENT-001 的复现、最小源码补丁和修复回归已用英文提交 [Vaultwarden #8154](https://github.com/dani-garcia/vaultwarden/issues/8154)，并回读核对。此项属于第三方客户端；没有把它另报为 BuckyOS 转发缺陷。

BKO-VW-001～010、已有 #955～#958 与 #769/#806 的关联记录继续保留。0.1.1 正式升级已通过，镜像预载绕行、匿名卷、实例配置、路由、诊断和跨 OOD 生命周期建议保持原有证据边界。本轮只提交第三方客户端 issue，没有新建或修改平台 issue。

上游状态回读更新：维护者已将原 issue #8154 转为 [Discussion #8155](https://github.com/dani-garcia/vaultwarden/discussions/8155)，认为属于客户端而非 Vaultwarden 服务端维护范围；尚未确认采纳补丁。已在[跟进回复](https://github.com/dani-garcia/vaultwarden/discussions/8155#discussioncomment-20772710)补充固定提交的补丁、测试与证据链接。 此次分流不影响已确认的本地修复，也不改变 BuckyOS 平台问题的归属。

## 2026-12-27：iOS 使用验证的归属

[本轮记录](ios-client-validation.md)确认 iPhone 登录、两个方向的数据同步（网页到手机经手动同步）及启用系统设置后的 Safari 自动填充通过。VW-IOS-001 是客户端自动填充配置步骤；VW-IOS-002 是尚未验收的移动端自动更新/推送，不据此新建平台转发 Bug。现有 #956 仍保留：本次登录与同域自动填充通过不意味着 well-known 路由已修复。

网页附件 99 字节往返摘要一致；用户确认手机文本下载正常，手机上传的约 5.27 MB 图片已由网页下载、解密、完整解码并打开查看。双向附件操作通过，不声称手机原图摘要一致或指定 SN 路径。平台源码与 OOD 原容器启动状态不变，测试页继续保留。新发现先保存在应用实验记录，未向外部重复提单。

## 2026-12-27：兼容应用数据目录与受管存储

实机 bind mount、进程 DATA_FOLDER 与 node-daemon 的默认应用路径一致；应用数据库、三个密文附件和签名文件均在受管兼容目录，镜像附带的 /data 匿名卷为空。详细数据分类、适配方案与证据见 [存储核对](storage-integration.md)。本轮没有发现数据写入容器层或匿名卷的新故障。

继续保留 BKO-VW-005 的一致性备份、恢复及单写迁移建议；目录持久化不等于接入 RDB/对象桶或跨节点复制。实例配置沿用 #958，镜像隐式卷的生命周期沿用 #978，native 身份/权限与生命周期沿用 #769。持久数据、缓存、运行态和备份钩子的统一声明先作为设计建议，不新增或发布平台原型。本轮不重复提单。
