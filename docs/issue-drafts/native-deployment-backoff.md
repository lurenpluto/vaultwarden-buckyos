# 待提交草稿 B

目标：`buckyos/buckyos`；缺陷候选，建议 P2。标题：**[node-daemon] native 失败退避按实例保存，版本切换或回滚可能继承旧部署等待**。

## 现象与证据边界

本地独立 Zone 的 native 原型连续失败后，显式回滚虽已提交旧配置，健康包仍等待故障包的 40 秒退避；原实验中任务完成 33.505 秒后才启动健康进程。该结果来自未发布 NativeBinary 原型，不是已发布 OOD 上的 Deno/Agent 实测。

实验前源码基线 `a99e27235` 的 `NativeProcess::failure_path/backoff/record_failure` 按实例保存计数和 next_attempt_at，没有失败所属部署；`AppLoader::start_native` 消费这个退避。该共享代码先于新 Binary 分支存在。建议在现有受支持的 native 运行方式复核后决定 Bug 标签与修复范围。

## 隔离复现与候选验证

准备健康包 A 和首次健康、之后静默退出的 B。标准升级 B，核对并只终止该实例 PID，等待真实调谐累计四次失败；在退避仍有 40 秒时标准 rollback A。采集任务、目标部署、进程启动时间、错误状态和网关恢复时间，不能只看任务成功。

候选补丁使失败与部署关联，同部署仍按原限速重试。相同实验中健康进程比旧退避截止时间提前 30 秒启动，没有修改 failure 文件或时钟来伪造窗口。

## 期望与需审核事项

- 新部署不无条件承担另一个部署的失败计数；同部署自动重试仍需有限退避，避免启动风暴。
- 明确显式重试、rollback 回到同一包但新代次、身份变化、平台重启后的计数政策，不以频繁切换配置无限规避限速。
- 失败和状态报告只归属于对应部署，旧失败不能污染新状态；兼顾既有 Deno/Agent，Model 的按需启动策略独立。
- 现有持久失败结构如何关联部署由负责人决定；候选复用 `DeploymentError.detail` 不应直接视作正式字段约定。若改落盘格式，遵循版本与 reader 规则。
- [#836](https://github.com/buckyos/buckyos/issues/836) 是容器 Worker 同类策略的参考，不将其重开为 native 复现；必要时统一公共策略。

附件：[原复现](../linux-native-zone-validation.md)、[回归与边界](../linux-native-runtime-recovery.md)、`patches/buckyos-native-backoff-diagnostics.patch`（本地候选，未纳入本次文档提交）。
