# 待提交草稿 C

目标：`buckyos/buckyos`；缺陷及诊断能力补齐，建议 P2。标题：**[node-daemon] 完善 native 进程诊断：部署关联、进程身份、退出原因与本次日志**。

## 已观察事实

实验前基线 `a99e27235` 的 `AppRunItem::report_state` 将 pid/start_time 固定写 0；NativeProcess 已保存进程身份，但退出错误只使用日志尾部。当前输出跨尝试追加，达到阈值才在下次启动轮转。

在本地新增 NativeBinary 的独立 Zone 中：实际进程存在但报告为 0；无输出 `exit 42` 的候选未直接报告退出码，尾部可能来自此前健康版本。既有 Deno/Agent 存在共享源码路径，但尚未在已发布运行环境中做相同实机复现。

候选补丁在本地核对了真实 PID/start_time，快速 exit 42、signal 9 和空输出；标准故障升级的回执含本次退出原因。它涉及共享 `service_pkg` reaper，须单独审核，不能仅按 Vaultwarden 专用适配处理。

## 希望统一的诊断合同

- 状态中的部署、PID/启动时间、退出原因和日志片段指向同一执行尝试；缺失或已失效时明确表达，不复用旧进程状态。
- 捕获已登记 child 的退出码/信号，不能调用广泛 wait 抢其他 Child 的状态；保持 [#593](https://github.com/buckyos/buckyos/issues/593) 的 PID/进程组校验。补快速退出、PID 复用、接管、停止和并发子进程回归。
- 明确 supervisor 重启/缓存淘汰后的证据边界；候选内存 256 条缓存只是实现选项，不能声称永久保留退出历史。
- 本次无输出就报告无输出；使用尝试标识、文件偏移或轮转均可，保留窗口、容量、权限与清理应整体考虑。
- [#945](https://github.com/buckyos/buckyos/issues/945#issuecomment-8076505871) 已有服务日志跨 PID 总量治理，优先评估复用；[ #836](https://github.com/buckyos/buckyos/issues/836) 的容器退出报告为相关参考。
- CLI/节点报告与上层诊断能看到稳定错误类别、部署和有界脱敏信息，不公开令牌、环境变量或日志中的业务秘密。

## 014 日志清理的特殊边界

本地 `delete` 后独立 supervisor 日志残留 15,150 字节且回执未列明，发生在我们新增的 NativeBinary 路径。原 Deno/Agent 的 `native.log` 位于已有实例日志目录，不能报告成现有三类 native 都漏删。

未来受信任服务的 stdout/stderr 应明确 retain/delete、审计保留、轮转归属和失败回执。每次启动轮转到 `.1` 只能保留上一次尝试，不能约束单次长期运行大小；这是待审取舍。此处作为 #769 生命周期设计输入，不单独冒充已发布版本的 014 Bug。

测试范围：NativeProcess 8 项、loader 58 项、Model 43 项及本地 Zone 回归通过；service_pkg 9 pass/6 fail/2 ignored，6 个失败为复制并改名宿主 multicall sleep 的既有夹具，独立复现已归档。关键 reaper 不抢其他 child 测试通过；Windows/macOS 和完整 workspace 未验证。

附件：[进程回归](../linux-native-runtime-recovery.md)、[日志残留](../linux-native-uninstall-validation.md)、`patches/buckyos-native-backoff-diagnostics.patch`（本地候选，未纳入本次文档提交）。
