# Linux native 运行库、跨部署退避与进程诊断

2026-12-27。**运行库闭包已补齐，BKO-VW-012/013 已本地修复并完成标准生命周期回归。** 204 仅做只读平台核对和独立目录 ABI 装载检查，没有安装 native 服务、更新平台或重启容器。

上一批已按授权提交：BuckyOS `91eab6aaf`（日志 disposition），实验仓库 `cffa12c`（日志、客户端与备份恢复材料），均未推送。本轮新增修复和记录尚未提交。详见 [机器证据](../evidence/20261227-linux-native-runtime-recovery.json)、`patches/buckyos-native-backoff-diagnostics.patch`（本地候选，未纳入本次文档提交）和[204 准备清单](linux-native-ood-readiness.md)。

## 运行库与 ABI

沿用已核对镜像 `local/buckyos-vaultwarden:0.1.1-amd64` 中的 Vaultwarden 1.38.0 官方 ELF，SHA-256 仍为 `493a8db74b01082baa7a8ce1f36294c7dd2af09e2eeb1b6d6388f4d54d3057b9`，服务端源码未改。Web Vault 2026.11.5 继续包含原有 VW-CLIENT-001 补丁。

此前只随包携带 MariaDB 库、借用开发机 libpq 的产物不满足独立 OOD 部署要求。本轮从同一缓存镜像提取完整非 glibc 闭包，共 16 个库：

```text
libcom_err.so.2 libcrypto.so.3 libgcc_s.so.1 libgssapi_krb5.so.2
libk5crypto.so.3 libkeyutils.so.1 libkrb5.so.3 libkrb5support.so.0
liblber.so.2 libldap.so.2 libmariadb.so.3 libpq.so.5
libsasl2.so.2 libssl.so.3 libz.so.1 libzstd.so.1
```

- 本地审计脚本 `scripts/audit-native-runtime.py`（实现与测试保留本地，未纳入本次文档提交）检查 ELF64/x86_64、解释器、递归 DT_NEEDED、依赖库提供的版本名、隐藏 RPATH/RUNPATH；只允许 glibc 家族由宿主提供，其余缺失直接失败，不借用宿主其他库补齐包。
- ELF 解释器为 `/lib64/ld-linux-x86-64.so.2`；应用及私有库的最高 GLIBC 符号版本需求为 **2.39**。该门槛不是所有 Linux 发行版或 CPU 的兼容承诺。
- 包含 14 个对应 Debian 二进制包的 copyright、关联公共许可证及库清单。未覆盖宿主 glibc，未修改共享 ldconfig 或安装 apt 包；CA/解析配置仍使用平台允许读取的系统路径。
- 本机和 204 的 loader `--list`、`LD_BIND_NOW=1 --version` 均通过；实际受限 NativeProcess 的 `/proc/<pid>/maps` 确认 16 个库全部从标准 PIKG 解包目录装入。
- 204 为 Ubuntu 26.04.1、glibc 2.43、Landlock ABI 8；原本没有 libpq/libmariadb，全量私有库仍可正常装载。该检查只运行 `--version`，没有打开数据库或启动服务端口。版本命令未指定网页目录，输出的 Web-Vault version file missing 不代表运行中的网页缺失。

目前验证 SQLite 业务、客户端解密、附件和本地 TLS 网关。动态 dlopen 插件、外接 PostgreSQL/MySQL、SMTP、LDAP/Kerberos 认证等未使用功能不由 DT_NEEDED 检查自动覆盖。

## BKO-VW-012：退避限定到失败部署

复用 NativeProcess 既有部署标识，在现有 `DeploymentError.detail` 可选字符串中保存失败所属部署；不增加 NativeFailure 字段、不改变落盘 JSON 结构，也不修改公共 API。binary 部署身份包含 AppDoc、spec generation、native 契约及 UID/GID。相同部署继续累计 5～300 秒退避，其他部署不继承等待；未知所属部署的旧记录不能归给当前部署。模型原有退避入口保留。

故障包 0.0.6 第一次正常启动，随后启动静默 exit 42。先通过标准升级安装，再仅杀掉这个实例的已核对 PID，等待调谐自然累计四次失败；没有修改 failure 文件、时钟或系统配置伪造退避。四次失败后还剩 40 秒，通过标准 `app rollback` 回到 0.0.5。任务约 15.9 秒完成，新进程比原故障退避的截止时间**提前 30 秒启动**，HTTP/READY 恢复。

## BKO-VW-013：进程、退出状态与本次日志

- AppRunItem 使用现有 `pid` / `start_time` 字段，上报仍存活且部署匹配的进程；最终报告 PID 2708、start_time 1798362705 与实际记录一致。进程已退出时为 0。
- 复用 detached-child reaper，只 wait 原来已登记的 PID，按 PID+启动时间保存至多 256 条内存退出状态。快速退出可读 exit 42，信号终止可读 signal 9，不抢其他调用者的 child。supervisor 重启或缓存淘汰后明确返回 unavailable。
- 每次实际启动前轮转当前输出到 `.1`，只保留当前及上一次尝试；轮转失败使启动失败。本次静默失败为 `current attempt log: <empty>`，没有引用旧 Vaultwarden 输出。单次长运行文件大小仍未限制。
- binary 监督日志在 `local/app_native/logs/`；Deno/Agent 的 `native.log[.1]` 在实例日志目录。两者继续随 retain/delete 处理。SDK 中文稿及两份 Agent 手册已同步，旧 014 报告中的按大小触发实验保留为历史证据。

## 标准链路和业务回归

实验使用独立 mount/net/PID/UTS namespace、无外网路由或 Docker socket；从上轮已停机的恢复 Zone 复制，原副本和备份不覆盖。仍使用合成 DID/账号，正常包与故障夹具均不用于 204。

| 操作 | 结果 |
| --- | --- |
| 0.0.3 → 完整运行库包 0.0.5 | 标准文件安装升级，约 17.59 秒完成，READY=1 |
| 0.0.5 → 首次健康夹具 0.0.6 | 约 19.87 秒完成；随后自然累计四次失败 |
| 活跃退避期间 rollback 到 0.0.5 | 新进程提前 30 秒启动；匹配部署健康 |
| 安装立即 exit 42 的 0.0.7 | 约 16.8 秒明确 ACTIVATION_FAILED，自动恢复原 0.0.5；错误含退出码和空日志 |
| 全新浏览器登录恢复实例 | 真实客户端解密成功，三段原测试备注及虚构账号/密码核验通过 |
| 附件下载 | 200,704 字节；SHA-256 `e7396ad8d2700e607fc3c75f2d1fb4ba063db388b176f7ba1229a5257911c2eb` |
| 前后在线备份对比 | 1 用户/1 条目/1 附件/0 Send；SQLite integrity=ok；条目/附件/Send 行及附件/配置/密钥文件不变 |
| 结束 | 标准 stop，零 Vaultwarden 进程；关闭 namespace，数据和备份保留；宿主 `/opt/buckyos` 不存在，零运行容器 |

采用当前 CLI 的文件升级路径 `app install <pikg>`；fresh-install 计划不能直接当作已有 App 的升级计划。本轮一次 `--plan` 请求在创建任务前被 PLAN_NOT_APPLICABLE 拒绝，核对用途后走现有文件升级入口成功。该操作错误不记作平台缺陷。

## 验证与边界

审计脚本 5 项真实 ELF 测试通过，含传递依赖缺失、错误版本名、隐藏搜索路径和错误解释器反例。NativeProcess 8 项、AppLoader 58 项（2 ignored）、Model 43 项（4 ignored）通过。node-daemon all-target Clippy 和标准定向构建通过，保留已有 warning。运行回归后仅做 rustfmt 空白格式和文档更新，机器证据分别记录最终源码与实际测试二进制摘要。

service_pkg 组为 **9 passed / 6 failed / 2 ignored**：6 项既有夹具复制本机 multicall `/bin/sleep` 并改文件名，coreutils 因 argv[0] 不认识而退出；在不调用 BuckyOS 的独立复制实验中复现。关键的 reaper 不抢其他 child 测试通过；未把整个 service_pkg 组写成通过，也未扩大修改该夹具。完整 workspace、Windows 和其他发行版未跑。

012/013 的候选实现只在本地成立。历史包缓存 GC、staging 清理警告、卸载清理错误顶层呈现、实例配置输入、资源限制和孤儿进程收容继续记录。上述为实验时状态；后续已提交 #976/#977 等议题，见 [统一评审](platform-issue-review.md)。平台原型等待审核与版本发布，204 保留容器版；本次只发布报告和脱敏证据。
