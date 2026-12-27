# Vaultwarden on BuckyOS 实验

目标不止是运行密码管理器：通过一个真实的第三方服务，验证 BuckyOS 的打包安装、持久数据、应用入口、客户端兼容性和 SN 公网链路，并持续产出平台问题及改进建议。

2026-12-26 先使用容器版，2026-12-27 在保留容器基线的同时推进 Linux x86_64 native PIKG。Vaultwarden 保留自己的认证和 Bitwarden 协议；BuckyOS 管理应用生命周期、数据和外网入口。Windows 暂缓。

## 许可证

Copyright (C) 2026 vaultwarden-buckyos contributors.

本仓库自有代码采用 **GNU Affero General Public License 第 3 版，仅此版本（`AGPL-3.0-only`）**，完整文本见 [LICENSE](LICENSE)。第三方代码、上游补丁及包含上游代码的适配文件按 [第三方许可声明](THIRD_PARTY_NOTICES.md)保留原许可和版权声明；根目录许可证不重新授权这些内容。

Vaultwarden 服务端采用 AGPLv3，Web Vault 及其客户端补丁保留 GPLv3，WebSDK 补丁保留 Apache-2.0。发行镜像或 PIKG 前还须完成 [对应源码与许可材料清单](docs/release-source-checklist.md)。当前只补齐仓库级声明和相关许可文本，尚未完成发行包的依赖审计、完整对应源码交付及包内许可装配；现有实验包不因此达到公开分发条件。

## 当前状态

> **Desktop 打开体验（2026-12-27）**：Vaultwarden 的现有响应头禁止跨域桌面内嵌，服务本身的只读健康检查正常。电脑端打开方式声明和友好提示已提交 [#980](https://github.com/buckyos/buckyos/issues/980)，关联 #863/#895；等待平台负责人审核，保留上游嵌入策略，当前仍使用独立网页入口。

> **首次初始化与分发门槛（2026-12-27）**：已向 #958/#955 补充同包跨 Zone 冷安装的阻塞与验收要求；[首次账号初始化](docs/first-account-initialization.md)仅在本地隔离验证，未接入平台安装流程。暂不上架，204 保持不动，等待平台正式版本后再做完整首装验收。

> **iOS 实测进展（2026-12-27）**：现有容器上的 iPhone 登录、手机新条目到网页、网页备注经手机手动同步，以及启用系统设置后的 Safari 自动填充已通过。网页文本附件到手机、手机图片附件到网页的双向操作已通过；手机自动更新仍待验收，详见 [iOS 记录](docs/ios-client-validation.md)。native 平台原型继续等待审核与发布。

> **平台审核优先（2026-12-27）**：本地 native 改动仅作为实验原型和候选补丁。后续先按 [平台议题统一评审](docs/platform-issue-review.md)讨论并由负责人确认设计、分派与版本计划，再安装平台发布版本到 204 验收。当前不推进本地平台补丁直接部署。已创建 [#975](https://github.com/buckyos/buckyos/issues/975), [#976](https://github.com/buckyos/buckyos/issues/976), [#977](https://github.com/buckyos/buckyos/issues/977), [#978](https://github.com/buckyos/buckyos/issues/978), [WebSDK #30](https://github.com/buckyos/buckyos-websdk/issues/30)，并向 [#769](https://github.com/buckyos/buckyos/issues/769#issuecomment-8118365872)、[#958](https://github.com/buckyos/buckyos/issues/958#issuecomment-8118366207) 补充证据；5 条 issue 与 2 条评论均逐字回读一致。

- 最新一轮：[完整运行库/ABI、跨部署退避和进程诊断](docs/linux-native-runtime-recovery.md)已本地验证。16 个私有库、GLIBC 2.39 门槛；012/013 修复通过四次失败后回滚和自动恢复，客户端/附件/备份内容保留。204 独立 ABI 装载通过，但设备报告未声明 host_native，尚未部署 native 服务。平台 `91eab6aaf` 和后续源码改动保留本地；实验记录 `cffa12c` 与本轮文档按授权发布，运行脚本、打包修改及新平台补丁仍留本地。下一步见 [204 准备清单](docs/linux-native-ood-readiness.md)。

- BKO-VW-014 已本地修复：native 当前/轮转输出日志随 retain/delete 处理，并在节点回执列明；真实轮转、保留及删除回归通过。native 后端的两个独立 Web Vault 浏览器已完成解密、双向自动同步和附件往返；在线备份恢复到独立空实例后，全新浏览器登录、解密及附件摘要一致。见 [本轮报告](docs/linux-native-client-recovery-validation.md)和[机器证据](evidence/20261227-linux-native-client-recovery.json)。平台候选已本地提交 `91eab6aaf`，未推送；实验材料 `cffa12c` 随本轮文档发布；该实验轮未操作 204。

- BKO-VW-011 已修复并通过全新本地 Zone 回归：native 安装任务等待当前部署就绪，故障包明确 Failed 并自动恢复旧版；正常升级、显式回滚、崩溃自愈及两条新旧数据保留通过。012/013 后续本地修复见最新报告，staging 清理告警继续记录。该轮未操作 204 与容器版，见 [修复报告](docs/linux-native-readiness-fix.md)和[机器结果](evidence/20261227-linux-native-readiness.json)；[修复前证据](docs/linux-native-zone-validation.md)保留。
- BuckyOS 源码基线：`a99e27235a4604507e87bcdb9cf94e9d27cdde4e`，版本 `0.7.1`。
- 开发机：Linux x86_64、Docker 29.9.2 可用；没有运行中的 BuckyOS Zone。`uv run src/check.py` 返回 `Not Running`。
- 上游基线：Vaultwarden `1.38.0`，官方镜像摘要已记录在 [image-baseline.json](evidence/image-baseline.json)，Dockerfile 使用该摘要。
- 容器镜像已构建，本地冒烟通过：Web/API、401、Apple association、WebSocket/SignalR、SQLite 完整性、重建后重新打开原数据目录，以及容器/匿名卷清理。[机器报告](evidence/20261226T075118Z-a2278b-container-smoke.json)，[工作日志](docs/worklog.md)。
- 用户已指定测试 OOD。现场为 BuckyOS 0.7.1、CLI/SDK 0.7.233，check.py 返回 Activated / Running；原有两个容器保持运行。
- 已生成 0.1.0 Linux x86_64 容器 PIKG，通过 doctor/build/pack/info 和 Cookbook check；同一字节的包已传到 OOD，并由节点原装 CLI 再验通过。包未签名、未上架。
- 用户完成 owner 登录及正式安装；启动阶段暴露嵌套 OCI index 解析缺陷。已用 Docker 官方 load 预载原包的同摘要镜像，再由 BuckyOS 自动启动，当前容器 healthy。平台自动装载缺陷尚未修复，不能把本次结果视为无人工步骤的完整首装通过。
- 节点网关、默认公网和强制连接已配置 SN IPv4 的首页/API/未认证 401、WebSocket 101 与 SignalR 握手通过；Apple association 经网关仍为 404。显式 Host 带 :443 时网关返回 403，作为独立兼容性问题记录。
- 注册仍关闭，已通过官方邀请流程创建专用实验账号。Web Vault 的注册、退出后登录、虚构条目保存、附件往返，以及独立副本的新登录和内容恢复通过。BuckyOS 在停止实验容器后约 5.26 秒自动重建，数据保留、其他应用未重启；旧空匿名卷遗留已记录并清理。两台真实电脑的跨网络网页双向同步已通过；扩展自动填充与桌面内嵌按用户选择延后；iPhone 登录、双向手动同步、Safari 同域自动填充和双向附件已通过，自动更新待验收。详见 [产品验收记录](docs/product-validation.md)及[机器报告](evidence/20261226-product-validation.json)。
- SN 业务实验通过：固定配置的 SN IPv4 后完成真实 Web Vault 登录、写入和附件往返，并用唯一探针关联 OOD 日志。客户端 TCP 中断约 30 秒后自动重连，恢复网络后约 168 秒完成补偿同步；当前 Web Vault 随机等待 2～5 分钟重试。重连后双向更新与附件摘要一致。后续同版本隔离 RTCP 两端在短断连/六分钟离线后自动重建通过；但网页首次重连失败后未继续自动同步，手动刷新恢复，记录 VW-CLIENT-001。真实公网 SN 故障和小时级稳定性仍待测。见 [SN 验收记录](docs/sn-reconnect-validation.md)。
- VW-CLIENT-001 已确认并修复，0.1.1 已正式升级到实验 OOD；六分钟断线、首次重试失败后的再次自动重连/补同步、双向编辑及附件回归通过。正式升级后全新公网 SN 浏览器登录与数据保留通过；平台自动装载仍沿用人工预载，未视为已修复。详见 [修复与升级验收](docs/client-retry-fix.md)。
- 实验代码、测试、脱敏证据和平台跟踪统一保存在 [vaultwarden-buckyos](https://github.com/lurenpluto/vaultwarden-buckyos) 的 `main` 分支；VW-CLIENT-001 已用英文反馈到 [Vaultwarden #8154](https://github.com/dani-garcia/vaultwarden/issues/8154)，附复现证据与最小补丁；现已转为 [Discussion #8155](https://github.com/dani-garcia/vaultwarden/discussions/8155)，按客户端问题跟踪。[本轮节点及包报告](evidence/20261226-ood-package-baseline.json)已脱敏；部署配置、包和原始回执留在忽略目录。

## 任务入口

| 文件 | 用途 |
| --- | --- |
| [第三方许可声明](THIRD_PARTY_NOTICES.md) / [发行源码清单](docs/release-source-checklist.md) | 自有代码与上游许可边界、发行前待补材料和核验要求 |
| [跨 Zone 试用包分发预检](docs/publication-readiness.md) | 当前包不可直接通用分发的原因、发布条件及 Cookbook 命令 |
| [iOS 客户端实测](docs/ios-client-validation.md) | 登录、手动同步、自动填充、手机附件及未验证项 |
| [数据目录与存储适配](docs/storage-integration.md) | 兼容持久目录、容器/native 接入边界和生命周期建议 |
| [Native 日志、客户端与恢复](docs/linux-native-client-recovery-validation.md) | 014 修复、真实双浏览器同步、附件和空实例恢复 |
| [Native 卸载与重装](docs/linux-native-uninstall-validation.md) | retain、delete、空库重装及监督日志清理边界 |
| [BKO-VW-011 修复验收](docs/linux-native-readiness-fix.md) | 实际就绪门禁、失败自动恢复和数据回归 |
| [Linux native 独立 Zone 验收](docs/linux-native-zone-validation.md) | 标准安装、生命周期、数据保留与失败恢复缺口 |
| [Linux native PIKG 方案](docs/linux-native-pikg-plan.md) | 当前能力、离线探针、最小平台改造与 204 隔离验收门槛 |
| [预研与决策](docs/research.md) | 已核对的能力、路线和来源 |
| [Zone 密码库设计草案](docs/product-architecture.md) | 多设备前端、OOD 服务、开源路径与分布式数据边界 |
| [平台问题与建议](docs/platform-findings.md) | 平台侧发现、证据强度、影响及后续动作 |
| [Issue 提交与跟踪](docs/issue-triage.md) | #955–#958、已有议题评论、Cookbook 提交和待验证项 |
| [SN 链路与恢复](docs/sn-reconnect-validation.md) | 认证业务路径、30 秒客户端断连、自动补同步与附件证据 |
| [RTCP 隔离与长离线](docs/rtcp-recovery-validation.md) | 平台重建通过、客户端首次重试失败后的停止重试及正式服务隔离证据 |
| [上游英文反馈](docs/upstream-vw-client-001.md) | Vaultwarden Discussion #8155 的复现、补丁及维护者分流 |
| [客户端重试修复](docs/client-retry-fix.md) | 两行源码补丁、六分钟自动同步回归及 0.1.1 正式升级 |
| [下一阶段安排](docs/next-phase.md) | 日常备份、后续 SN 故障场景与可重复安装 |
| [双端产品验收](docs/product-validation.md) | 网页端、扩展的分工，真实数据保留、独立恢复与待确认项 |
| [验证计划](docs/validation-plan.md) | 分阶段验收，明确什么算通过 |
| [工作日志](docs/worklog.md) | 本轮实际操作、结果与下一步 |
| [容器适配](container/Dockerfile) | 数据目录入口与 Web Vault 重试修复 |
| [打包说明](packaging/README.md) | 用现有 PIKG 工具进入 BuckyOS |
| [OOD 交付步骤](docs/ood-delivery.md) | Cookbook 认证、安装、回读及当前阻断 |
| `evidence/` | 可共享的脱敏机器结果和基线 |
| `runtime/`、`private/` | 忽略的本机状态、测试数据、凭据及原始现场资料 |

## 重跑本地容器验证

```bash
./scripts/build-image.sh
python3 scripts/smoke.py
```

构建脚本先使用普通用户的 Docker；只有收到 permission denied 才使用 `sudo -n docker`。整个脚本仍以普通用户运行。

冒烟脚本绑定一个动态分配的本机回环端口，运行独立命名的实验容器；完成后删除该容器，保留 `runtime/` 中的合成测试状态和 `evidence/` 中的报告。不会修改已有容器或 BuckyOS。脚本检查服务、Web Vault 文件、未认证 API、Apple association 路由、WebSocket/SignalR 握手、SQLite 完整性，以及重建容器后重新打开同一数据目录。

这不是浏览器/手机客户端测试，也不是 BuckyOS 或 SN 验收。专用合成账号的真实 Web Vault 操作、重建保留和独立恢复已经另外验证；真实第二台电脑通过外部网络登录编辑，第一端已读到其修改；网页双向同步已通过。

容器启动必须提供 `BUCKYOS_DATA_DIR` 和 `DOMAIN`。前者映射到 Vaultwarden 的 `DATA_FOLDER`；后者在正式链路测试时必须是实际 HTTPS 应用域名。默认关闭自助注册，未配置管理后台令牌。

当前 Linux native 平台实现已本地提交为 `36732066e`，提交前检查范围与既有 lint 限制见 [提交核对](evidence/20261227-linux-native-commits.json)。历史报告的“未提交”描述保留为当时状态，未推送、未部署到 204。

## 下一步

1. 按 [平台议题统一评审](docs/platform-issue-review.md) 跟踪本轮 #975–#978、WebSDK #30 与 #769/#958 补充，等待负责人讨论及平台版本更新；既有 #955–#958 继续保留。
2. 按 [下一阶段安排](docs/next-phase.md)，SN 业务路径和短时客户端断连已通过，接下来完善可重复备份/恢复及安装流程；隔离 RTCP 自动重建已验证，网页重试修复与 0.1.1 升级已完成，后续跟踪客户端上游贡献路径、小时级离线与回滚；真实公网 SN 故障需独立测试 Zone；扩展自动填充和桌面内嵌延后。
3. 当前实例已经安装；需要 CLI 回读时使用 ood-upgrade.sh status，避免重复首装。

## Linux native 本地阶段

Linux native 已从 [最小执行夹具](docs/linux-native-local-validation.md)推进到[独立 Zone 的标准安装和生命周期验证](docs/linux-native-zone-validation.md)。安装就绪门禁和失败恢复已修复；[retain 重装与 delete 空库重装](docs/linux-native-uninstall-validation.md)通过。BKO-VW-014 已通过最小修复与真实轮转清理回归；[native 网页客户端、附件和备份恢复](docs/linux-native-client-recovery-validation.md)已通过本地隔离验证。[运行库/ABI 闭包、跨部署退避与进程诊断](docs/linux-native-runtime-recovery.md)已本地回归；历史包缓存回收继续跟踪。204 仅 ABI 预检通过，平台更新、独立 native 部署及 native 公网/SN 尚未验证，容器对照保留。
