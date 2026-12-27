# Vaultwarden 实验的平台议题统一评审

2026-12-27。本文取代此前“更新本地平台组件后直接部署 204”的下一步安排。**平台代码均作为实验原型和候选补丁保留，先提议题、由负责人确认设计及版本安排，再安装平台发布版本验收。** 此前完成源码/证据核对与草稿整理后，本轮按用户明确授权提交。已创建 [#975](https://github.com/buckyos/buckyos/issues/975), [#976](https://github.com/buckyos/buckyos/issues/976), [#977](https://github.com/buckyos/buckyos/issues/977), [#978](https://github.com/buckyos/buckyos/issues/978), [WebSDK #30](https://github.com/buckyos/buckyos-websdk/issues/30)，并向 [#769](https://github.com/buckyos/buckyos/issues/769#issuecomment-8118365872)、[#958](https://github.com/buckyos/buckyos/issues/958#issuecomment-8118366207) 补充证据；5 条 issue 与 2 条评论均逐字回读一致。本轮没有继续改平台实现、创建 PR、commit/push 或操作 204。

## 必须先对齐的既有决定

1. [#769 的负责人意见](https://github.com/buckyos/buckyos/issues/769#issuecomment-7467457183)将无容器 native 后台视为受信任的系统服务，指出直接经普通 App PIKG 开放的安全风险。当前原型新增 `RuntimeType::NativeBinary`，并不能证明平台已经选择这种接入方式。首先要讨论 App 与服务的分类、统一交付和受管生命周期，不预设接受我们的入口。
2. [#858 的修复说明](https://github.com/buckyos/buckyos/issues/858#issuecomment-7709767946)明确保留“安装完成＝调度配置已发布”；更新的 [#919 说明](https://github.com/buckyos/buckyos/issues/919#issuecomment-8083848255)继续保留该语义，通过打开时检查目标部署解决就绪问题。因此 BKO-VW-011 的现象成立，但“安装任务必须等进程健康，否则自动回滚”是跨平台契约变更提案，不应直接写成现有机制违反约定。
3. [#945](https://github.com/buckyos/buckyos/issues/945#issuecomment-8076505871)已有服务日志跨 PID 回收实现；[ #836](https://github.com/buckyos/buckyos/issues/836)已讨论容器 Worker 的退出原因与按部署退避；[ #593](https://github.com/buckyos/buckyos/issues/593)明确进程组与 PID 校验边界。node-daemon 新建议应衔接这些机制，不能各自再建一套策略。

历史报告中的“已修复”统一理解为**实验分支已验证候选实现**，不表示主线合入、负责人认可、发布或 204 已部署。

## 已提交首批 5 条，等待负责人审核

建议优先级仅供讨论，没有设置 milestone 或指派。4 条归 `buckyos/buckyos`，1 条归 `buckyos/buckyos-websdk`；使用仓库已有 suggestion/question/enhancement/bug 标签，未创建新标签。B 暂用 question，明确为待复核的缺陷候选。

| 草稿 | 分类 / 建议优先级 | 核心问题与范围 | 归属与关联 |
| --- | --- | --- | --- |
| [A：非 RDB 应用部署验收与失败恢复](issue-drafts/activation-contract.md) · [#975](https://github.com/buckyos/buckyos/issues/975) | 设计讨论 / P1 | 配置发布、实际部署、业务健康和可回退基线如何区分；安装任务是否维持原语义，是否增加显式验证阶段 | Installer / Scheduler / Control Panel；011，关联 #858/#919/#912 |
| [B：native 失败退避的部署归属](issue-drafts/native-deployment-backoff.md) · [#976](https://github.com/buckyos/buckyos/issues/976) | 缺陷候选 / P2 | 同实例换版本或回滚不应无条件继承旧失败等待；同部署仍需限速 | node-daemon / NativeProcess；012，关联 #836 |
| [C：native 进程与启动尝试诊断](issue-drafts/native-process-diagnostics.md) · [#977](https://github.com/buckyos/buckyos/issues/977) | 缺陷及能力补齐 / P2 | PID、启动时间、退出原因、本次日志必须对应同一部署/尝试；明确保留、轮转及不可用状态 | node-daemon / 状态消费方；013，含 014 设计约束，关联 #593/#836/#945 |
| [D：容器重建后的匿名卷归属](issue-drafts/container-anonymous-volumes.md) · [#978](https://github.com/buckyos/buckyos/issues/978) | 实机确认缺陷 / P2 | 镜像声明的匿名卷在重建后成为无引用对象，未纳入实例数据合同 | node-daemon / App 存储；006，与镜像装载 #955 分开 |
| [E：PIKG 构建的目标能力声明](issue-drafts/pikg-capability-metadata.md) · [#30](https://github.com/buckyos/buckyos-websdk/issues/30) | SDK 能力补齐 / P2 | AppDoc 已有 req_capbilities，但 app.json 入口拒绝该字段；需明确统一生产/消费链路 | WebSDK / PIKG；关联 #769，host_native 仍只是待审键名 |

B/C 的完整运行证据来自本地新增 NativeBinary 的独立 Zone。实验前基线中已有共享 NativeProcess 的相应实现，可支持源码定位；尚未在已发布的 Deno/Agent 运行方式上做同场景实机复现。已提交正文保留这个限定，不把原型实验写成正式版线上故障。

## 补充现有议题，不重复创建总需求

- **[#769：native 后台交付与管理](https://github.com/buckyos/buckyos/issues/769)**：作为主议题，[本轮补充已提交](https://github.com/buckyos/buckyos/issues/769#issuecomment-8118365872)；保留 [原草稿](issue-drafts/native-service-scope.md)。提交内容包括 Linux 用例、可复用能力和实验边界，请负责人选择“受信任服务”还是受限 App runtime 的正式方向；确认 OS 身份、准入、权限提示、包格式、资源/子进程收容和发布计划。Windows 继续延后。不要另开一个同义“支持 native App”的总单。
- **[#958：实例配置与公开地址](https://github.com/buckyos/buckyos/issues/958)**：[本轮补充已提交](https://github.com/buckyos/buckyos/issues/958#issuecomment-8118366207)，保留 [原草稿](issue-drafts/instance-config-followup.md)，增加 native/受信任服务也需要 DOMAIN 的事实，讨论受控配置输入，不要求照搬容器环境注入。
- **[#955](https://github.com/buckyos/buckyos/issues/955)、[#956](https://github.com/buckyos/buckyos/issues/956)、[#957](https://github.com/buckyos/buckyos/issues/957)**：仍 open，保留原镜像、well-known 和 Host 端口问题；此次没有新一轮对应修复验收，不重复提单或声称已解决。
- **[#806](https://github.com/buckyos/buckyos/issues/806)**：原认证说明证据已补，保持关联。native 的宿主权限提示先在 #769 统一设计，待确定方案再补具体 UI 需求。

本次回读 #769/#958 的 assignee 为 waterflier，可作为主线设计协调入口；CODEOWNERS 未为此次涉及的 node-daemon 等路径指定负责人。具体审核人由项目分派，本轮没有另行指派、@负责人或发送站外通知；issue/评论按用户授权提交。

## 014 与其他观察如何归档

| 观察 | 当前分类与动作 |
| --- | --- |
| 014：独立监督日志 delete 后残留 | 发生在本实验新增的 NativeBinary 日志路径。既有 Deno/Agent 用实例日志目录，不能据此断言它们都有相同漏删 Bug。合入 #769 的生命周期约束及草稿 C 的日志合同，不另提“正式版通用 native 漏删” |
| 按每次启动轮转当前/.1 | 只是候选方案。会减少快速重试时可用历史，且未限制单次长运行大小；须与 #945 的现有日志设施协调，不能把 16 MiB 阈值改为每次启动轮转当作无需讨论的细节 |
| 私有 SQLite、附件、密钥的一致备份恢复 | 本地和容器实验通过应用感知备份。没有数据丢失证据。先作为 #769/A 的恢复边界；后续可独立提平台备份接入需求，与托管 RDB 的 #879/#912/#925 区分 |
| SN 路径、会话归属和隔离演练（010） | 需求候选；已有链路成功证据，客户端 VW-CLIENT-001 单独归属。先核对网关管理/诊断能力再提独立增强，不能写成 SN 自动恢复失败 |
| staging handle expired | 多次观察到警告，业务任务结果与数据正确；待确认清理幂等/重复消费语义，暂不标安装失败 Bug |
| 历史解包缓存仍占 466,082,009 字节 | 需核对引用、回滚保留和 GC 合同；不直接要求卸载时清空共享包仓库 |
| 卸载节点 errors 的顶层呈现 | 当前只有源码/单测线索；先补正式 CLI 故障注入，不能宣称顶层已经错误报告成功 |
| cgroup / 脱离进程组子进程 | native 信任模型和运行边界待决，先纳入 #769，批准方向后按负责人要求拆分，不暗示已验证完整沙箱 |
| 运行库、GLIBC 2.39、16 个私有库 | 应用打包责任及可复用审计建议；204 的 ABI 通过不等于平台 native 支持，不提“平台必须安装 libpq/MariaDB” |
| NFS ZIP 泛型修正、multicall sleep 测试夹具 | 编译/测试的独立事项，不能夹在 native 功能提交里默认接受；如需上游修改，分别核对主线复现后提单 |

## node-daemon 改动的审核重点

| 改动入口 | 为什么需要平台负责人审核 |
| --- | --- |
| `native_binary.rs`、`app_loader.rs`、`node_daemon.rs` | 新执行类型、root supervisor 的 pre-exec、专用 UID/GID、Landlock/seccomp、能力上报及失败关闭；决定正式服务接入及信任边界 |
| `native_app.rs` | 失败计数、部署切换、接管、停止与日志生命周期为多种 native 运行方式共用；要覆盖既有 Deno/Agent，Model 保持自己的合同 |
| `service_pkg.rs` | reaper 是共享基础设施，不能抢其他 Child 的 wait 状态；退出缓存须防 PID 复用、明确容量和重启后不可用；Linux 测试不替代其他 OS 回归 |
| `app_mgr.rs` | 实例报告字段已有，但填值和错误含义变化会影响 CLI/UI/调度诊断；需要统一消费方语义 |
| SDK、`buckyos-api/native_app.rs`、Node Updater reader | 新 manifest/节点绑定策略、能力声明和版本兼容是平台合同；已实现版本 1 不等于获准发布 |
| scheduler + Control Panel | 健康门禁和自动恢复影响非 RDB 通用安装流程，远超过单个 Vaultwarden 包；不能以 native 测试替代容器、静态网页、模型、RDB 和多节点验收 |

候选实现中的 `DeploymentError.detail` 用作部署标识、256 条退出缓存、每次轮转日志、180/210 秒激活等待都是待审设计选择；问题和验收条件不能绑定这些实现细节。批准后再按决定拆分提交，避免直接合入现有混合实验 commit。

## 本地改动与交付状态

- BuckyOS 本地 `36732066e` 合并了 native 原型、安装验收、配套文档和一个 NFS 编译修正；`91eab6aaf` 为日志 disposition。工作区另有 012/013 的未提交改动。它们均保留，不撤销、不推送、不当作已发布修复。
- 实验仓库上一批 `cffa12c` 已提交，本轮新材料、草稿和提交回执尚未 Git commit/push；GitHub issue/评论已提交。脱敏报告/补丁可作为审核附件；现有本地提交 SHA 不自动变成可访问的 GitHub 链接。
- 204 上原容器继续作为对照，native 服务从未安装。后续必须先经过议题审核、平台版本发布和对应升级/回退准备，再安排独立实例验收。
- 本轮没有重跑 Cargo/DV：没有改平台代码。核对范围是原型前基线 `a99e27235`、本地 commits/工作区、已存实验报告、线上 issue/评论，以及 SDK main 的 `pikg.ts`。本轮联网摘要见 [核对记录](../evidence/20261227-platform-issue-review.json)。

## 公开提交与回读归档

机器回执见 [20261227-platform-issue-submissions.json](../evidence/20261227-platform-issue-submissions.json)。以下正文与 GitHub 回读逐字一致，已移除不能公开访问的本地附件链接；原始私有配置、数据库和凭据未上传。

| 线上条目 | 公开正文归档 |
| --- | --- |
| [#975](https://github.com/buckyos/buckyos/issues/975) | [正文](issue-submissions/activation-contract.md) |
| [#976](https://github.com/buckyos/buckyos/issues/976) | [正文](issue-submissions/native-deployment-backoff.md) |
| [#977](https://github.com/buckyos/buckyos/issues/977) | [正文](issue-submissions/native-process-diagnostics.md) |
| [#978](https://github.com/buckyos/buckyos/issues/978) | [正文](issue-submissions/container-anonymous-volumes.md) |
| [#30](https://github.com/buckyos/buckyos-websdk/issues/30) | [正文](issue-submissions/pikg-capability-metadata.md) |
| [#769](https://github.com/buckyos/buckyos/issues/769#issuecomment-8118365872) | [正文](issue-submissions/native-service-scope.md) |
| [#958](https://github.com/buckyos/buckyos/issues/958#issuecomment-8118366207) | [正文](issue-submissions/instance-config-followup.md) |

下一步等待负责人确认 #769 的服务接入方向、#975 的完成语义以及共享 node-daemon 策略，再根据平台正式版本安排隔离验收。现有代码保留为原型，不直接部署到 204。

## 实验材料发布范围

用户已授权将 issue 提交记录与相关文档 commit/push 到实验仓库。当前分支已有实验提交 `cffa12c`，本轮文档提交沿用其历史；平台仓库的源码、提交与工作区不变。本轮新增提交仅含文档和脱敏 JSON；运行库审计脚本、新平台补丁和打包修改继续本地保留。提交前以 Git 索引核对文档链接，避免发布仅在工作区可用的链接。

现有容器可独立推进 [iOS 客户端验收](ios-client-validation.md)，不将平台原型部署到目标 OOD。
