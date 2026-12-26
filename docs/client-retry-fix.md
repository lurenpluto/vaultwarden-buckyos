# VW-CLIENT-001 修复、长离线回归与正式升级

日期：2026-12-26。结论：问题属于 Web Vault 客户端，已修复并通过六分钟隔离 RTCP 断线回归；实验 OOD 经 owner 正式升级到 0.1.1，持久修复及原数据保留均已验收。没有修改 BuckyOS 平台实现。

机器证据：[20261226-client-retry-fix.json](../evidence/20261226-client-retry-fix.json)。上一轮失败基线保留在 [RTCP 实验](rtcp-recovery-validation.md)，不将手动刷新对照改写成自动恢复成功。

## 根因与修复归属

已部署 Web Vault 2026.11.5 的 source map 中，`SignalRConnectionService` 用一个 Subscription 表示待执行的重连计时器。计时器触发后没有关闭或清空该订阅；`connection.start()` 失败再次调用调度函数时，被“已有未关闭计时器”的检查挡住，后续重连停止。

2026-12-26 从 [Bitwarden 当前 main 源码](https://github.com/bitwarden/clients/blob/main/libs/common/src/platform/server-notifications/internal/signalr-connection.service.ts)核对到相同逻辑，Git blob 为 `033e2b61d156942e621fc35540945220109656b9`。实际部署源码与编译脚本均可在回归中重现；这是已确认的原因，不再只是代码线索。不能据此断言所有发布版本的扩展、手机或桌面客户端都受影响。

[两行源码补丁](../patches/web-vault-signalr-retry.patch)在计时器回调开始时执行：

```typescript
reconnectSubscription?.unsubscribe();
reconnectSubscription = null;
```

这样本次连接失败后可以安排下一次重试。保留原有 2～5 分钟随机间隔、通知成功后的补偿同步及取消逻辑，没有增加自动刷新、修改登录认证、后端或协议。

| 责任层 | 本轮结论与后续能力 |
| --- | --- |
| 第三方 Web Vault | 必须修复重试状态清理；BuckyOS 上层入口无法替一个停止发请求的网页重建 WebSocket |
| BuckyOS RTCP/gateway | 本轮隧道已自行恢复，无需为此修改转发逻辑；提供连接归属、最近断开原因和恢复时间有助于区分平台与应用故障 |
| BuckyOS SDK / Desktop | 应用主动接入时可提供可观察的连接状态、在线/可见性唤醒与统一重试辅助；任意第三方网页不会自动获得这些行为 |

当前 Desktop 的 `src/frame/desktop/src/app/agent-browser/api/channel.ts::ScreenChannel` 已有重试计时器、在线/可见性唤醒及关闭清理，但服务于 Agent Browser 协议，不是可以无改动套到 Web Vault 上的通用代理。网关不能通过自动重放业务写请求、伪造在线或刷新 iframe 来正确补偿应用的同步状态；刷新还涉及未保存内容。BKO-VW-010 继续记录诊断与隔离夹具建议，本轮未确认新平台转发故障。

## 构建与交付

基础仍为 Vaultwarden 1.38.0、Web Vault 2026.11.5。维护独立源码补丁，同时在固定上游镜像构建时对对应编译回调应用等价修改；完整输入/输出摘要和唯一匹配点均校验，版本不匹配即构建失败。详细来源、约束与复跑命令见 [补丁说明](../patches/web-vault-signalr-retry.md)。这属于实验版本适配；后续应进入正常第三方前端源码构建或采用包含修复的上游版本，再移除编译产物适配。

修复脚本使用新的文件名并更新 index，避免新页面复用旧脚本 URL 的缓存。已经打开的旧网页需要正常重新加载一次以取得新版本；下面的长离线验收在加载修复版本后没有再刷新或手动同步。

- 新应用版本：0.1.1；镜像 `local/buckyos-vaultwarden:0.1.1-amd64`。
- 镜像 ID：`sha256:d605f1230e3f3ba9caf86ce0de0fbfa9e88309e042f899b667db4579bb4b4b08`。
- PIKG SHA-256：`ba47b5f9f5b0c4fbdb1be4bbcd9e7c4f17b1d4575d943a3be0d4e902d3e9b520`，103988667 字节。
- 原脚本 SHA-256：`f06ba17735159451eddf92c680caafb98e4e3061a6ac0b0b8a60d5372fa0a342`。
- 修复脚本 SHA-256：`3448c77e56e276fa3275302d1284ce43ca76aa6a1e24b757cd1311a92be9854a`。

原 0.1.0 包和镜像保留，未覆盖同版本内容。包仍为目标专用、未签名、未上架，未增加权限。PIKG doctor/build/pack/info、OOD 离线验包通过。沿用现有 BKO-VW-008 的人工预载镜像处理，本轮不能证明平台已修好冷安装。

## 回归结果

`bash scripts/test-web-vault-retry.sh`：13 项通过。测试从真实原镜像提取 TypeScript 和编译脚本，分别验证原逻辑停止重试、修复后连续四次失败仍继续、首次连接失败、重复关闭、等待中取消和连接中取消；另验脚本 URL 更新及未知输入拒绝。该层使用连接、计时器和 Observable/Subscription 替身；真实 RxJS/SignalR 行为由下面的浏览器验收覆盖。未引入 npm 包或新的运行依赖。

新镜像本地 [容器冒烟](../evidence/20261226T144907Z-0741a9-container-smoke.json)通过 Web/API、401、Apple association、WebSocket/SignalR、SQLite 和重建保留检查。容器及其匿名卷清理通过。

真实长离线仍使用原实验 OOD、唯一虚构账号和原附件。沿用上一轮的独立网络空间、同版本 gateway 二进制、合成身份和默认认证策略，只切断专用 RTCP 控制/数据流。正式共享 SN 隧道未中断；本轮不代表公网 SN 节点重启、切换或真实共享隧道故障。

以下时间为 UTC：

| 事件 | 时间 / 结果 |
| --- | --- |
| 切断独立 RTCP，原网页连接关闭 | 14:53:39.785 / 14:53:39.788 |
| 对照端保存离线期间的新备注 | 14:53:47.541，离线端仍显示旧内容 |
| 网页第一次自动重试 | 14:57:47.545 |
| 第一次重试握手超时 | 14:58:17.551，发生在网络恢复前 |
| 恢复 RTCP TCP 路径 | 14:59:39.799，离线共 360.014 秒 |
| 平台隧道重新登记 / HTTPS 200 | 15:00:02.115 / 15:00:03.972，分别耗时 22.316 / 24.173 秒 |
| 网页第二次自行重连 / 101 | 15:02:22.817 / 15:02:22.825 |
| 自动 `/api/sync` 200 / 页面出现遗漏修改 | 15:02:22.853 / 15:02:22.901 |

第一次重试失败后 245.267 秒再次尝试，符合未改动的 2～5 分钟策略。网络恢复至补同步为 163.054 秒；平台 HTTP 已恢复后又等待 138.881 秒。修复消除了永久停止重试，**没有承诺即时同步**。

恢复后两个方向的追加备注均自动可见；原 A/B 标记保留。原附件断线前、自动恢复后及正式升级后下载均为 165 字节、SHA-256 `7484de244165412b176e8172f06e61fa3a6e62045986ebbd092a9a5e7ea63e42`。未测试上传中断、大附件或断点续传。

平台离线期间累计 12 次探测失败、4 轮失活判定，仍自行恢复。90 组探针对照中隔离入口均失败、正式应用均为 200。故障回归期间三个正式应用容器与网关均未重启。

## 正式升级、数据与收尾

先用可撤销的静态文件替换验证修复，保留原文件；这一步不算已安装版本升级，也不具备重建持久性。通过回归后创建新的在线备份，integrity_check=ok，三份持久文件传回开发机后摘要一致，旧快照保留。

随后用户在目标终端完成 owner 认证，经 `ood-upgrade.sh upgrade` 正式升级。回执版本 0.1.1、状态 running、无 preflight blockers；BuckyOS 在 15:04:22 UTC 创建新容器，实际镜像、index 和修复脚本与回归版本一致，最终 healthy。临时容器文件替换已由正式镜像交付取代。

全新浏览器经固定配置 SN IPv4、正常 TLS 校验完成新登录、认证 sync 200、WebSocket 101，读取原条目和五个新旧标记并下载原附件。数据库仍为 1 用户、1 条目、1 附件、0 Send，quick_check=ok；数据路径保留，注册关闭，无管理令牌。其他两个应用 ID/启动时间和正式网关 PID/摘要不变。直连及公网 SN 的 alive=200、未认证 sync=401、admin=404。

隔离的两端 gateway、故障代理、桥接进程、专用浏览器与监听端口已清理。私有回执、浏览器资料、工具、日志和备份存于忽略的 `private/client-retry-fix-20261226/`。没有新增 GitHub issue/PR、提交或推送。未修改平台源码、协议、共享类型、持久格式或第三方依赖；未运行无关 BuckyOS Cargo/build/DV。

## 后续

1. 后续公开反馈已提交 [Vaultwarden #8154](https://github.com/dani-garcia/vaultwarden/issues/8154)，使用英文，包含复现时间线、两行源码补丁和回归边界；详见 [英文报告](upstream-vw-client-001.md)。维护者已将原 issue #8154 转为 [Discussion #8155](https://github.com/dani-garcia/vaultwarden/discussions/8155)，认为属于客户端而非 Vaultwarden 服务端维护范围；尚未确认采纳补丁。已在[跟进回复](https://github.com/dani-garcia/vaultwarden/discussions/8155#discussioncomment-20772710)补充固定提交的补丁、测试与证据链接。 后续向实际客户端源码维护方贡献另行推进；采用包含修复的上游版本后再移除固定版本编译产物适配。
2. 升级路径本轮通过；失败回滚、卸载保留、冷安装自动装载仍单独验收。新快照已校验，未重复完整浏览器恢复演练。
3. 小时级离线、休眠/切网、多轮抖动和独立公网测试 Zone 的 SN 故障继续待测。扩展自动填充、手机和 Desktop 内嵌仍按既定计划延后。
