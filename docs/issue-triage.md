# Vaultwarden 实验：平台 issue 分流与提交记录

整理与提交日期：2026-12-26。已按用户授权创建 4 个 issue，补充 2 条评论，并在 Cookbook 源目录 main 提交修复。全部 issue 与评论已回读一致；提交 issue 的轮次没有重新部署。后续产品实验的新增证据已更新下面 BKO-VW-005/006 的状态；2026-12-27 新一轮提交见文末及 [统一评审](platform-issue-review.md)。以下保留议题草稿，最终公开内容以链接为准。

## 提交结果与优先级

已向 `buckyos/buckyos` 提交 3 个 Bug 和 1 个能力议题，向 2 个已有 issue 补充用例。Cookbook 按用户要求直接在源目录提交，没有创建 PR。以下 P1/P2 是本实验的建议优先级，没有修改 GitHub 标签。机器回执见 [提交记录](../evidence/20261226-issue-submissions.json)。

| 记录 | 分类与优先级 | 建议动作 | 依据与边界 |
| --- | --- | --- | --- |
| BKO-VW-008 | Bug，P1 | [#955：Docker 29 嵌套 OCI 镜像加载失败](https://github.com/buckyos/buckyos/issues/955) | 冷安装实际阻断；手工预载原镜像后平台自动启动 |
| BKO-VW-002 | Bug，P2 | [#956：应用 well-known 路径被系统接管](https://github.com/buckyos/buckyos/issues/956) | 同一路径容器 200，节点及 SN 入口 404；尚未实测 iOS 关联功能 |
| BKO-VW-009 | Bug，P2 | [#957：Host 显式默认端口匹配失败](https://github.com/buckyos/buckyos/issues/957) | 同一 WebSocket 请求仅改 Host，101 变 403 |
| BKO-VW-004 | 能力建议，P2 | [#958：容器 App 实例配置与公开地址](https://github.com/buckyos/buckyos/issues/958) | DOMAIN 只能通过现有可用手段适配；本次用了目标专用包，通用发布需要实例配置 |
| BKO-VW-001 | 已有能力议题 | [已补充 #769](https://github.com/buckyos/buckyos/issues/769#issuecomment-8091582142) | 普通第三方 native 后台托管已有开放讨论 |
| BKO-VW-003 | 已有机制、说明建议 | [已补充 #806](https://github.com/buckyos/buckyos/issues/806#issuecomment-8091583516) | guest/public 下服务自己的 401 已透传，应解释“由应用认证” |
| BKO-VW-007 | Cookbook 工具缺陷 | 源目录 main 已提交 `b6015c1`（本地，未推送） | 固定错误映射已改；历史验证 154 项通过；不是平台密码算法问题 |
| BKO-VW-006 | 容器重建遗留已复现 | [#978](https://github.com/buckyos/buckyos/issues/978) 已提交 | 停止后自动重建留下 1 个无引用空匿名卷；卸载语义仍待验证 |
| BKO-VW-005 | 数据合同与验收项 | 聚焦统一备份/恢复与单写迁移能力 | 重建保留与独立内容恢复已通过；未发现数据丢失，升级/迁移未测 |

## 基线和证据

- 源码：BuckyOS `a99e27235a4604507e87bcdb9cf94e9d27cdde4e`，版本 0.7.1。
- 实验 OOD：BuckyOS 0.7.1；安装清单 build_id 为 `a8b04f04c17c7b966fdadc5113c0bf2685887cb4:linux:x86_64`；CLI/SDK 0.7.233。源码分析基线与节点构建不能混写。
- 镜像生成端 Docker 29.9.2，OOD Docker 29.1.3、containerd snapshotter；Vaultwarden 1.38.0。
- [节点运行结果](../evidence/20261226-ood-runtime.json)、[安装包基线](../evidence/20261226-ood-package-baseline.json)。
- [容器直连](../evidence/20261226-container-direct-probe-final.json)、[节点网关](../evidence/20261226-node-gateway-probe-final.json)、[配置 SN IPv4 入口](../evidence/20261226-sn-ipv4-probe-final.json)。
- [显式默认端口反例](../evidence/20261226-node-gateway-probe.json)。该报告的 `request_host_style` 对应 WebSocket 探针；报告里的普通 HTTP 请求仍使用不带端口的 Host，不能解释成“普通 HTTP 带端口已通过”。

固定 SN IPv4 请求保留 Host/SNI，足以作为入口对照；未关联 RTCP 会话日志、未完成蜂窝网络和正式客户端验收。以下草稿不包含真实 Zone 地址、内网 IP、账号或安装回执。

## 草稿一：Docker 29 镜像装载

建议标题：**[Bug][node-daemon] Docker 29 导出的嵌套 OCI index 镜像通过 PIKG 校验后无法自动装载**

目标仓库：`buckyos/buckyos`。建议优先级：P1。

### 现象与复现

1. 在 Docker 29.9.2 中构建容器应用，经当前 PIKG 工具导出、打包；目标 OOD 尚无该镜像。
2. 包的 doctor/build/pack/info 和离线内容校验通过，owner 按正常流程提交安装。
3. 控制面完成安装配置发布，调度器生成实例和入口，但 node-daemon 部署循环报 `docker image layout ... missing field config`，没有运行容器。
4. 核对原镜像归档摘要后，使用 Docker 自身加载同一归档，并确认实际 image ID 与原 AppDoc 声明相同、恢复原标签。下一轮 node-daemon 自动启动应用且 healthy。

本次没有重打包、改变 AppSpec 或包缓存，也没有直接 `docker run` 或重启整个系统。该绕行只能作为定位证据，不能算自动首装已通过。

### 归档结构与源码定位

该归档同时有 `manifest.json` 和 OCI layout。顶层 `index.json` 指向另一层 OCI index，后者包含 linux/amd64 image manifest 与 attestation manifest；`manifest.json` 指向对应 config。

- [inspect_docker_image_layout](https://github.com/buckyos/buckyos/blob/a99e27235a4604507e87bcdb9cf94e9d27cdde4e/src/kernel/node_daemon/src/app_loader.rs#L4369) 把顶层 descriptor 的 blob 直接反序列化为 `OciImageManifest`，遇到下一层 index 时缺少 `config` 字段。
- [prepare_docker_image](https://github.com/buckyos/buckyos/blob/a99e27235a4604507e87bcdb9cf94e9d27cdde4e/src/kernel/node_daemon/src/app_loader.rs#L1442) 另要求声明摘要等于 `layout.config_digest`。本次 Docker inspect 的 image ID 为 index 摘要，与 config 摘要不同。这是需要一并覆盖的源码限制，尚未作为第二次独立线上失败复现。

### 期望与验收

- 正确识别 image index、image manifest、config 与 attestation 的关系，按目标平台选择可运行镜像，保持摘要及身份校验。
- 保持现有 Docker archive 和单 manifest OCI 可读；验证嵌套 index、attestation、无标签导出，以及缺 blob、错误摘要和循环引用等拒绝路径。
- 在没有预载镜像的隔离节点完成首装，再验证升级；不能以预载后的启动成功替代冷安装回归。
- “安装完成”与“应用运行就绪”分别记录。此问题聚焦镜像加载，不另行要求改变安装任务语义。

## 草稿二：应用 well-known 路由

建议标题：**[Bug][Gateway] 独立应用域名的 /.well-known 路径被全局转给 system-config，导致应用关联文件 404**

目标仓库：`buckyos/buckyos`。建议优先级：P2。入口规则在 BuckyOS 的网关模板中，先不向 cyfs-gateway 重复提单。

### 现象与复现

对同一已运行应用，访问 `/.well-known/apple-app-site-association`：

| 路径 | 实际结果 |
| --- | --- |
| 容器直连 | 200，JSON 含 `webcredentials` |
| OOD 网关，应用 Host/SNI | 404 |
| 配置 SN IPv4 入口，保持相同 Host/SNI | 404 |
| 普通首页、API 和标准 Host 的 WebSocket | 正常 |

无需账号、Cookie 或真实密码库。可用自己部署的测试域名分别执行：

```bash
curl --noproxy '*' --resolve app.example.test:443:192.0.2.10 \
  -i https://app.example.test/.well-known/apple-app-site-association
curl --noproxy '*' -i \
  http://127.0.0.1:8080/.well-known/apple-app-site-association
```

域名和地址为占位符；第二条应在能直达该测试容器的网络环境执行。

### 原因、影响与验收

[boot_gateway.yaml::get_service_info_from_req](https://github.com/buckyos/buckyos/blob/a99e27235a4604507e87bcdb9cf94e9d27cdde4e/src/rootfs/etc/boot_gateway.yaml#L366) 将所有 `/.well-known/*` 指向 system-config，未按应用域名及系统保留路径区分归属。

已确认应用关联文件不可达；尚未实测 iOS 自动填充或关联结果，不能据此声称整个手机客户端无法登录。

- 明确系统保留的发现路径和普通应用路径归属，让应用提供自己的标准 well-known 文件。
- 继续保护 Zone/设备发现、SSO 及 SDK 系统路由；不要求应用覆盖整份网关配置。
- 节点直连和 SN 入口均返回应用文件的正确状态、Content-Type 与内容；覆盖应用域名与系统域名的回归。

## 草稿三：Host 默认端口

建议标题：**[Bug][Gateway] 应用 WebSocket 请求使用 Host: app.zone:443 时被拒绝，不带默认端口时正常**

目标仓库：`buckyos/buckyos`。建议优先级：P2。

### 最小对照

在相同 HTTPS 连接目标、TLS SNI、路径和请求头下，仅改变 Host：

| Host | 实际结果 |
| --- | --- |
| `app.example.test` | 101，后续 SignalR handshake 成功 |
| `app.example.test:443` | 403 |

路径为 `/notifications/anonymous-hub?token=buckyos-vaultwarden-lab`，token 是虚构连接标识。无 query、token query、access_token query 的对照得到相同 Host 差异；不能归因为业务认证或查询参数被拦截。

请求示意，可在保留同一 TLS SNI 的两条连接中逐字对照：

```http
GET /notifications/anonymous-hub?token=buckyos-vaultwarden-lab HTTP/1.1
Host: app.example.test:443
Connection: Upgrade
Upgrade: websocket
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Version: 13
```

### 定位与验收

[boot_gateway.yaml::get_app_info_from_req](https://github.com/buckyos/buckyos/blob/a99e27235a4604507e87bcdb9cf94e9d27cdde4e/src/rootfs/etc/boot_gateway.yaml#L308) 对 `REQ.host` 执行 Zone 后缀和精确匹配，带端口时不匹配。

- 按 HTTP authority 语义解析主机名与端口，再执行应用路由匹配；保留原始 authority 与转发语义。
- HTTPS 默认端口省略/显式两种形式结果一致，覆盖普通 HTTP 与 WebSocket；HTTP/2 `:authority` 需补测试，当前没有实测。
- 非默认端口、大小写、尾点、非法 authority 的策略应明确，避免通过简单字符串删端口放宽域名匹配。
- 若最终需 cyfs-gateway 提供解析能力，再从本单关联实现，避免现在建立两个重复 Bug。

## 草稿四：容器实例配置

建议标题：**[Feature][App Runtime / Installer] 补齐容器应用的实例配置和公开地址传递，使同一 PIKG 可跨 Zone 安装**

目标仓库：`buckyos/buckyos`。建议优先级：P2，面向通用发布；本轮实验已有可用适配方式。

### 具体需求和当前边界

Vaultwarden 需要最终 HTTPS `DOMAIN` 和注册开关等实例参数。本次把非敏感 DOMAIN 写入目标专用 AppDoc 的 `container_param`，安装后实际生效；更换目标域名则需要生成不同包内容。

这不代表平台完全没有配置类型：[AppDoc 已有 bash_envs 声明](https://github.com/buckyos/buckyos/blob/a99e27235a4604507e87bcdb9cf94e9d27cdde4e/src/kernel/buckyos-api/src/app_doc.rs#L221)，[安装器也会复制安装参数](https://github.com/buckyos/buckyos/blob/a99e27235a4604507e87bcdb9cf94e9d27cdde4e/src/frame/control_panel/src/app_install_deployer.rs#L664)。但当前容器 loader 未消费这组 bash_envs，SDK 中文移植文档明确将该行为标为规划。Cookbook `serviceConfig` 是校验断言，不是实例参数注入接口。

### 建议的最小范围

- 优先补齐既有声明、安装参数与容器运行时的链路，定义最终公开 URL 的读取或注入方式；先覆盖 DOMAIN 和非敏感功能开关，不先引入另一套配置系统。
- 同一字节的 PIKG 可以在不同 Zone 使用各自的实例值，CLI 和 Desktop 有一致的校验与回读结果。
- 安装计划展示最终配置及来源；明确配置变更何时重启、升级时保留哪些 owner 值、卸载后如何处理。
- 如纳入敏感配置，明确独立存储/引用及脱敏边界，不把值写入共享包、普通计划输出或日志；细节作为设计内容，不宣称已有可用机制。
- 回归实际进程环境、不同 Zone、修改后重启和升级保留，而非仅验 AppDoc 能解析。同步共享类型、SDK/CLI、安装 UI 和中文手册。

## 已有 issue 的补充草稿

### #769：普通第三方 native 后台托管

建议补充 Vaultwarden 用例：已在 Linux OOD 用容器完成基础服务与入口验证；客户端可在 Windows 浏览器或 Bitwarden App 使用，服务器端无容器的 native 托管可继续独立讨论。当前普通 Native App 的 script 路径、HostScript 容器路径与受限 Deno 运行方式，不等于任意第三方可执行程序托管。

如果纳入支持，复用现有生命周期基础设施，明确 OS/架构、运行账号、入口参数、端口、持久目录、重启/进程树清理和升级恢复。Windows 无 WSL 的验收尚未执行。该用例补充现有议题，不另建“Windows 不支持 native”的重复 Bug。

### #806：服务访问说明

建议补充应用自带认证的实例：Vaultwarden 的入口允许 guest/public 后，未经 BuckyOS 登录的请求能到达应用，`/api/sync` 经节点和配置 SN IPv4 入口返回 Vaultwarden 自己的 401，无 BuckyOS 登录跳转。

界面应区分“网关是否要求 BuckyOS 登录”和“应用业务是否要求自己的登录”。“允许访客到达入口”不能被概括为“密码库公开”。本次只验证未认证请求及匿名 WebSocket，不宣称真实客户端 Token、账号同步已经验收。

## Cookbook 修复交付

归属：`lurenpluto/buckyos-app-cookbook`，不向 BuckyOS 主仓库报认证 Bug。

已提交：`b6015c1009c963fe566f57b4f5335d138b15d01d`，`Explain owner password rejection in PIKG delivery`。用户要求源目录直接提交，因此没有创建 PR，也未推送远端。

问题是 verify-hub 已明确返回 Invalid password，helper 将 SDK RPCError 统一隐藏为文件/CLI/SDK/服务错误，误导排查方向。用户确认最初密码输入有误并重试成功。

已有 [修复补丁](../patches/cookbook-auth-error.patch) 和独立工作树：精确映射已知错误，其余服务端内容继续脱敏；工具文档和交付 skill 同步更新。2026-12-26 已执行 32 项专项、154 项全量离线测试、真实 SDK 合成契约及 4 类 PTY 输入检查。本轮在原源目录 main 应用相同补丁，以 Node.js 24.12.0 重跑全部 154 项离线测试通过，提交前后 diff check 均通过。原源目录工作区干净，较 origin/main 领先 1 个本地提交。

## 暂缓及不重复提单的事项

- **匿名卷**：后续真实 Zone 单应用故障恢复已复现旧匿名卷遗留，证据在 product-validation.md；该空卷取证后已清理。可以围绕重建后的卷归属与回收提出后续 Bug，卸载 retain/delete 尚未验证。不能未经数据分类直接建议全局 `docker rm -v`。
- **有状态应用备份/迁移**：虚构条目与附件的重建保留、独立内容恢复已经通过；后续围绕私有数据目录、节点放置、应用感知备份及单写切换收敛能力议题。当前未证明平台数据丢失。已有 [#912](https://github.com/buckyos/buckyos/issues/912) 和 [#879](https://github.com/buckyos/buckyos/issues/879) 面向托管 RDB；Vaultwarden 使用自己的 SQLite，不能直接合并为同一故障。
- **安装完成与 ready**：[#858](https://github.com/buckyos/buckyos/issues/858) 已关闭并记录打开时的就绪检查；当前源码也有 starting/not_running 与探测逻辑。本次只见安装任务完成后运行失败，没有复现其 Desktop 提示回归，先不重开或另提。后续如有 UI 问题，应按真实入口补证据。
- **桌面 iframe**：当前 Web Vault 的 X-Frame-Options/CSP 阻止跨域嵌入，是应用集成条件，不直接定性平台 Bug；在本实验项目跟踪独立页面入口和可信来源嵌入。与 [#895](https://github.com/buckyos/buckyos/issues/895) 的 ready 后首屏连接超时不同。
- **SN、WebSocket 与推送**：标准 Host 的基础链路和短握手已有成功证据。长连接重连、蜂窝访问和手机后台推送尚未验收，不以“尚未测试”新建故障单。

## 去重检查与本轮验证

2026-12-26 在线检索了 buckyos/buckyos、buckyos/cyfs-gateway 的相关 issue，并用 PR 检索检查 OCI、well-known、默认端口和 container_param；Cookbook 仓库未检索到 issue/PR。检索词还包括 Docker 镜像加载、attestation、bash_envs、实例配置、native、guest、volume/匿名卷、备份和 iframe。检索结果不是绝对无重复的保证；本轮正式提交前已再次按四项主题检索，并回读 #769/#806 的现有评论。

逐项回读了 #769、#806、#858 及修复评论、#895、#912、#879；早期 #211/#218/#181 不覆盖本轮三个具体缺陷。核对当前 app_loader、网关模板、安装参数及启动探测源码，交叉检查已有脱敏报告。

分流阶段只改实验文档；获准提交后另完成 Cookbook 源目录修复及离线回归。文档检查覆盖链接、代码围栏、空白和公开材料脱敏；没有修改 BuckyOS 平台源码，不运行 Cargo/平台构建或节点 DV。公开提交需要使用本文件中的脱敏摘要和示例，不上传 private/、完整运行配置或含目标域名的私有包。

## 后续：VW-CLIENT-001 上游提交

客户端重试问题已提交 [dani-garcia/vaultwarden#8154](https://github.com/dani-garcia/vaultwarden/issues/8154)，使用仓库文档和 issue 模板的英文，附复现步骤、失败时间线、最小源码补丁、13 项回归及六分钟自动同步结果。遵循 Web Vault README 指定的 Vaultwarden 反馈入口，未向 Bitwarden 官方支持重复提交。完整记录见 [英文报告](upstream-vw-client-001.md)和[机器回执](../evidence/20261226-upstream-submission.json)。

平台议题列表继续保留；BKO-VW-005 已补 0.1.0 → 0.1.1 升级及数据保留证据，回滚、卸载和迁移仍待验收。BKO-VW-010 路径/会话归属及隔离演练建议未新增提单。

上游状态回读更新：维护者已将原 issue #8154 转为 [Discussion #8155](https://github.com/dani-garcia/vaultwarden/discussions/8155)，认为属于客户端而非 Vaultwarden 服务端维护范围；尚未确认采纳补丁。已在[跟进回复](https://github.com/dani-garcia/vaultwarden/discussions/8155#discussioncomment-20772710)补充固定提交的补丁、测试与证据链接。 此次分流不影响已确认的本地修复，也不改变 BuckyOS 平台问题的归属。


## 2026-12-27：native 阶段重新分流

后续平台改动先经 issue 讨论和负责人审核，详见 [统一评审](platform-issue-review.md)。已创建 [#975](https://github.com/buckyos/buckyos/issues/975), [#976](https://github.com/buckyos/buckyos/issues/976), [#977](https://github.com/buckyos/buckyos/issues/977), [#978](https://github.com/buckyos/buckyos/issues/978), [WebSDK #30](https://github.com/buckyos/buckyos-websdk/issues/30)，并向 [#769](https://github.com/buckyos/buckyos/issues/769#issuecomment-8118365872)、[#958](https://github.com/buckyos/buckyos/issues/958#issuecomment-8118366207) 补充证据；5 条 issue 与 2 条评论均逐字回读一致。014 不直接泛化为已发布 native 运行方式的漏删，011 不忽略 #858/#919 已明确的配置发布成功语义。既有容器 issue 与历史证据保留。

本轮公开正文与回读摘要保存在 [提交回执](../evidence/20261227-platform-issue-submissions.json)及 `docs/issue-submissions/`。匿名卷是实机确认缺陷；跨部署退避是缺陷候选，进程诊断含共享机制补齐；安装完成语义与 native 接入均等待设计审核。没有为 014、SN 或其他未确认观察重复创建 issue。

## 2026-12-27 补充：桌面内嵌策略与平台反馈分开跟踪

前文把 iframe 限制列为应用集成条件仍成立。用户此次实际报告暴露了另一层需求：电脑 Desktop 需要识别应用声明的打开方式，并在无法内嵌或原因不明时提供清晰的新标签页/重试入口。当前只读响应头与源码核对见 [BKO-VW-015 草稿](issue-drafts/desktop-embedding-fallback.md)。已按用户授权提交独立平台增强议题 [#980](https://github.com/buckyos/buckyos/issues/980)，关联已实现手机入口的 #863 和仍待处理的 #895；标题、正文、标签回读一致。平台原型继续保留，等待负责人审核，不推进平台实现。
