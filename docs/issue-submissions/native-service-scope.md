补充 2026-12-27 的 Linux Vaultwarden native 探索。先对齐负责人之前的意见：无容器后台可以按受信任系统服务管理，普通 App PIKG 直接执行二进制有不同安全边界。我们希望解决统一交付/升级/运维的问题，不预设必须增加 NativeBinary App 类型。

**实验已做到什么**：在独立 mount/net/PID/UTS Zone、虚构数据中，用候选平台代码接通标准 PIKG 安装、调度、非 root 前台进程、端口/网关、启停、升级和回滚。真实 Web Vault 双浏览器同步、附件、在线备份恢复通过；补齐 16 个非 glibc 库后，官方 ELF 保持未修改。共享 OOD 只做独立 ABI 检查，未安装 native 服务，原容器对照保留。

**这不代表既有平台能力**：原型在 AppLoader 新增 Binary 分支，涉及共享 NativeProcess、root supervisor 的 pre-exec、AppDoc 校验、节点绑定、scheduler、Control Panel、Node Updater reader 和 SDK。它仍无 cgroup 配额、完整网络隔离或脱离进程组后的严格收容，Windows 延后；这些选择尚未经平台设计审核。

希望首先确认：

1. 正式接入选“受信任系统服务”还是新增受限 App runtime？能否复用 PIKG 的分发/签名/版本管理，而由服务准入管理启动，避免每个应用自建安装器？如果现有服务命令已足够，需明确第三方开发者的推荐路径。
2. 谁授权运行账号、目录、端口和宿主能力？准入、安装 UI 和运行时复核如何表达信任与撤销？原型的 host_native、buckyos_native.json、native_apps/settings 都是候选，不是已冻结的协议。
3. 支持哪些平台/内核，是否要求资源预算、进程数限制与子进程收容？哪些隔离可复用 Node Executor、现有服务管理或其他既定机制？是否允许完全受信任模式，需要由平台明确。
4. 非 RDB 自管数据服务的配置、升级、备份/恢复和单写节点绑定由谁负责？代码回滚不能假定私有数据库可降级；阶段性固定单节点，不能宣传自动跨 OOD 迁移。
5. 哪些共享机制可先独立改进：跨部署退避、PID/start_time、退出原因、当前日志；哪些应等正式运行模型确定后再实现？日志 retain/delete 和包缓存生命周期也要由统一合同约束。

当前本地提交仅保留为可审阅原型，后续按审核决定拆分修改和版本发布；实验应用再安装平台版本做验收。希望由负责人明确方向、拆单和阶段目标后推进。

本轮拆分提交的议题（均等待平台审核）：

- [#975：非 RDB 部署验收、健康基线与失败恢复](https://github.com/buckyos/buckyos/issues/975)
- [#976：native 跨部署失败退避](https://github.com/buckyos/buckyos/issues/976)，缺陷候选，需在现有受支持运行方式复核。
- [#977：native 进程身份、退出原因和当前日志](https://github.com/buckyos/buckyos/issues/977)，共享 reaper 与日志生命周期需单独审核。
- [#978：容器重建后匿名卷归属](https://github.com/buckyos/buckyos/issues/978)，已有正式安装实例证据，可独立处理。
- [buckyos-websdk#30：PIKG 目标能力声明](https://github.com/buckyos/buckyos-websdk/issues/30)，不预设批准 host_native。

实例配置与公开地址的 native 用例同时补入 [#958](https://github.com/buckyos/buckyos/issues/958)。平台原型保留；共享 OOD 保持现有容器版，等设计审核和平台版本更新后再验收。
