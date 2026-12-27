# 待提交草稿 A

目标：`buckyos/buckyos`；设计讨论，建议 P1。标题：**[Discussion][Installer / Scheduler] 明确非 RDB App 的部署验收、健康基线与失败恢复**。

## 希望确认

配置发布成功、目标部署已运行、应用业务健康、可回退的成功基线应分别代表什么？对带后台的非 RDB App，是否需要显式的激活/验收阶段及失败恢复策略？

现有 [#858](https://github.com/buckyos/buckyos/issues/858#issuecomment-7709767946) 和更新的 [#919](https://github.com/buckyos/buckyos/issues/919#issuecomment-8083848255) 明确保留“安装完成＝配置已发布”，并把打开时就绪检查放在 Control Panel。因此这不是直接要求把现有完成语义判为 Bug，也不要求复用我们的具体实现。

## 实验证据

2026-12-27，BuckyOS 0.7.1 源码 `a99e27235` 上的本地 Linux native 原型，独立 Zone、合成数据，非正式发布节点：

1. 正常安装前台服务包，记录旧部署和私有数据。
2. 按标准文件安装入口升级到只执行 `exit 42` 的候选包。
3. 任务为 Succeeded，安装记录/last_successful 指向候选；实际无服务进程、NOT_READY、网关 500。
4. 显式 rollback 可恢复旧程序及数据。

候选补丁复用现有健康汇总、Scheduled 和升级快照，等待精确部署就绪；失败后恢复旧 spec。它在本地正常升级、坏包、显式回滚及数据保留中通过，但改变了普通非 RDB 安装任务语义，尚未获得平台设计认可。此证据不能外推为已发布 native 能力或容器/静态/RDB 全场景验收。

## 讨论与验收建议

- 保持配置提交成功并增加单独的部署验证结果，或改变任务完成点；由平台统一选择。CLI、Desktop、BuckyOSApp 应一致解释这些阶段。
- 明确 last_successful 是配置历史还是已验证健康部署；旧记录不能被追溯解释为已通过新健康门禁。
- 若支持自动回退，明确 opt-in/默认策略、首次安装无基线、手动停用、长启动、模型按需启动、静态网关和离线节点等例外。
- 回读必须匹配目标 AppDoc、代次及有效健康证据；旧报告、超时、中断、并发新部署不能误完成或被旧任务覆盖。
- **代码回退不等于数据回退**：私有 SQLite 已迁移或产生新写入时，不自动恢复旧快照。与 [#912](https://github.com/buckyos/buckyos/issues/912) 的托管 RDB 迁移衔接，但不能混为同一场景。
- 审核决定后回归容器、已有 native Deno/Agent、静态网页、模型、RDB 和多节点，而非只测 Vaultwarden。

源码入口：`scheduler/{install_plan_executor,install_plan_upgrade,system_config_agent}.rs`、`control_panel/app_install_deployer.rs`、`buckyos-api/app_lifecycle.rs`。候选的 180/210 秒等待不是此议题预设的标准。

本地附件：[修复前复现](../linux-native-zone-validation.md)、[候选实现回归](../linux-native-readiness-fix.md)、[补丁](../../patches/buckyos-install-readiness.patch)。正式发单时附脱敏摘要/可访问附件，不把本地相对链接当成公开链接。
