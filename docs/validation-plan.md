# 分阶段验证计划

所有结果同时记录 BuckyOS commit/运行版本、Vaultwarden 版本/镜像摘要、日期、目标节点、访问入口和证据文件。只有看到了完整断言才标为通过。

## V0：独立容器基线

入口：`python3 scripts/smoke.py`。绑定 loopback；不接触真实账号。

- [x] V0-01 服务 `/alive`、`/api/config` 和 Web Vault 静态页面可用。
- [x] V0-02 无认证 `/api/sync` 返回 401；Apple association JSON 可用。
- [x] V0-03 WebSocket 101 与 SignalR handshake 往返成功。
- [x] V0-04 停止后 SQLite quick_check 为 ok；删除并重建容器后仍能打开同一数据目录。
- [x] V0-05 容器清理成功，测试数据和脱敏报告保留。

结果：[2026-12-26 容器报告](../evidence/20261226T075118Z-a2278b-container-smoke.json)。最终运行同时确认容器及其匿名卷全部清理。

这阶段不声明真实密码库持久化、浏览器 Web Crypto、TLS 或公网可用。

## V1：BuckyOS 正式应用链路

前提：明确目标节点和现有 Zone；先运行 check.py 并记录是否 Running。确认 owner 的有效 CLI 会话与发布者 DID，不使用设备 System 会话代替安装授权。

- [x] V1-01 CLI/SDK 0.7.233 的 doctor、build、pack、info 通过；Cookbook check 在开发机和目标 OOD 均通过，摘要一致、作者签名 not-present。见 evidence/20261226-ood-package-baseline.json。
- [ ] V1-02 正式安装任务已完成；遇 BKO-VW-008 后人工预载原镜像，由 BuckyOS 自动启动且 healthy，版本/摘要/挂载/端口已核对。完整自动首装尚未通过。
- [x] V1-03 AppDoc container_param 的 DOMAIN 实际生效；入口 guest/public 生效，未经认证 /api/sync 返回 Vaultwarden 401，无 BuckyOS 登录跳转。
- [ ] V1-04 经节点网关与容器直连对比 API、WebSocket、Apple association 路由；后者只作诊断对照，不代替网关验收。

V1-04 已执行：HTTP/API 与标准 Host 的 WebSocket 通过；Apple association 容器 200、网关 404；显式 Host :443 返回 403，记录为 BKO-VW-002/009。
- [x] V1-05 创建专用测试账号、虚构密码条目、测试附件，验证应用重启/容器重建后的保留。

## V2：HTTPS 与真实 SN

- [x] V2-01 应用独立域名有有效证书，DOMAIN 与 URL 一致；浏览器满足 secure context。
- [x] V2-02 保持 Host/SNI，分别记录节点直连与公共域名结果；检查 DNS、SN 节点配置或访问日志，证明流量实际经 SN。公网域名打开成功不能独自证明中继成功。

V2 基础入口已测：固定连接配置 relay_sn 对应 IPv4，保留应用 Host/SNI，TLS、首页、API、401 和 WebSocket/SignalR 通过；默认 DNS 优先 IPv6 的路径单独保存。最初这组短握手没有覆盖真实客户端业务。后续固定 SN 浏览器完成认证、写入与附件，唯一探针在 OOD 日志对应、gateway 同时持有 SN RTCP socket，V2-02 已通过；尚无 SN 服务端日志或逐 stream 的统一关联 ID。默认公网路径下的另一网络电脑 Web Vault 已在后续实测通过；蜂窝网络仍未验证。
- [x] V2-03 HTTP API、认证 WebSocket、约 30 秒客户端断连自动重连与补同步、附件上传/下载走固定 SN 入口通过。重连会话观察约 6 分钟；长时稳定性、长离线、多次失败和 SN 到 OOD 隧道重拨仍待验证。
- [ ] V2-04 核对客户端 IP、X-Forwarded-Proto、Host 及来源可信边界；避免限流把所有用户都当成 SN。
- [x] V2-05 条件允许时在独立外网设备/蜂窝网络复测；本机测试不能替代这个结果。

## V3：产品价值与恢复

- [x] V3-01a 两台真实电脑通过 Web Vault 登录、读取并编辑同一条目，第一端回读第二端修改；用户确认第二端来自外部网络。
- [ ] V3-01 官方浏览器扩展、桌面和手机端配置同一自托管地址，登录、同步、自动填充满足试用需求。扩展自动填充按用户选择延后。
- [ ] V3-02 用户实际体验记录：设置成本、访问延迟、外网稳定性和 BuckyOS 安装体验。
- [ ] V3-03 手机后台推送单独验证；未配置推送时明确标记，不以 WebSocket 成功代替。
- [x] V3-04 按上游备份规范，在独立测试目录恢复数据库、附件和必要配置，核对测试账号及内容。
- [ ] V3-05 升级、失败恢复和卸载保留各有证据。没有实际升级路径时保持待验证，不用同版本重建冒充。

发现问题时先记录 docs/platform-findings.md；临时网关覆盖、手工修包、改权限等操作均记录它绕过了哪段标准链路。


## 2026-12-26 产品实验补充

见 [产品验收记录](product-validation.md)及[机器报告](../evidence/20261226-product-validation.json)。V1-05 覆盖实际账号、条目、附件在 BuckyOS 自动重建后保留；V2-01 由公网浏览器 secure context 与 TLS 验证支持；V3-04 覆盖全新恢复浏览器的新登录与附件明文摘要。

V3-01a 的两台真实电脑网页双向同步和 V2-05 的外部网络电脑访问已通过；蜂窝网络、扩展和手机尚未完成。V3-05 只新增了同版本单应用故障恢复证据，升级、卸载与迁移仍未验证。默认公网浏览器链路没有固定 SN IPv4，不替代 V2-02/03；V2-05 此次通过的是外部网络电脑，不能外推到手机或蜂窝网络。详见 [双端报告](../evidence/20261226-two-device-sync.json)和[下一阶段](next-phase.md)。

## 2026-12-26 SN 业务实验补充

见 [SN 验收记录](sn-reconnect-validation.md)和[机器报告](../evidence/20261226-sn-business-reconnect.json)。V2-02、V2-03 本轮验收范围已通过；有效断连为客户端到 SN 的 TCP 路径，没有中断 OOD 网卡或共享隧道。90 秒内未重连由实际客户端 2～5 分钟重试策略解释，延长观察后自动恢复。原默认 DNS 双电脑测试与本轮同机两 profile 的受控实验保持分开。V2-04 继续待验证，新增 BKO-VW-010 诊断建议，未新增平台故障或 GitHub 提单。

## 2026-12-26 隔离 RTCP 与长离线补充

隔离的同版本 RTCP 两端通过 30 秒和 6 分钟断连后的自动重建；六分钟轮恢复链路后约 22.2 秒 HTTPS 可用。但当前 Web Vault 第一次重连超时后没有继续重试，平台恢复后再观察 351.531 秒仍未补同步；手动刷新后数据、双向更新和原附件正常。真实公网 SN 共享隧道未中断。详见 [RTCP 隔离实验](rtcp-recovery-validation.md)。

- [x] V2-06 同版本独立 RTCP 中继/OOD：短断连、六分钟离线、多次失败后自行重建，正式服务隔离对照通过。
- [x] V2-07 VW-CLIENT-001 修复后，六分钟隔离 RTCP 离线、首次重连失败后继续重试并自动补同步通过；无刷新/手动同步，已正式升级 0.1.1。仅覆盖当前实验 Web Vault。
- [ ] V2-08 独立公网测试 Zone 的真实 SN 到 OOD 隧道故障、SN 进程重启或切换；本轮隔离本机中继不代替此项。

V2-03 既有短时客户端断连结果保留，不能扩展为 V2-07 长离线通过。

## 2026-12-26 客户端修复与正式升级补充

2026-12-26 后续：VW-CLIENT-001 已确认并以两行客户端源码补丁修复。修复网页通过“六分钟离线、首次重试必失败、第二次自行重连与补同步”，随后实验 OOD 正式升级到 0.1.1，原条目和附件保留。详见 [修复与升级验收](client-retry-fix.md)。

V3-05 新增正式升级及数据保留通过；失败回滚与卸载保留尚未执行，因此总项保持未完成。V1-02 仍需人工预载镜像，冷安装自动装载未通过。V2-08 真实公网 SN 故障、小时级离线及休眠切网继续待验收。13 项源码/编译脚本回归和新镜像冒烟通过。

## V4：Linux native PIKG（2026-12-27 开始）

范围为 Linux x86_64、单实例和虚构数据；保留容器对照，Windows 延后。详见 [最小方案](linux-native-pikg-plan.md)及[本轮证据](../evidence/20261227-linux-native-audit.json)。

- [x] V4-01 核对 PIKG → 准入 → 调度 → AppLoader → NativeProcess → gateway 的源码边界，明确节点实际版本。
- [x] V4-02 真实 ELF 与修复网页封装 amd64_linux_app，通过 doctor healthy/build/pack/info，回读执行位、文件与摘要；不代表可安装运行。
- [x] V4-03 只读检查目标运行依赖与目录权限：发现宿主机缺 libmariadb.so.3 / libpq.so.5，现有容器数据根目录 0777；原实例健康、三应用未重启。
- [ ] V4-04 明确并实现 native 选择/入口/节点放置契约，老容器、Deno、Agent、Model 与旧包兼容回归。
- [ ] V4-05 非 root、环境清理、目录与进程隔离通过；不能写系统、程序包、原容器数据或其他 App。不能仅以独立数据路径宣布隔离成立。
- [ ] V4-06 完整运行库与 ABI 检查，隔离启动/停止/崩溃退避/重建接管/端口冲突验证，HTTP 业务探针通过。
- [ ] V4-07 独立环境的正式 PIKG 预检/确认/安装/升级/回滚/卸载与 retain/delete 回归；不直接替换共享 OOD 平台组件。
- [ ] V4-08 204 的独立 native 实例经原 gateway/SN 登录、双端同步、附件与备份恢复通过；容器和其他应用持续可用。
- [ ] V4-09 隔离 RTCP 长离线自动补同步，复用已修复网页；不切断共享 SN 隧道。

额外离线检查：Cookbook check 在本机 Node execFile 调用 CLI launcher 时得到空 stdout，未通过；直接 CLI 的 PIKG 内容校验通过。该差异另存原始证据，待核对分发启动入口，不标成正式安装失败。


## V4 本地实现阶段补充

见 [本地报告](linux-native-local-validation.md)和 [机器结果](../evidence/20261227-linux-native-local.json)。V4-04/05 的本地执行和文件隔离部分已有证据，正式 Zone 安装与全生命周期仍保持未完成；不把部分通过改为整项通过。

- [x] 显式 native 选择、Linux/架构拒绝、唯一节点绑定和旧容器/Deno/Agent 路径回归。
- [x] 实际非 root 进程、环境清理、其他应用宽松目录仍不可读写、包只读和符号链接越界拒绝。
- [x] 端口冲突、进程接管、绑定撤销、崩溃退避、停止及私有文件保留。
- [x] 原版 Vaultwarden 通过真实 AppLoader 在空目录启动、HTTP/API 401、SQLite 完整性、停止重启；SDK offline PIKG 构建和回读。
- [ ] 正式安装/升级失败/回滚/retain-delete、native 真账号与附件备份恢复。
- [ ] 204 独立 native 实例与原 gateway/SN；本轮没有连接 204。

## V4 独立 Zone 正式链路补充

见 [报告](linux-native-zone-validation.md)和[机器结果](../evidence/20261227-linux-native-zone.json)。本轮不连接 204。

- [x] 标准离线 provision、网关 owner 认证、native 身份绑定、PIKG fetch/plan/submit、Repo/调度/节点真实解包启动。
- [x] 带数据 stop/start、0.0.2→0.0.3 包升级与显式回滚；升级后新增记录也保留。
- [x] 经应用域名 HTTP、未认证 401、WebSocket 101/SignalR、修复网页摘要；实际非 root 运行身份。
- [x] 故障注入和显式恢复已执行，旧版本及数据最终恢复，失败证据保存。
- [ ] BKO-VW-011：普通应用启动失败时，任务成功判定、健康基线与自动恢复正确；本轮明确失败。
- [ ] BKO-VW-012/013：按部署区分退避，准确上报进程/退出码和本次日志。
- [ ] 卸载 retain/delete、native 客户端解密与附件、快照恢复、数据库 schema 升降级、HTTPS/SN 和 204 独立实例。

V4-07 只完成安装、包升级、显式回滚与数据保留部分，因失败恢复门禁和卸载未通过，总项继续未完成。测试私有二进制文件不当作附件 API 验收，API opaque 字段不当作真实客户端解密验收。

## 2026-12-27 BKO-VW-011 回归结果

- 已通过：精确部署与有效健康报告门禁、Failed/ACTIVATION_FAILED、故障包自动恢复旧配置、冷安装、正常升级、显式回滚、再次升级、进程崩溃自愈、两条合成数据及私有文件保留、HTTP/WebSocket、最终停机备份与隔离清理。
- 单测覆盖：旧身份/过期/未来报告、无健康、失败首装、超时、并发部署保护、关闭自动启动、静态网关证据，以及既有 RDB/模型用例；28 项专项包含在 scheduler 139+22 项中，Control Panel 安装相关 59 项通过。
- 未扩展：真实静态/容器安装 DV、跨 schema 私有数据库回退、native Web Vault 客户端/附件、卸载 retain/delete、SN/204/Windows。012/013 与 staging 清理告警保留。
- [报告](linux-native-readiness-fix.md) / [脱敏证据](../evidence/20261227-linux-native-readiness.json)。


## 2026-12-27 native 卸载与重装补充

- [x] 运行实例经标准 CLI retain 卸载，进程停止，原入口不可用，五类目录及数据库/配置/密钥/文件保留。
- [x] retain 后同 PIKG 新计划重装，READY；原合成账号新登录、两条记录同步、HTTP/WebSocket 与摘要通过。
- [x] delete 卸载回执与五类路径实际删除一致；相邻文件和独立停机备份不变。
- [x] delete 后同包重装为 0 用户/0 条记录的新库、新密钥；旧配置/文件不在，旧账号被拒绝，网关正常。
- [ ] BKO-VW-014：独立 native 监督日志的删除/保留及回执语义；完整无残留卸载未通过。历史解包缓存 GC 继续待核对。
- [ ] native 客户端解密、附件与快照恢复，运行库闭包；012/013、schema 迁移、跨节点、SN/204/Windows 保持原边界。

V4-07 的普通业务目录卸载和两类重装已通过，剩余日志/缓存清理语义单独保留；不覆盖容器匿名卷。见 [报告](linux-native-uninstall-validation.md) / [机器证据](../evidence/20261227-linux-native-uninstall.json)。


## 2026-12-27 native 日志与真实客户端恢复补充

以上各节保留当时验收状态；最新增量见 [报告](linux-native-client-recovery-validation.md) / [机器证据](../evidence/20261227-linux-native-client-recovery.json)。

- [x] BKO-VW-014：当前/轮转监督日志随 retain/delete，节点回执明确；真实轮转保留/删除及相邻文件保护通过。
- [x] 三类 NativeProcess 日志清理单测，覆盖幂等、符号链接、同名目录错误；loader 58 passed、2 ignored，定向构建/all-target Clippy 通过。
- [x] native 后端的真实 Web Vault 注册、独立浏览器新登录和客户端解密，双向无刷新自动同步。
- [x] 实际 UI 上传/下载附件，200,704 字节原文摘要一致。
- [x] 在线 SQLite/附件/密钥/配置备份；标准安装证明为空的独立实例停机恢复，全新浏览器登录解密和附件下载一致；恢复后停机保留与宿主清理通过。
- [ ] 运行库/ABI 闭包、历史包缓存 GC、卸载节点 errors 的顶层呈现、012/013、资源/孤儿进程约束。
- [ ] native 平台证书、公网/SN、长离线、204 独立部署、schema 迁移、原生客户端、扩展自动填充和 Windows。

V4-07 的安装/升级/回滚/卸载及日志 disposition 均已有独立证据，完整缓存回收仍待核对。V4-08 不勾选：本轮为本地同机独立浏览器，不是 204 或两台设备验收。TLS 桥接不代替平台证书能力。


## 2026-12-27：运行库和跨部署恢复

- [x] 递归 ELF 运行库、版本名/解释器检查，16 个非 glibc 库随包；实际沙箱进程及 204 独立 ABI 装载检查通过。
- [x] 012：同部署四次失败继续退避，标准回滚不继承等待，新进程提前 30 秒启动。
- [x] 013：真实 PID/start_time、exit 42/signal 9、本次空日志；坏包明确失败并自动恢复健康版本。
- [x] 新浏览器登录解密，附件下载与前后业务备份一致，标准停止及隔离环境收尾完成。
- [ ] 204 配套平台更新、独立 native 首装、平台 HTTPS 与 native SN；资源/孤儿收容、缓存 GC、schema 降级保持待验证。

见 [运行库与恢复报告](linux-native-runtime-recovery.md)。前面各轮未勾选项保留当时边界，以本节更新 012/013 和 ABI 状态。204 未做 native 服务测试。

## 2026-12-27 平台审核与发布门槛

已创建 [#975](https://github.com/buckyos/buckyos/issues/975), [#976](https://github.com/buckyos/buckyos/issues/976), [#977](https://github.com/buckyos/buckyos/issues/977), [#978](https://github.com/buckyos/buckyos/issues/978), [WebSDK #30](https://github.com/buckyos/buckyos-websdk/issues/30)，并向 [#769](https://github.com/buckyos/buckyos/issues/769#issuecomment-8118365872)、[#958](https://github.com/buckyos/buckyos/issues/958#issuecomment-8118366207) 补充证据；5 条 issue 与 2 条评论均逐字回读一致。完整分类见 [统一评审](platform-issue-review.md)。本轮仅提交与核对材料，没有重跑运行测试；既有 native 结果仅表示本地原型通过，不能勾选为正式平台支持或 204 验收通过。后续先等负责人审核、平台版本更新，再安排独立实例安装及生命周期回归，保留容器版。

## iOS 准备核对（2026-12-27）

现有容器只读健康和 HTTPS/API 检查通过，见 [回执](../evidence/20261227-ios-readiness.json)。按 [iOS 验收清单](ios-client-validation.md)继续，V3-01/V3-03 不因服务端准备通过而勾选。native 平台发布和 204 独立 native 实例仍待负责人安排。

## 2026-12-27 iOS 实测补充

- [x] 真实 iPhone 登录并读到原测试条目，网页新登录读到手机新增条目。
- [x] 网页向原虚构条目追加备注，iPhone 经“设置 → 其他 → 立即同步”后读到。
- [x] 开启 iOS 系统 Bitwarden 自动填充提供者后，Safari 同域虚构表单填充成功。
- [x] 网页上传/下载新文本附件，99 字节明文摘要一致；前后在线快照完整性通过。
- [x] 手机下载文本内容正常（用户确认）；手机上传图片，网页下载/解密并完整解码 JPEG 通过。两方向使用不同文件，未做同一文件重命名回传或手机原图摘要比对。
- [ ] 手机实时自动更新、推送、跨网络/离线与 App/系统版本补充；本轮新快照独立恢复未重跑。

详见 [iOS 实测](ios-client-validation.md)与 [回执](../evidence/20261227-ios-client-validation.json)。这些部分结果不将涵盖其他客户端和后台推送的 V3-01/V3-03 总项整体勾选，也不改变 native 等待平台审核的安排。

## 2026-12-27 首次账号初始化与跨 Zone 分发

- [x] 在本地独立目录用上游邀请和原版 Web Vault 完成唯一账号注册/登录，自助注册关闭；未受邀账号被拒绝。
- [x] 超时恢复无重复邀请、中断清理、工具被 SIGKILL 后服务仍自行到期；完成后重复执行不修改数据库。
- [x] 普通隔离实例重开初始化数据，管理接口 404、匿名同步 401、SQLite 完整性通过。详细客户端回读见 [首次初始化报告](first-account-initialization.md)。
- [ ] 正式平台提供实例配置与 owner 初始化入口，运行中 DOMAIN 与安装计划回读一致。
- [ ] 同一 PIKG 在两个无预载镜像的独立 Zone 冷安装；各自账号/数据独立、客户端与附件使用各自 URL、升级保留通过。

已补充 #958/#955 的跨 Zone 阻塞与验收要求。前面三个勾选只代表本地应用工具验证，不改变 V1-02 的未通过状态，不代表可上架分享或平台已完成 native 支持。
