# 204 独立 native 实例部署准备

> **后续顺序已调整**：先按 [平台统一评审](platform-issue-review.md)提交议题、负责人审核和平台版本发布，再执行此清单。不得将本地实验分支直接作为 204 平台更新方案。

2026-12-27。**ABI 满足当前包要求，平台运行构建尚不具备 native 准入。** 本轮只增加独立 ABI 检查目录；不改 204 平台文件、配置、身份、容器或业务数据。当前容器版仍是运行对照。

## 当前已确认

204 的 glibc 2.43 高于包要求 2.39，Landlock ABI 8；同一官方 ELF 加 16 个私有库的实际装载和立即符号绑定通过。标准 CLI 回读 `devices/ood1/info` 没有 `host_native`；node-daemon、scheduler、Control Panel 的现运行二进制不含本轮 native 契约，摘要保留在 [机器证据](../evidence/20261227-linux-native-runtime-recovery.json)。CLI 0.7.233 的版本号不能证明平台已更新。

现有 0.0.5/0.0.6/0.0.7 是合成 owner/DID 的本地包，后两者含故障入口。不能当作 204 交付物，也不能对现有容器 App 使用 native 升级。

## 负责人确认设计并发布后，按实际方案修订的参考顺序

以下步骤保留原型的验收需求，不将 `host_native`、执行类型或候选失败恢复方案视为平台已批准的接口；实际以负责人决定及发布说明为准。

1. 固定经审核并发布、可回退的平台产物与 SDK/CLI 配套版本，核对正式服务接入、准入及部署恢复机制和已纳入该版本的修复；先通过平台已有打包/升级流程校验。避免只替换 node-daemon 后把缺少其他组件误判为应用故障。
2. 对平台更新单独安排维护窗口。更新前盘点实际进程、容器、挂载和数据；保存可恢复的整套 Zone 状态及匹配平台产物，覆盖 etc/security/local/data/storage、system-config/授权数据和外置卷引用。只复制 node_identity 不足以回退。应用 SQLite 使用已验证的在线备份并核对附件清单，保留旧包。按更新器要求做一致性停机/迁移和回读，不覆盖在线库。
3. 更新后先验收原 Zone 登录、所有原容器/服务和数据，再按发布的正式能力契约回读运行节点；`host_native=1` 仅是原型中的候选表达。平台失败先恢复平台，不继续创建 native App。
4. 为 native 实验创建专用非 root OS 账号和唯一实例绑定。使用独立 App DID、目录、端口和域名，不用本地 namespace 内的 nobody，不引用原容器 SQLite/密钥，也不改原容器版本。当前平台无资源配额和完整孤儿收容，只运行受信任前台服务与虚构数据。
5. 以审计通过的 ELF、完整私有库、许可证及修复网页生成新的目标包，保留原始字节和摘要。使用分配端口、loopback 和现有 gateway/SN；DOMAIN 写独立实例配置。标准配置输入的缺口继续按 BKO-VW-004 记录。
6. 按 Cookbook `skills/buckyos-pikg-delivery/SKILL.md` 核对工具 help/schema，以目标 owner/DID 建私有配置。先 check 固定摘要，再在 204 终端用 `--auth password` 执行 plan/install，读 blockers、actor、用途和任务结果。密码只在目标终端隐藏输入，不改用设备身份安装。原 `ood-delivery.sh` / `ood-upgrade.sh` 绑定容器版，不复用为 native 写操作。
7. 首装后回读精确部署、PID/start_time/UID、ready 与业务探针；验证新账号、条目、附件、备份恢复和标准启停/故障恢复。分别验证节点 HTTPS 与强制 SN IPv4，保留路径关联证据；公网可打开本身不证明经过 SN。每轮确认容器对照和其他 App 未受影响。

平台维护窗口、整套回退产物和专用 native 包准备完成后，再生成目标机最短安装命令。当前没有待用户执行的 native 安装命令，也没有在 204 发起安装任务。
