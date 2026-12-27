# 工作日志

## 2026-12-26：建立容器实验基线

### 授权与范围

用户同意容器版先行，并要求在 ~/work 下建立独立任务目录；重点记录 BuckyOS 平台问题与建议。当前未指定实际安装节点，已询问测试节点选择；独立材料准备和本机回环容器验证不依赖该答案。

### 环境核对

- 主机：开发机，Linux x86_64。工作盘约 1.9 TiB 可用。
- BuckyOS 源码：a99e27235a4604507e87bcdb9cf94e9d27cdde4e，0.7.1。
- `uv run src/check.py`：退出 1，Not Running；没有 /opt/buckyos 身份文件、node_daemon 或 3182 激活服务。
- uv 为运行现有项目脚本更新了已有虚拟环境中的依赖；BuckyOS Git 工作区没有新增的受跟踪文件改动。
- Docker 29.9.2，linux/x86_64；普通用户无 socket 权限，sudo -n docker 可用；开始时没有运行中的容器。
- 没有发现当前 buckyos CLI 或同级 buckyos-websdk checkout。当前仅有旧 buckycli 构建产物，不将其当作新 CLI。

### 准备内容

- 核对上游最新 release 为 1.38.0，拉取官方 GHCR 镜像并固定摘要。
- 添加 BUCKYOS_DATA_DIR → DATA_FOLDER 的最小入口适配，保留上游 /start.sh。
- 准备固定端口 8080 的 www 服务声明、单实例 PIKG 草稿及发布者身份替换脚本。
- 建立分阶段验证计划和平台侧跟踪记录；容器清理检查后累计六条。

### 实测结果

- 本地镜像 `local/buckyos-vaultwarden:0.1.0-amd64` 构建成功；镜像 ID 见机器报告。
- 二进制报告：Vaultwarden 1.38.0、Web-Vault 2026.11.5。`/api/config.version` 为 2026.6.0，是兼容版本，不等于服务端版本。
- 第一次探针在 WebSocket 101 之后超时：测试脚本误发 SignalR `protocol=json`，上游只接受对应的 `messagepack` 握手。按上游实现修正后通过。不是 BuckyOS/网关故障；失败报告保留，原报告中 `server_version` 是误命名的 API 兼容版本。
- 第二次：[机器报告](../evidence/20261226T074913Z-b08f70-container-smoke.json) 的全部断言通过，包括 Web/API、未认证 401、Apple association JSON、WebSocket 101 与 SignalR 双向握手。
- 停止容器后 SQLite quick_check=ok，初始化数据库共 32 张表；重建容器后相同数据库可重新打开，数据目录标记保留。没有创建账号或真实密码条目，不能据此宣称账号恢复通过。
- 测试容器已删除；合成状态保留在 runtime/ 并被 Git 忽略，脱敏报告在 evidence/。
- 清理复核发现上游镜像的 VOLUME /data 仍创建匿名卷；最初两轮遗留三个空卷。已确认创建时间和空目录后逐个删除，记录为 BKO-VW-006。实验脚本改为清理自己创建的匿名卷，并在 [最终报告](../evidence/20261226T075118Z-a2278b-container-smoke.json) 再次通过全部断言，`container_removed=true`、`anonymous_volumes_removed=true`。
- Python/Shell 语法、JSON 解析及文档本地链接检查通过。没有运行 BuckyOS Cargo 测试、完整构建或 DV，因为本轮未修改平台代码，也没有运行中的 Zone。

### 尚未完成

测试节点/身份确认、当前 CLI 准备、PIKG 校验打包、正式 App 安装、网关/SN 联调、真实客户端和账号数据恢复。

## 2026-12-26：指定 OOD，关联仓库并完成私有 PIKG

用户创建专用 GitHub 仓库，授权在指定 OOD 部署测试，并提供本机 buckyos-app-cookbook 作为参考。已关联 origin；应用集成和交付采用 Cookbook 手册及现有 pikg-delivery 工具，版本 f9c05967999c098381b050d35de1ebaecd5095c3。

- 目标 OOD 的 check.py 返回 Activated / Running；BuckyOS 0.7.1，已安装分发清单 build_id 为 a8b04f04c17c7b966fdadc5113c0bf2685887cb4:linux:x86_64，CLI/SDK 0.7.233。不能把开发机最新源码直接当成节点运行版本。
- 节点已有两个应用容器，未修改它们；不升级、不重装、不重启整个 Zone。只在 owner home 下建立独立实验目录。
- 核对实际 Zone owner 和节点网关后生成私有目标配置。未读取设备私钥或复制身份目录；从 OOD 复制的只有公开 CLI/SDK/Deno 分发文件。
- 现有 CLI owner 身份尝试返回 DEVELOPER_IDENTITY_DISABLED，当前无可用 owner 会话。没有开启开发者模式或使用设备会话；交付准备为 --auth password 的正常登录和按需二次确认。尚未调用 app fetch，未产生安装计划或任务。
- 配置路径已核对：DOMAIN 写入生成的私有 AppDoc container_param，安装器会复制此字段；不是在 Cookbook serviceConfig 中传值。平台记录 BKO-VW-004 已更新。
- CLI Docker 导出只调用 docker。普通用户无 socket 权限，build-pikg.sh 按 permission denied 条件提供临时 sudo docker 包装器；整套 CLI 仍为普通用户运行，实际导出成功。
- 0.1.0 PIKG 的 doctor/build/pack/info 均通过，canonical_match=true、offline_content_validation=passed、signature_validation=not-present。Cookbook check 在开发机和目标 OOD 均成功，包摘要一致，原始回执在 private/。
- OOD 没有 PATH 中的 Node，因此复制开发机已有的 Node 24.12.0 到实验目录 runtime/ 运行 Cookbook；未安装系统级软件。目标机原装 /opt/buckyos/bin/buckyos 负责离线验包和后续安装。
- 计划应用域名通过节点 loopback TLS 验证，TLSv1.3，证书有效至 2027-01-27；域名前缀未出现在当前网关应用路由中。安装分配尚未发生，不能保证计划域名最终不发生冲突。
- sn_zone_info.json 声明 self_cert 和 relay_sn，但这是持久配置记录，不是实际中继成功证据。本轮没有把证书可用等同于公网或 SN 可用。
- 已准备 scripts/ood-delivery.sh 的 check / plan / install / status；固定包摘要，复用 Cookbook 密码提示，输出写入私有回执。节点 check 已实跑，安装需要 owner 终端操作。

当前等待：owner 在目标终端隐藏输入密码以完成正式安装；随后回读任务和实例，再开展网关、SN 及客户端验证。公开报告不包含真实 Zone 身份、IP、私有绝对路径或凭据。

### 公网入口补充核对

- 应用域名同时解析出 A 和 AAAA；默认连接选择 IPv6，不能把默认 HTTPS 成功当成 SN 证据。
- A 记录与配置中的 relay_sn IPv4 一致。保留相同 Host/SNI，分别强制访问 SN IPv4 和 OOD 内网地址，TLS 校验均通过，证书摘要相同，未安装应用的 /alive 均返回 403。
- 这证明计划域名的公网入口和节点证书可达；没有应用实例、业务请求或中继会话日志关联，尚未验收应用经 SN 工作。后续继续分别保存默认 IPv6、强制 SN IPv4、节点直连三条路径。
- 完成 Shell/Python 语法、JSON、本地文档链接、无效 DOMAIN 拒绝和已有元数据防覆盖检查；公开目录未发现真实目标身份、内网地址或私有绝对路径。BuckyOS 源码未修改，未运行平台 Cargo、完整构建或 DV。Git 仅关联 origin，未创建提交或推送。

## 2026-12-26：认证错误诊断、正式安装和公网基础链路

- 用户最初两次输入密码后只得到通用错误。节点 verify-hub 在 16:18:33、16:19:02 返回 Invalid password；没有进入安装。核对目标 Zone/owner 一致，真实 SDK 配合模拟传输、PTY 合成输入均通过。用户随后确认最初口令输入有误并重试成功。没有读取、重置或代填真实口令。
- 修复 Cookbook 把 SDK 明确密码拒绝隐藏成通用错误的问题；只允许固定错误映射，不直接输出任意 RPC 内容。独立工作树 codex/pikg-auth-errors，补丁在 patches/。节点实验工具已更新，原版留在 private/。原 Cookbook 主工作副本与 BuckyOS 未修改，未提交/推送。
- PIKG 专项 32 项通过。首次受限环境的全量测试挂起并停止，不记为通过；随后显式列出所有测试文件重跑，154 项全部通过，git diff --check 通过。真实 SDK 合成契约、ASCII/中文/粘贴/长输入四种 PTY 场景通过，未访问真实账号。
- 16:26:29 控制面板安装任务完成，调度器分配 www 端口和 public 路由，但没有运行实例。node-daemon 持续报归档中缺少 config 字段。确认 Docker 29 产生嵌套 OCI index 和 attestation，加载器误按 manifest 解析；另发现后续固定按 config 摘要比对与 Docker image ID 语义不匹配。记录 BKO-VW-008。
- 对原子包 SHA-256 和原 AppDoc 镜像 ID 完整核对后，使用目标 Docker load 导入，恢复原标签。未改原包/缓存/AppSpec、未直接 docker run、未重启系统。16:28:47 后 node-daemon 自动创建 Vaultwarden，最终 running/healthy；其他两个原有应用保持运行。自动首装本身仍待平台修复。
- DOMAIN、8080、关闭注册、真实持久数据 bind mount 均生效；另有上游 /data 匿名卷，记录 BKO-VW-006 的 Zone 观察，没有删除卷或测试真实数据重建。
- 四条路径的机器结果保存到 evidence/：容器直连、节点网关、固定配置 SN IPv4、默认公网。初次 WS 探针用显式 Host :443 得到 403；对照证明无端口的 Host 可以 101，query token 不是原因。修正探针默认端口格式后，四条路径的 Web/API/401/WebSocket/SignalR 均通过。显式端口拒绝独立记录 BKO-VW-009，初次报告保留。
- Apple association 容器 200、三条网关入口 404，完成 BKO-VW-002 的现场复现。没有手工修改网关规则。
- 仍未创建试用账号，注册关闭。官方客户端、附件、长连接重连、备份恢复和独立蜂窝网络尚未验证。后续 CLI 应使用 status 回读，不重复 install。

## 2026-12-26：多设备前端与 OOD 产品设计讨论

用户要求已发现的平台问题先保留，后续再确认，转向讨论利用 Zone/OOD 的前后端与 Bitwarden 客户端形态。新增 docs/product-architecture.md，明确属于讨论建议，未转为实施授权。核对官方客户端仓库与授权、2026-10 商店发行调整、自托管配置、离线缓存行为，结合 BuckyOS iframe 实现整理阶段路线。只读检查实验前端响应头，确认当前 SAMEORIGIN/CSP 不允许跨域 Desktop 嵌入；未改变策略、注册开关、包或运行服务。现有平台问题记录保留。


## 2026-12-26：平台 issue 分流与草稿

按用户要求汇总问题和建议，复核当前源码与已有脱敏报告，并在线查询 BuckyOS、cyfs-gateway、Cookbook 的相关 issue/PR。建议首批 3 个 Bug（OCI 装载、well-known 路由、Host 默认端口）及 1 个容器实例配置议题；native 托管和入口认证说明分别补充已有 #769/#806。#858 的启动检查已有修复，本次没有 UI 回归证据，不重复提单；私有 SQLite 恢复不等同 #912/#879 的托管 RDB 问题。匿名卷与备份恢复继续补测，iframe 保留为应用适配项。

新增 docs/issue-triage.md，包含复现、影响、源码定位、验收和评论草稿；同步 README 与平台问题表的当前状态。Cookbook 已有补丁仍作为单独 PR 候选。本轮未创建 issue、评论、PR 或 Git 提交，没有重跑节点实验、改变部署或平台源码。


## 2026-12-26：提交平台 issue 与 Cookbook 源目录修复

用户明确授权创建 4 个 issue、向 #769/#806 补充证据，并要求 Cookbook 在原源目录直接修改提交，其余继续待验证。

- 已创建 [#955](https://github.com/buckyos/buckyos/issues/955) OCI 镜像装载、[#956](https://github.com/buckyos/buckyos/issues/956) well-known 路由、[#957](https://github.com/buckyos/buckyos/issues/957) Host 默认端口、[#958](https://github.com/buckyos/buckyos/issues/958) 容器实例配置；逐条回读标题和正文完全一致。
- 已向 [#769](https://github.com/buckyos/buckyos/issues/769#issuecomment-8091582142) 和 [#806](https://github.com/buckyos/buckyos/issues/806#issuecomment-8091583516) 补充脱敏现场证据，逐条回读一致。#769 补充沿用维护者关于受信任 native 服务的讨论边界。
- GitHub 连接器创建返回明确的 403 Resource not accessible by integration；改用本机已有 GitHub CLI 成功提交，没有重复创建。
- Cookbook 原源目录 main 起初干净，fetch 确认与 origin/main 一致，rebase 无变化。应用现有四文件补丁，Node.js 24.12.0 下 `node --test tests/*.test.mjs` 全部 154 项通过，差异检查通过。
- 源目录提交 `b6015c1009c963fe566f57b4f5335d138b15d01d`（Explain owner password rejection in PIKG delivery）；工作区干净，领先 origin/main 1 个提交。没有推送或创建 PR。
- 更新问题清单、提交记录及 README，机器回执在 evidence/20261226-issue-submissions.json。没有修改平台源码、部署或节点运行状态，也没有重跑真实账号或客户端实验。

## 2026-12-26：Web Vault、虚构数据、恢复与应用故障恢复

用户授权两台设备的登录、保存、同步、自动填充、备份恢复，第二台设备选择另一台电脑的扩展；随后确认网页端也可承担多设备测试。当前继续使用原实验 OOD，没有迁往讨论中举例的另一个 Zone。

- 用官方邀请和 Web Vault 流程创建唯一专用测试账号，始终保持注册关闭；临时管理配置已删除。凭据保存在 private/，不使用 BuckyOS owner 密码代替密码库主密码。
- 公网 HTTPS Web Vault 的新建、退出后重新登录、读取字段、上传/下载附件通过；客户端为 Chromium 147。测试页仅含虚构字段，无登录接口，临时放在实验容器中。
- SQLite Online Backup API 加附件与应用签名文件形成有效备份，integrity_check=ok，三个持久文件跨主机摘要一致；独立恢复副本用全新浏览器登录，条目与附件内容一致。初次旁文件清单错误和 HTTP 回环地址被拒绝均作为测试工具问题记录，修正后通过；未修改应用加解密或认证流程。
- 11:45 UTC 停止唯一实验容器，约 5.26 秒自动重建；镜像、数据 bind 不变，其他两应用 ID/启动时间不变。再次退出、登录、读字段和下载附件通过。旧空匿名卷遗留已取证并定点清理，BKO-VW-006 升级为 Zone 复现。
- 本地恢复容器、匿名卷、临时 HTTPS 与恢复浏览器已清理，保留私有备份/数据/回执。原 OOD 服务继续运行，重建后恢复了临时自动填充页。
- 第二台真实设备、扩展自动填充、手机、蜂窝网络、SN 业务会话关联和长连接重连仍待验证。未把同一开发机上的恢复浏览器冒充第二台设备。
- 新增 docs/product-validation.md、evidence/20261226-product-validation.json、限定合成账号的 capture-lab-backup.py 与静态 fixtures；同步 README、验证计划、设计状态和平台跟踪。实际操作与合成 WAL 备份检查通过。未修改 BuckyOS 源码、协议、共享类型、运行依赖或平台存储结构，未运行平台 Cargo/build/DV；没有新增 GitHub issue、提交或推送。

- 收尾检查：11 个变更文件的 Python 语法、JSON、文档本地链接、尾部空白和凭据/私有地址检查通过，private/runtime 仍被忽略；公网 /alive=200、未认证 /api/sync=401、/admin=404，临时测试页 200。

## 2026-12-26：确认跨网络的真实双设备网页同步

用户完成第二台电脑 Web Vault 登录与备注修改，并明确该电脑位于其他网络、通过公网访问；扩展自动填充与 BuckyOS Desktop 内嵌延后。

- 本轮没有修改条目。原第一端在手动刷新前即显示 DEVICE-B-CONFIRMED-20261226，A 标记、原用户名和附件仍在；刷新并正常解锁后再读一致。OOD 数据库更新时间 11:53:33.921051434 UTC 与页面 19:53:33 对应，用户/条目/附件各 1。双向同步由第一端创建、第二端用户读取编辑、第一端实测回读构成。
- 第二端操作与外网位置以用户确认记录；第二端浏览器版本未知。看到自动显示更新，但未测延迟或关联具体 WebSocket；公网成功仍不证明本次会话通过 SN。
- 11:57:27 UTC 创建并复制新的在线备份，完整性和三个文件摘要通过，包含该条目最新更新时间。保留旧的已恢复验证快照；本轮没有重复浏览器恢复、重启服务、修改网关或发布新 issue。
- 回查 GitHub #955–#958 均 open。新增脱敏双端报告和下一阶段安排，更新阶段验收与产品状态；优先 SN 业务路径/断连恢复，再推进日常备份和可重复安装。扩展、桌面内嵌、手机 native 与跨 OOD 迁移保留后续项。

- 本轮收尾检查：9 个变更文件的 JSON、本地文档链接、尾部空白、私有凭据/地址检查及双端报告一致性均通过。平台源码保持原状态，未运行无关的 Cargo、构建或 DV。


## 2026-12-26：SN 认证业务、30 秒客户端断连与自动补同步

用户授权继续在原实验 OOD、虚构数据上验证实际 SN 路径、断连恢复和附件，并记录平台建议。未升级或重启节点/应用，未改网关规则。

- 专用 Chromium 固定原应用域名到配置 relay_sn 的 IPv4，正常校验 TLS；全部 HTTP 远端地址一致。官方 Web Vault 登录、认证 sync、附件上传下载及 WebSocket 101 通过。唯一缺失路径的预期 404 在浏览器和 OOD 日志匹配，OOD gateway 的 SN RTCP socket 同时存在。未获取 SN 服务端日志或逐 stream 统一关联 ID。
- 同机两个独立浏览器资料承担故障实验，不替代之前用户的真实外网双电脑结果。仅断开专用浏览器的 TCP 路径约 30.386 秒，HTTP 失败且原 WS 关闭，对照端保存备注。恢复后 167.865 秒 WS 101、168.155 秒补偿 sync 200；原页面无刷新/手动同步读到遗漏修改。重连后的两个方向更新均通过，WS 继续约 375 秒无意外关闭。
- 90 秒初步观察超时并非平台故障：现场实际 Web Vault 源码随机等待 2～5 分钟，重连成功后主动补同步。原超时报告保留，继续被动观察确认恢复。CDP offline 未切断已有 WS、首次保存提示断言错误及附件删除关闭窗口均作为工具修正记录，不冒充产品失败。
- 165 字节原附件与 111 字节新附件经 SN 上传/下载，断连前后明文摘要一致。随后通过官方 UI 仅删除新附件，保留原条目、A/B 与 SN 标记及原附件。数据库 quick_check=ok；12:35:09 UTC 新在线快照 integrity_check=ok，三个持久文件传输摘要一致，未重复新快照的浏览器恢复。
- 原应用容器 ID 不变、healthy，三个应用启动时间均早于实验。SN 与 OOD 直连的 alive=200、未认证 sync=401、admin=404；注册关闭。专用 SN 浏览器、观察器、CONNECT 故障代理均停止，临时端口关闭，工具副本和原始证据留在忽略目录。
- 新增 BKO-VW-010 路径/会话诊断建议，尚非新确认的转发 Bug；转发头/限流继续待测。客户端的分钟级重试等待单独记录。SN 到 OOD 隧道重拨、较长离线、多次失败、长时稳定性、大附件、扩展与手机仍未覆盖。
- 新增 docs/sn-reconnect-validation.md 与 evidence/20261226-sn-business-reconnect.json，更新 README、验证计划、产品结果、平台问题和后续安排。未修改平台源码、协议、共享类型、持久格式或运行依赖；未运行不相关的 Cargo/build/DV，没有新建 GitHub issue、提交或推送。

- 收尾验证：8 个交付文件的 JSON、本地文档链接、尾部空白、敏感凭据/目标信息扫描和报告一致性通过，private 资料仍被 Git 忽略；BuckyOS 工作区仅保留原有两项未跟踪构建产物。

## 2026-12-26：隔离 RTCP 短断连与六分钟离线

隔离的同版本 RTCP 两端通过 30 秒和 6 分钟断连后的自动重建；六分钟轮恢复链路后约 22.2 秒 HTTPS 可用。但当前 Web Vault 第一次重连超时后没有继续重试，平台恢复后再观察 351.531 秒仍未补同步；手动刷新后数据、双向更新和原附件正常。真实公网 SN 共享隧道未中断。详见 [RTCP 隔离实验](rtcp-recovery-validation.md)。

- 两个临时 gateway 使用正式进程同一二进制，实际进程 SHA-256 一致；独立网络空间、测试身份/ZoneLocker、默认认证策略，控制与数据连接统一经过故障代理。未修改正式路由、网卡或共享 SN 隧道。
- 短轮关闭 4 条连接；长轮关闭 3 条，12 次探测失败、4 轮失活判定后仍持续重试，自动恢复。98 组离线对照中实验入口全失败、正式应用全 200；三个正式应用未重启。
- 长轮原页面无操作观察结束后，明确记录手动刷新；遗漏标记恢复，后续双向更新及原附件摘要通过。准备阶段身份拒绝、登录/引导选择器错误及资源路径 404 单独留档，不计为平台失败。
- 新在线快照完整性和跨主机文件摘要通过；原数据、旧快照保留。临时浏览器/代理/隧道/网关进程和端口已清理。没有新增依赖、改变平台源码/协议/持久格式，未运行无关 Cargo/build/DV，没有新 issue、提交或推送。
- 更新机器报告、实验记录、平台/客户端问题与后续安排；BKO-VW-010 继续作为平台诊断与隔离演练建议，VW-CLIENT-001 单独归属应用客户端。

- 收尾验证：9 个交付文件的 JSON、本地链接、占位符/尾部空白、凭据与目标信息扫描、报告一致性检查通过；private 原始证据和浏览器资料仍被 Git 忽略。BuckyOS 工作区保留原有两项未跟踪构建产物。

## 2026-12-26：VW-CLIENT-001 修复与 0.1.1 正式升级

- 从真实 Web Vault source map 和当前 Bitwarden main 确认重试订阅未清理；两行源码补丁恢复失败后的继续调度，保留 2～5 分钟随机间隔。固定镜像的编译产物适配以完整输入/输出摘要和唯一匹配点校验，更新脚本 URL；后续优先走正常上游源码构建。
- 13 项源码/编译脚本回归通过，新镜像容器冒烟及 PIKG doctor/build/pack/info、目标离线验包通过。未安装新依赖；原版本包/镜像保留，打包脚本拒绝覆盖既有包。
- 六分钟隔离 RTCP 离线 360.014 秒，平台隧道 22.316 秒、HTTPS 24.173 秒后恢复；网页第一次重连超时，245.267 秒后自行再次连接，网络恢复至自动补同步 163.054 秒。全程无刷新/手动同步，原标记、后续双向更新及附件一致。90 组离线对照正式应用均 200，12 次失败探测、4 轮失活判定后仍自动恢复。
- 回归先用可撤销静态文件补丁；新在线备份及三份持久文件摘要通过后，用户通过目标终端 owner 认证正式升级 0.1.1。15:04:22 UTC 新容器创建，最终 healthy，镜像与回归文件字节一致，持久修复已生效。仍保留 BKO-VW-008 人工预载绕行记录，不把升级通过当作冷安装修复。
- 全新浏览器经固定公网 SN 新登录，认证 sync、WS101、原条目/五个标记、原附件通过。数据 quick_check=ok、用户/条目/附件各 1，无新管理令牌，注册关闭。其他两应用和正式网关未重启。备份未重复浏览器恢复；回滚、卸载、小时级离线等保持待测。
- 独立 gateway、网络空间、故障代理、桥接、专用浏览器和端口均清理，原资料保留 private。更新平台跟踪、计划、打包/交付文档和机器报告；没有改平台源码、协议、持久格式或共享类型，未运行无关 Cargo/build/DV，没有新增 GitHub issue/PR、提交或推送。

## 2026-12-26：上游反馈与首次仓库发布

用户明确授权将 VW-CLIENT-001 的证据和最小补丁反馈到 Vaultwarden，并提交、推送本实验仓库。

- 在线核对 Vaultwarden / Web Vault README、英文 issue 模板和最新版本 1.38.0 / v2026.11.5；检索 open/closed issues 与公开 discussions，未找到相同问题。当前 Bitwarden main 的目标源码 blob 仍为 033e2b61d156942e621fc35540945220109656b9。
- 提交并回读 [Vaultwarden #8154](https://github.com/dani-garcia/vaultwarden/issues/8154)，正文与本地草稿一致。连接器缺少外部仓库 issue 写权限，改用已登录的同一 GitHub 用户执行；没有修改账号权限。未开启目标服务的管理后台，报告明确使用手工核验的脱敏环境摘要，未伪造 Support String。
- 本轮重跑真实 TypeScript / 编译脚本的 13 项回归全部通过；检查所有公开 JSON、脚本语法、相对链接和敏感目标信息。节点六分钟故障、正式升级及公网回归沿用上一轮已完成的证据，本轮没有再次中断链路或修改节点。
- 远端仓库为空，按默认 main 初始化发布全部实验源码、模板、测试、脱敏证据和平台跟踪；原失败报告保留为历史基线。private/runtime、凭据、备份、浏览器资料与目标专用包保持忽略。未推送 Cookbook 仓库、发布容器镜像或新建平台 issue。

- 首次代码提交 `59cfc157efffb283b4f5bda5ad7706ab92286fdc` 已推送 main，远端回读为相同提交，62 个公开文件且不含 private/runtime/包目录。随后维护者将 #8154 转为 Discussion #8155，回复客户端问题不属于 Vaultwarden 服务端维护范围。已在讨论下补充不可变提交中的补丁、测试和证据链接；没有另开重复 issue，也没有把关闭状态当成上游修复或采纳。此条跟进单独提交并推送。

## 2026-12-27：Linux native PIKG 能力核对与最小方案

- 用户选择 Linux OOD 优先、Windows 延后，保留容器，后续使用同一授权 OOD 和虚构数据隔离验收。源码 a99e27235、运行分发 a8b04f04、CLI/SDK 0.7.233 分开核对；只读 check.py 为 Activated / Running，原 Vaultwarden healthy，三个应用容器 ID/启动时间未变。
- 确认现有 amd64_linux_app 子包与 path/tar.gz 打包能力；从开发机已缓存 0.1.1 镜像只读提取官方 ELF 和修复网页，用合成 DID 生成 0.0.1 探针，doctor healthy/build/pack/info 通过。包 145909083 字节、SHA-256 68854725dc7eb5651ce7fdf6a31f511c826a5f189f5fc64c42a9db86cf63b2fd；ELF 摘要与现场一致、0755，网页修复保留。仅离线封装，不是可部署包。
- 第一次 doctor 从其他工程 cwd 调用触发工具 payload 读路径限制，正确 cwd 后通过。Cookbook check 的 Node execFile 调用 CLI launcher 出现退出 0 但 stdout/stderr 为空；直接执行与 Python 调用输出有效 JSON。原始观察保留，未定性为 native 包缺陷，未修改 SDK/Cookbook。
- 实际宿主机解析原 ELF 缺 MariaDB/PostgreSQL 两项动态库；未安装系统库、未跑宿主机服务。目标 node-daemon 是 root，通用 NativeProcess spawn 无降权；现有实验应用数据目录 0777，不能以专用 UID 宣称完整隔离。未改现有权限。
- 新增 Linux native 方案与脱敏机器报告、封装探针元数据；更新 BKO-VW-001、阶段计划、后续安排和项目说明。方案复用进程管理、现有 App 端点与 gateway/SN，分清入口/调度、执行身份/隔离和应用依赖三个变更面；204 前先过独立环境回归，不直接替换共享 daemon。
- 本轮没有新增依赖、平台代码/协议/落盘结构变化、目标安装提交或基础服务重启；没有新建/评论 issue，没有提交/推送。平台 Cargo/build/DV 与 native 端到端尚未执行，容器阶段的通过不外推到 native。

- 收尾验证：11 个交付文件的 JSON、相对链接、尾部空白和目标/凭据字符串检查通过；归档内 305 个普通文件逐个与输入摘要一致，其中 Web Vault 为 304 个文件（389 个条目含目录）。二进制执行位与修复脚本摘要一致。原始材料和封装探针包仅保留 private，不纳入公开提交。


## 2026-12-27 Linux native 最小实现与本地隔离

按授权仅操作本地源码和临时虚构数据，不连接或改动 204。完成 AppDoc/能力准入、节点非 root 绑定、scheduler 放置和 AppLoader/NativeProcess 接入，复用 libc/Linux 隔离机制，无新增依赖或服务；同步中文 SDK 指南及内置运维/开发/发布手册。

实际降权进程与真实 Vaultwarden 测试通过；普通加载器和 SDK 包流程回归见机器报告。发现并修复 CLI 能力字段透传、Tokio 匿名 stream pair 兼容；NFS 类型标注与旧锁依赖作为构建前置事项单独记录。保留版本 0.0.2 的本地包和脱敏结果，代码未提交/推送、未部署。

结论、复现边界和平台后续项见 [完整报告](linux-native-local-validation.md)。下一步为独立 Zone 的正式安装和生命周期验收；容器与 native 公网结果继续分开。

## 2026-12-27：独立 Zone 的 native 正式安装与生命周期

- 仅本地 mount/net/PID/UTS 隔离 Zone，无外网出口和 Docker socket；标准 provision 生成虚构 owner/节点身份。204、容器与外部 issue 均未操作。
- 标准构建入口先因缺 musl C/C++ 工具链失败，改用已有 GNU 工具链构建 10 个相关正式服务和 SDK/CLI，另构建配套 gateway。不是完整发行包或全服务 DV，未运行全量 Cargo 测试，没有新增依赖声明。
- 标准 CLI/SDK 网关认证、PIKG staging/验包/Repo/scheduler/node-daemon 冷安装、启停、包升级和显式 rollback 通过。1 用户，升级后由 1 条增加到 2 条的 API 合成数据在回滚后仍在；SQLite/私有文件摘要通过。HTTP/401/WebSocket/修复 JS 和真实 UID/NNP/seccomp 检查通过。
- 故障 0.0.4 启动即 exit 42，任务却为 Succeeded，last_successful 指向故障包，实际 NOT_READY、网关 500，记录 BKO-VW-011。标准 rollback 最终恢复 0.0.2；旧失败退避延续到新部署，任务完成后 33.505 秒才启动健康进程，记录 BKO-VW-012。PID/start_time=0 和旧日志尾部混入失败记录为 BKO-VW-013。未改平台 Rust 成功语义，先保留精确复现与最小改进方案。
- DOMAIN 仍通过停机写 Vaultwarden config.json 人工设置，注册仅为隔离夹具临时开启，生命周期验收前已关闭。API 夹具不是 Web Vault 解密或附件验收。准备阶段模板语法/注册请求字段修正不计平台故障。
- 最终平台 stop，保存升级前及最终停机副本后退出命名空间；宿主无 /opt/buckyos、容器清单仍为空。原始 rootfs、脚本、构建日志、包与合成凭据留 private/linux-native-zone-20261227。新增完整报告、脱敏 JSON，更新问题、验证计划和下一步；同步平台中文指南/内部说明及三份 skill references。未提交、推送或提单。

- 收尾核对：公开 JSON、文档相对链接、尾部空白、凭据模式扫描通过；说明增量补丁可逆检查通过；private 资料仍被 Git 忽略，归档中的最终 SQLite 与测试文件保持一致。完整 Cargo 测试和完整发布构建未执行，不把本轮标准模块构建/真实业务验证扩展为全系统验收。

## 2026-12-27：BKO-VW-011 修复与独立 Zone 回归

- 在现有 dirty native 实现上作最小平台修改：复用 aggregate_deployment、Scheduled、AppUpgradeSnapshot、spec CAS 和原恢复入口；非 RDB 运行安装等待当前部署健康，180 秒超时或明确启动失败后失败并恢复可用旧安装配置。模型/RDB 原语义保留，无新依赖或存储/协议字段。
- 首轮并发测试暴露大异步 future 的栈溢出，按已有 Box::pin 模式缩小调用栈后专项 28 项通过；scheduler 全包 139+22 项，Control Panel 安装相关 59 项通过。标准 SDK/CLI + scheduler/control_panel GNU 构建通过。未跑全 workspace / 完整发行构建。
- 新建全新本地隔离 Zone，标准 provision、SDK owner 认证、PIKG fetch/install、status/task get、启停、rollback；漏复制 NamedStore 官方配置和 CLI 参数语法在准备阶段补正，不计平台缺陷。复用上轮原字节包，未改 Vaultwarden 源码。
- 0.0.4 exit 42 任务为 Failed/ACTIVATION_FAILED，平台自动恢复 0.0.3、last_successful 保持旧健康部署；约 6 秒网关中断后恢复。原第 1 条与升级后第 2 条数据、SQLite 和私有文件摘要通过；显式回滚与再升级通过。额外仅对实验进程 SIGKILL，7.048 秒恢复，数据与 HTTP/WebSocket 再验通过。
- 最终标准 stop、保留前后停机副本、关闭命名空间并核对宿主无实验服务，Docker 清单未变。原始资料留 private/linux-native-readiness-20261227；新增脱敏报告/JSON/增量补丁，保留历史证据。同步中文平台文档与相关 cmd_skills。
- BKO-VW-012/013 未修，staging expired 警告在四次文件安装重现但任务结果/数据正确，保留待确认。204、容器、外部 issue 均未操作；未提交/推送。[完整报告](linux-native-readiness-fix.md)。


## 2026-12-27：按授权提交当前 native 批次

- BuckyOS 本地提交 `36732066e6b12e7f91f4a0204faf87650e397642`：Linux native 最小链路、隔离、标准生命周期及 BKO-VW-011 就绪/恢复，共 39 个文件；无关生成目录未加入。实验仓库将当前计划、包定义、历史补丁、脱敏证据和记录一并提交。未推送。
- 新 Rust 文件 rustfmt、Git 差异空白与新增内容凭据模式检查通过。服务目标 Clippy 通过，带已有 warning；all-target Clippy 因未改动的 `control_panel/src/download_mgr.rs` 三处测试 `unused_io_amount` 失败。全仓 fmt 报告 1,046 个本轮未改文件已有差异，未扩大修整范围。未重跑全 workspace 或完整发行构建。
- 本轮仅对新 native API 文件做四行格式调整，BKO-VW-011 证据记录的源文件摘要仍匹配；历史补丁和证据保持原样，当前源码以提交为准。提交核对日志保留 private/linux-native-commit-review-20261227。
- 按最新计划继续本地卸载 retain/delete：从上一轮停机快照复制独立试验环境，原快照保留；012/013 继续待后续统一反馈。204 与容器基线不动。


## 2026-12-27：native retain/delete 与重装验收

- 当前批次已按授权本地提交：平台 `36732066e`、实验 `9a513ee`，均未推送。本节及新增验收材料是提交后的后续工作，尚未提交。
- 复制上一轮停机 Zone 到新的 mount/net/PID/UTS 隔离环境，无外网路由/Docker socket；原快照保留。没有连接 204、调整容器或改运行实现。
- 标准 SDK 网关认证与 CLI：retain 卸载后旧数据保留，同包新 plan 重装为 READY，原账号两条 opaque 记录、HTTP/WebSocket 和文件摘要通过；另存停机副本后 delete，五类实例路径实际消失，同包重装为空库、新密钥，旧登录被拒绝。相邻目录哨兵及四份备份摘要不变。
- 最终再 delete 清空空实例，确认监督日志 15,150 字节/inode/摘要完全未变且回执未列出，记录 BKO-VW-014 候选；两个历史程序包目录残留 466,082,009 字节，GC/引用策略待核对。012/013 和 staging 告警保持，未外部提单。
- 测试准备纠正：空库旧登录返回 400、error 空字符串而非探针假定的 invalid_grant，调整断言并交叉检查数据库为空；关闭 root 命名空间需要 sudo，按精确 PID/脚本身份核验后执行。均非平台业务故障。
- 五个安装/卸载任务分别回读 Terminal/Succeeded，节点删除报告无 errors；最终无应用进程/数据库，关闭 namespace 后宿主无实验服务、无 /opt/buckyos，Docker 清单不变。归档 private/linux-native-uninstall-20261227，各 SQLite 备份 quick_check=ok，旧 1 条与当前 2 条快照均保留。
- 无依赖、协议或数据格式改动。更新中文平台 native 指南、内部说明、相关 skill references 和实验记录；未重复无变更的 Rust 全量测试/构建。下一步先确认 014 清理语义，再做 native 客户端/附件与备份恢复、动态库闭包。[完整报告](linux-native-uninstall-validation.md)。

- 收尾：7 个实验公开文件的 JSON/凭据模式检查、86 个本地链接和差异空白检查通过；四份归档共 25 个备份文件及 4 个运行二进制摘要一致。最初直接以 SQLite mode=ro 校验归档更新了一个 `db.sqlite3-shm` 辅助文件，已从摘要匹配的原副本恢复；随后改用临时副本校验 SQLite，并再次逐文件核验，数据库/密钥等原件未改变。


## 2026-12-27：BKO-VW-014 与 native 网页客户端/附件/恢复

- 明确 stdout/stderr 属于实例日志：retain 保留并报告当前/轮转日志，delete 停进程后精确删除，失败进入既有节点 errors。复用现有组件，AppLoader 增加 23 行，无新依赖/协议/落盘字段；单测覆盖 binary/Deno/Agent 及路径异常。
- loader 58 passed、2 个既有 ignored；node_daemon 定向标准构建和 all-target Clippy 通过。首次 loader 全组因默认 /opt 只读导致旧 exttool 用例失败，显式隔离 BUCKYOS_ROOT 后通过。没有跑全 workspace/完整发行构建。
- 本地隔离 Zone 标准 stop/start 触发真实 19,616,003 字节轮转，标准 retain 两日志摘要不变且回执列明；重装后 delete 两日志消失，邻居日志不变。014 本地修复完成，历史解包缓存 GC 保留；另记录 Control Panel 对节点 errors 当前仅写日志的源码观察，未作端到端故障验证。
- 使用真实 Web Vault 注册客户端密钥、A/B 独立浏览器解密与双向自动同步；200,704 字节附件经 UI 上传、下载，明文摘要一致。DOMAIN 和注册开关仍是人工私有配置。TLS 本地桥接到真实 gateway，未测平台证书/SN。
- 复用在线备份脚本，新增合成账号参数和显式 config 包含开关，6 项回归通过。原实例停机保留；独立 Zone 副本标准 delete/reinstall 证明空库和新密钥，停机导入 4 文件快照，再标准启动。全新第三浏览器新登录、最终备注和密码解密、附件原文摘要均通过。
- 最终源数据、恢复数据及快照业务表相同，临时副本 integrity_check=ok，两处 4 文件备份摘要不变；实际恢复配置/密钥/附件摘要一致。应用标准停机，namespace/浏览器关闭，宿主无实验服务且 Docker 清单不变。原始材料保留 private/linux-native-client-20261227 和 private/linux-native-client-restore-20261227。
- 测试夹具修正：Python 3.14 event loop、前台 Chromium 父进程、下载目录及 UI 显示密码；未改第三方业务源码，未将这些记为平台故障。同步中文平台文档、相关 skill references、实验报告/JSON/增量补丁和待办。
- 204 未连接、容器基线保留、没有外部 issue/评论；本轮未提交/推送。下一步为运行库/ABI 闭包，012/013、配置与资源/子进程边界继续记录。[完整报告](linux-native-client-recovery-validation.md)。

- 收尾检查：21 个公开文件、123 个相对链接、JSON/Python 语法、实际实验凭据与 Token 扫描、private 忽略规则、Git 差异空白及平台增量补丁反向适用检查通过。文档链接检查兼容既有尖括号路径；PEM 格式检测代码不当作私钥内容。

## 2026-12-27：提交 014 与客户端恢复批次

- 按用户授权提交平台 `91eab6aafc47bc3d38d311bb2619c3669e14c443`，9 个文件；源码摘要仍匹配已验证产物，新增 Rust 测试格式检查通过。实验仓库同时提交卸载/客户端/恢复报告、脱敏证据、增量补丁和备份脚本及 6 项测试。已有全仓格式差异未扩大处理，已通过的定向构建/Clippy 与回归证据保留。均未推送，204 尚未操作。
- 下一步核对实际包的运行库/ABI 闭包，修复跨部署退避与进程诊断后再按 Cookbook 准备 204 独立实例；保持容器基线和原数据。


## 2026-12-27：运行库、012/013 与 204 预检

- 按授权先提交上一批：BuckyOS `91eab6aaf`，实验 `cffa12c`，均未推送。
- 原镜像补齐 16 个私有库及许可证，新增 ELF/解释器/版本名检查与 5 个真实 ELF 测试。GLIBC 最低符号需求 2.39，官方服务端与网页来源保持。
- 复用 NativeProcess 和现有字段修复跨部署退避、PID/start_time、退出码及当前日志；标准升级、四次自然失败后的回滚（提前 30 秒启动）、exit 42 自动恢复通过。
- 新浏览器解密原条目，附件 200,704 字节摘要一致；前后在线备份业务行、密钥/配置/附件保持。标准 stop 后关闭本地 namespace，保留备份；宿主无实验 Zone/容器。
- 204 仅读取平台状态并在独立目录运行 ABI --version；glibc 2.43 满足要求，但设备报告无 host_native，运行组件仍缺配套支持。没有升级平台/安装 native App/重启容器。
- 同步中文 SDK/设计与 Agent 手册、平台跟踪和部署准备；本轮新改动未提交/推送，无新 issue。[完整报告](linux-native-runtime-recovery.md)。


## 2026-12-27：平台议题统一评审，调整后续顺序

- 用户明确平台 Bug/需求/建议应先提 issue，由负责人审核讨论与统一版本安排，应用再安装平台版本验收。此前本地实现仅作为原型留存，暂停直接更新实验分支到 204。
- 在线回读已有 #769/#806/#955–958，核对 #858/#919、#836/#593/#945 及相关 RDB/备份议题。#769 已有受信任系统服务方向意见；#858/#919 均保留安装完成的配置发布语义，不能把原型改变该语义称为无需审核的 Bug 修复。
- 建议首批新增 5 条草稿（主仓库 4、WebSDK 1），补充 #769/#958；014 合入原型生命周期/日志设计，未当作既有所有 native 的缺陷。其他待核实事项、应用侧 ABI 责任与第三方客户端问题分别保留。
- 保存 [统一分流](platform-issue-review.md)、7 份草稿和线上核对摘要。只改实验文档，没有平台源码改动、Cargo/DV、GitHub 写操作、commit/push 或 204 操作。

## 2026-12-27：提交 native 平台议题与实验补充

- 用户明确授权 5 条新 issue 及 #769/#958 两条补充；提交前再次检索同义议题并读取现有评论。
- 已创建 [#975](https://github.com/buckyos/buckyos/issues/975), [#976](https://github.com/buckyos/buckyos/issues/976), [#977](https://github.com/buckyos/buckyos/issues/977), [#978](https://github.com/buckyos/buckyos/issues/978), [WebSDK #30](https://github.com/buckyos/buckyos-websdk/issues/30)，并向 [#769](https://github.com/buckyos/buckyos/issues/769#issuecomment-8118365872)、[#958](https://github.com/buckyos/buckyos/issues/958#issuecomment-8118366207) 补充证据；5 条 issue 与 2 条评论均逐字回读一致。
- 使用已有标签，未指派负责人或设置里程碑；退避缺陷候选用 question，匿名卷实机缺陷用 bug。安装语义明确尊重 #858/#919；014 仅作为新增 Binary 原型的生命周期设计输入。
- GitHub issue 连接器返回 403、另一评论连接器返回认证失败，改用本机已登录 gh 提交，未调整权限或登录配置；之后使用读取连接器核对。
- 保存 7 份实际公开正文与机器回执，同步 README、平台发现、评审、分流、验证计划及下一步。平台 HEAD 和工作区 diff 摘要与操作前一致；代码与本地提交保留，本轮没有 commit/push、平台构建/DV、204 连接或部署。
- 下一步由负责人讨论设计、拆分实施及安排平台版本，实验应用再安装发布版验收；当前容器对照保持。
- 记录检查通过：git diff --check、回执 JSON、7 份公开正文摘要与隐私标识扫描、136 个本地文档链接；平台 HEAD 与 diff 摘要再次核对未变。

## 2026-12-27：实验记录发布与 iOS 准备核对

- 用户授权本轮 issue 记录和相关文档 commit/push；核对远端 main 后没有分叉，本地已有 `cffa12c` 将随文档提交发布。平台原型源码与提交保持原样；新运行脚本、打包改动和新平台补丁不纳入这次新增 commit。
- 只读检查既有实验 OOD：容器 0.1.1 healthy，启动时间未变；HTTPS 证书校验通过，alive/config 为 200，未认证 sync 为 401，Apple 关联路径仍为 404。容器内版本命令确认 Vaultwarden 1.38.0 / Web Vault 2026.11.5。没有部署、重启、账号写入或配置修改。
- 公开文档核对自托管客户端设置、iOS 自动填充和 Vaultwarden 手机推送，新增 iOS 接入步骤与虚构数据验收清单。现有实例可进入测试，iOS 本机、具体客户端版本及推送仍未验收；此次域名请求未重新确认 SN 路径。
- 同步提交状态与后续顺序；记录发布不代表平台方案获批。历史段落的“未提交/未推送”仅描述对应实验当时状态。
- 提交检查：28 个文件均为文档或脱敏 JSON；新增提交的相对链接可在 Git 索引中解析，7 份公开 issue/comment 正文摘要一致，diff --check 与 JSON 解析通过。旧研究笔记的 4 个同级仓库引用未改。平台 HEAD/diff 与本轮开始一致，未纳入提交的脚本、补丁和打包文件摘要不变；纯文档提交未重跑 Cargo/DV。

## 2026-12-27：iPhone 登录、双向同步与自动填充实测

- 用户确认 iPhone 登录并新增条目；独立 Chromium 的真实 Web Vault 新登录读到该条目（当前名 test1）。不修改其个人字段，公开记录不包含条目用户名或密码。
- 恢复原 `fixtures/autofill.html` 到唯一实验容器的临时 Web 目录，公网 HTTPS 回读 200、摘要一致，不重启容器。用户初次找不到自动填充，开启系统提供者后确认成功，记录 VW-IOS-001 为配置步骤。
- 在原虚构条目中追加 `WEB-TO-IOS-20261227-A`，保留全部历史备注。手机未自动看到，按官方设置 → 其他 → 立即同步后用户确认出现；双向同步按手动回读通过，自动更新/推送另记 VW-IOS-002 待验证。
- 上传 99 字节固定虚构附件，网页下载明文摘要一致。工具先把文件存到默认 Downloads，定位后通过核对，不记为平台问题。手机附件下载/回传由用户稍后继续，原附件与手机新条目保留。
- 前后在线快照分别为 1 用户/2 条目/1 附件与 1 用户/2 条目/2 附件，完整性及采集稳定性通过；新快照尚未独立恢复。原备份脚本的一条目限制仅在私有夹具调整，未改仓库实现。
- 原三个容器身份和启动时间不变，Vaultwarden healthy，SQLite quick_check=ok；平台 HEAD/diff 摘要与本轮开始一致。关闭本轮独立浏览器，保留页面与测试资料。没有 native 部署、平台变更、外部 issue/comment、commit/push。

## 2026-12-27：iPhone 附件完成与存储核对

- 用户确认文本附件在 iPhone 下载正常并上传测试图片。独立 Web Vault 新登录看到三个附件，通过正常 UI 下载图片并解密，JPEG 完整解码及打开查看通过，明文 5,268,001 字节、4032 × 3024。图片与私有元数据不进入公开材料；明文摘要进入脱敏回执。
- 双向附件操作通过；手机原图摘要未提供，且回传的是新图片，不能记为同一文件逐字节往返。手机自动更新仍待验收；本轮未证明具体 SN 路径，未填补未知的手机版本或网络信息。
- 最新 1 用户/2 条目/3 附件，旧两个附件及签名文件不变，SQLite quick_check=ok；原三个容器身份与启动时间不变。新增独立在线快照 integrity_check=ok、采集期间稳定，旧快照保留；本次新快照未做独立恢复。
- 实机挂载与服务进程 DATA_FOLDER 均指向 BuckyOS 用户应用兼容持久目录；原镜像 /data 匿名卷为空。源码核对默认路径、声明挂载与 RDB/对象桶边界，新增存储说明。目录映射无需修改 Vaultwarden 存储实现；跨节点复制、受管 schema 迁移和备份一致性不因此自动获得。
- 下载工具使用自身临时目录；定位实际下载后完成校验，未发现附件产品故障。更新 iOS 回执、计划、平台发现、产品设计与 README；本轮只改实验记录，未改平台源码或仓库备份脚本，不重启/部署/更改挂载，不新建 issue、不 commit/push。记录检查见本轮回执。

## 2026-12-27：发布 iOS 与存储实验记录

- 按用户授权，将本轮 iOS 登录、双向手动同步、Safari 自动填充、附件和存储核对的文档及脱敏 JSON 单独提交到实验仓库 main 并推送。前文“未提交/未推送”描述对应验收当时的状态。
- 原图片、凭据、实际挂载/部署细节留在 private/；本地 native 打包变更、运行库检查脚本和平台候选补丁保持原样，不纳入本次记录提交。平台原型与 OOD 均不变。
- 本轮为记录发布，核对 diff、JSON、文档链接及公开内容，不重新运行服务端实验或 Cargo/DV。后续把可复用做法整理到 Cookbook，保留本仓库的详细证据作为来源。

## 2026-12-27：独立 OOD 试用包分发预检

- 用户明确选择分享安装包给其他 Linux OOD，各自部署和保留数据；不是邀请使用原密码库。读取 Cookbook PIKG 交付 SKILL、工具参数及源码，上架与原生货架分享链路已有实现。
- 在原 OOD 只执行已核对脚本的离线 check，0.1.1 的 103,988,667 字节与既有摘要一致，包无作者签名；包内 AppDoc 确认固定 DOMAIN。没有申请管理登录或调用货架写入。
- 在线回读 #958（含现有一条补充）与 #955 均 open；源码仍不向容器注入 bash_envs。镜像关闭注册，旧实例人工初始化不能替代接收者空库流程。
- 新增分发条件、接收者验收与 Cookbook 命令模板，候选建议为新版本的 Linux x86_64 容器包。未修改现有包、运行配置、平台或 native 原型，未建包/部署/上架/创建分享，未 commit/push。

## 2026-12-27：跨 Zone 分发阻塞补充与首次账号初始化

- 按用户授权给 #958/#955 补充同包跨 Zone 自由安装的阻塞、正式版本边界与验收要求。连接器写评论返回 403 后使用本机 gh；两条评论逐字回读一致，正文和回执保存在 docs/issue-submissions/ 与 evidence/20261227-cross-zone-issue-comments.json。未新建 issue，不改变负责人或平台实现。
- 新增 scripts/initialize-first-account.py：使用上游邀请/注册/登录，在独立私有工作区以开发者 UID、只读根文件系统和回环 HTTPS 完成限时初始化；邮箱/镜像身份固定、并发互斥、超时可恢复、管理令牌临时生成并清理，首次登录后停止容器。主密码只在原版前端设置，未修改上游认证源码，也未把工具加入现有 PIKG。
- 首轮空 SMTP_HOST 引发上游邮件配置报错，补齐私有启动日志后确认原因；改为省略该选项并拒绝带邮件配置的测试镜像。此问题是应用测试工具配置，不作为平台 bug。
- 九项自动化测试全部通过（包含真实 Docker 超时恢复、SIGTERM 清理、SIGKILL 后独立超时）。独立 Chromium 验证未受邀账号拒绝、受邀注册和首次登录；随后普通实例 /admin 与 /admin/users=404、匿名 /api/sync=401，退出再输入主密码可新登录并看到空密码库。重复初始化数据库摘要不变，最终 1 用户/0 邀请/1 设备，SQLite quick_check=ok。
- 清理本轮全部容器、监听与浏览器，保留合成数据/凭据/诊断于忽略目录。平台 HEAD/diff 与六个 native 原型文件指纹不变。204 本轮未连接，原容器与包保留；没有正式平台首装、跨 Zone 同包验收、上架/分享、commit/push。
- 更新首次初始化说明、分发门槛、README、下一步、验证计划与平台发现；后续等待平台正式支持 owner 初始化和实例参数/镜像冷装，再做两个独立 Zone 的标准首装验收。当前工具是本地验证入口，不是平台安装器替代品。

## 2026-12-27：提交首次初始化与跨 Zone 验收材料

- 用户批准提交上一轮改动；仅纳入初始化工具、九项测试、分发预检、issue 评论回执和对应文档。源码摘要与已通过测试的记录一致，远端刷新后 HEAD 与 origin/main 相同，无需变基。native 打包、运行库检查脚本及平台补丁继续保留工作区。此项只做本地 commit，未推送、上架或部署。

## 2026-12-27：Desktop 拒绝内嵌的只读核对

- 上一批首次初始化与跨 Zone 材料已按用户授权提交为 4593af7，14 个文件；未推送。该提交不包含原有 native 打包与平台原型。
- 用户报告浏览器桌面应用窗口显示拒绝连接。只读 GET 现有应用公网首页/健康/配置返回 200、匿名同步 401；X-Frame-Options=SAMEORIGIN，CSP frame-ancestors 不含跨域 Desktop。未 SSH、登录密码库、改配置或重启，未取得用户浏览器现场轨迹，也未确认线上 Desktop 构建。
- 本地源码确认手机 mobile_browser_open/openSiteTab 与手动新标签页已有能力，电脑版普通 iframe 路径缺少相应声明和替代提示。回读 #863 已关闭及实现说明，#895 仍 open；按相关关键词查重后形成 BKO-VW-015 本地议题草稿。
- 建议平台先评审声明和提示契约，复用现有标准启动/认证路由；不依赖 iframe onError/load 自动准确归因，不删除应用 CSP。仅更新实验记录与草稿，未对外提单、未改平台实现。此诊断记录产生在 4593af7 之后，尚未提交。

## 2026-12-27：提交 BKO-VW-015 并发布实验记录

- 用户明确批准提交 issue、commit 并推送记录。提交前重新按“禁止 iframe”与 frame-ancestors 查重，未发现完全重复议题；回读 #863 为 closed、#895 为 open，使用仓库已有 enhancement/suggestion 标签。
- 创建 buckyos/buckyos#980，关联 #863/#895；GitHub 连接器回读标题、正文、标签完全一致。正式正文与摘要回执保存在 docs/issue-submissions/desktop-embedding-fallback.md 和 evidence/20261227-desktop-embedding-issue-submission.json。平台实现明确等待负责人审核及正式版本验收。
- 将本轮 iframe 只读证据、议题草稿/提交原文、回执和文档状态单独提交，连同上一批首次初始化提交 4593af7 推送至实验仓库 main。前文“未提交/未推送”保留为当时的操作记录，具体发布结果以本轮 Git 提交及远端回读为准。
- 本轮只验证文档链接、JSON、diff、公开材料与回读一致性；源码与九项已通过的初始化测试记录摘要一致，未重复运行 Docker/Cargo/DV。保留六个 native 原型文件和 BuckyOS HEAD/diff 指纹；没有连接、部署、重启或修改 204，也没有改平台实现。

## 2026-12-28：明确仓库许可与发行源码材料

- 按用户授权，自有代码采用 AGPL-3.0-only；增加完整 LICENSE、README 许可说明和 THIRD_PARTY_NOTICES.md。包含上游代码的客户端补丁/适配文件保留 GPLv3，WebSDK 补丁保留 Apache-2.0 及历史 MIT 通知，BuckyOS/Cookbook 补丁保留上游 AGPL。
- 从上游读取并保留 GPL/Apache 文本、Bitwarden 许可/商标说明与 WebSDK NOTICE，记录来源 Git blob；没有引入新的构建依赖，也没有修改各上游许可文本。
- 新增发行前对应源码清单，并接入分发预检：明确当前未完成容器依赖、Web Vault 完整源码、native 运行库源码/链接材料、包内许可装配和用户源码入口的验收。清单为人工要求，未宣称打包脚本已实现自动门禁。
- 本轮核对许可原文摘要、文件范围、Markdown 相对链接和差异；仅提交许可证及文档，未运行 Docker、Cargo 或 Zone DV。提交前刷新远端，main 与 origin/main 一致，无需变基；按授权提交并推送后回读远端。
- 原有六个 native 原型文件、BuckyOS HEAD/diff 保持原样。未重建或修改已交付包，未连接或改动 204，未部署、上架或新增平台 issue。后续先补发行源码材料，平台支持仍等待负责人审核及正式版本。
