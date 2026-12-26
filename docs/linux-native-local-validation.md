# Linux native 最小链路与本地隔离验证

日期：2026-12-27。仅本地开发机；本轮没有 SSH 到 204，没有升级/重启共享 Zone，也没有修改或探测原容器实例。源码基线 BuckyOS `a99e27235a4604507e87bcdb9cf94e9d27cdde4e` / 0.7.1，本轮改动尚未提交或部署。

## 已实现的链路

AppDoc 沿用 dapp、single、amd64_linux_app。显式同时声明 req_capbilities.host_native=1 和 runtime_caps.host_native=enabled；旧节点缺能力则安装检查不放行。节点设置 nodes/<node>/native_apps/settings 绑定独立非 root UID/GID，scheduler 复用 node affinity 固定单节点，AppLoader 复用现有 NativeProcess 的部署标识、PID/启动时间、就绪、退避、接管与停止。

包内 buckyos_native.json 只声明 schema_version=1、包内入口和 argv。运行身份由平台设置给出，包不能指定 root。降权、清空继承环境、关闭继承 FD、Landlock 文件/监听端口/信号范围与 seccomp 在 exec 前生效，失败即拒绝执行。无 BuckyOS App token 或节点凭据注入；应用数据目录 0700，父路径不得由普通用户修改。stdout/stderr 位于 supervisor 状态树，和应用可写日志目录分离。

没有新增服务、Cargo 依赖、Docker/SN/gateway 配置。NodeExecutionSpec 与 NativeProcessRecord 字段形状不变；新增节点策略是独立版本 1 key，已登记 Node Updater reader，缺失不生成默认授权，未知版本拒绝。

## 本地证据

- AppLoader 真正启动了 UID/GID 65534 的合成前台服务。其他应用的虚构目录设为 0777、文件设为 0666，仍无法读取、创建或截断；包内程序不可写，符号链接越界不可读；内部私有数据可写。没有继承测试环境变量或 App token。
- 错误监听端口、外部 UNIX socket、UNIX datagram pair 均拒绝；匿名 UNIX stream pair 可用。最初禁止所有 socketpair 导致 Vaultwarden 的 Tokio 信号初始化退出，现以真实服务回归确认针对性放行，未放宽外部 socket。
- 端口冲突拒绝启动；重新构造 loader 接管同一进程；撤销身份绑定后停止；虚构条目文件保留；进程被终止后进入退避，立即启动被拒绝。入口缺失/不可执行/包外符号链接、未知版本与 root 身份有反例。
- 原版 Vaultwarden 1.38.0 ELF 的 SHA-256 保持 493a8db74b01082baa7a8ce1f36294c7dd2af09e2eeb1b6d6388f4d54d3057b9；304 个 Web Vault 文件仍含 VW-CLIENT-001 修复。通过同一个 AppLoader 在临时空数据目录启动，首页及 /alive 可用，/api/config 标识 Vaultwarden，未登录 /api/sync 返回 401；SQLite integrity_check=ok，users=0，停止和重启正常。
- 本地包 0.0.2 完成 doctor/build/pack/info，146116118 字节，SHA-256 为 642b08e18455e37c80925eeb612805711065f4cf8cc0b17d827f6d1e0be45b12。仅合成 DID、未签名。补充 libmariadb.so.3 后本机可运行；不是面向所有 Linux 的完整依赖闭包。

实际进程测试使用生产 AppLoader/NativeProcess/隔离实现，但测试夹具替换包定位、节点策略读取和目录根。没有跑真实 owner install/submit、在线 package manager、整套 Zone 调度、升级回滚、卸载 retain/delete 或 SN。空库重启与备份文件完整性不能替代真实条目/附件的备份恢复验收。

## 配套 SDK 和编译基线

CLI/SDK main 基线 f973ef1af61a08f68c0f7e3481fe770e70af142c / 0.7.235。现有 AppDoc 字段 req_capbilities 曾被 app.json 入口拒绝；新增校验并透传，没有新协议字段。补丁在 patches/buckyos-websdk-native-capabilities.patch；47 个 PIKG 测试与 3 个共享向量测试通过。

编译发现既有 NFS ZIP 返回类型多写一个依赖不提供的泛型参数；移除这一参数作为构建前置修复，不改 ZIP 逻辑。本机旧 Cargo.lock 被 Git 忽略；刷新已有 OpenSSL 与 rustix 的兼容解析，rustix 连带解析到更新 libc，不改 Cargo.toml 或 Git 分支声明。完整版本和最终检查结果写入机器报告。

## 平台问题和下一步

继续挂在 BKO-VW-001 / #769；不新建 issue，也不把本地未提交代码写成已发布能力。

1. 在独立 Zone 验证正式 PIKG inspect/submit、owner 确认、节点能力上报、策略更新、状态回读与已有 gateway 路由。当前仅离线包和本地执行层分别通过。
2. native v1 不提供 cgroup CPU/内存/PID/磁盘配额；共享宿主网络并允许出站，TCP bind 只限端口、不强制地址。需要 app 使用 loopback，不能当作任意不可信代码的容器替代。
3. 入口必须前台 exec；已有进程组停止对脱离进程组的子进程、leader 崩溃后的孤儿仍缺严格收容验证。列为平台后续改进，不宣称整棵进程树已可靠回收。
4. 账户需管理员预建；换 UID/GID 不自动 chown 数据。未来需在能力、安全提示、实例配置与运维界面中明确这个生命周期，保持单写实例和数据归属。
5. 接续 BKO-VW-004 / #958：公开 DOMAIN 和应用私有配置如何在安装后设置；当前包只用 localhost，不作公网部署。接续 BKO-VW-005：升级失败、包/数据回滚与真实备份恢复均单独验收。
6. 完成独立环境验收后再安排 204：新 AppId、OS 账户、数据与端口，容器继续保留。native 的 SN、双端同步、附件和长离线恢复重新验证。

完整实现边界见 BuckyOS `sdk/zh_CN/app-native-linux.md`、`design/app_service/linux_native_app.md`。本轮结果和未验证项不会覆盖前一轮容器验收结果。

## 最终检查结果

五个受影响 Rust package 的测试目标编译通过。实际运行：api-native_app 4 项、api-app_doc 18 项、scheduler-app_lifecycle_tests 6 项、installer-app_install_planner 6 项、updater-native_app_policy_is_absent_or_valid_current_schema 1 项、node-native_binary 1 项、node-test_app_loader 57 项、process-regression 5 项、isolation 1 项、vaultwarden 1 项、sdk-pikg 47 项、sdk-shared-vectors 3 项。加载器普通回归中的两项 root 集成测试另行执行通过；未运行全 workspace 测试和完整 buckyos-build.py。两份配套补丁均通过反向应用检查，文档和路径差异检查通过。
