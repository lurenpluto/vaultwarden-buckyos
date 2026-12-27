# 待补充 #958 的草稿

目标：[buckyos/buckyos#958](https://github.com/buckyos/buckyos/issues/958)。补充同一需求的 native/受信任服务用例，不重复提单。

后续本地 Linux native 实验进一步说明，公开地址和实例参数不只影响容器。Vaultwarden 的包入口使用平台分配的 loopback 端口；为了让真实 Web Vault 使用 HTTPS，我们在独立实例私有 config.json 设置 DOMAIN、关闭注册等参数。客户端、附件与备份恢复通过，但配置仍由实验操作完成，不能算平台标准配置入口已完善。

希望在本议题统一考虑：

- 同一内容的包，在不同 Zone/实例使用各自的最终公开地址和非敏感开关；回读配置来源、有效值与生效时间。
- 容器、已有脚本及未来可能支持的受信任服务，使用一致的实例配置生命周期；具体注入文件、环境变量或 API 方式可不同，由平台选择。
- 不能直接把任意 bash_envs 透传给 native root supervisor；身份、可执行入口、库搜索路径等运行策略与业务参数应分清权限。
- 安装前后配置、修改后重启、升级保留、卸载 retain/delete 与恢复后的地址调整，都有明确合同；敏感值不得进入共享 PIKG、普通计划或日志。

native 的正式接入方式仍在 #769 待确认。该实验只增加需求证据，不要求现在扩大某一种 runtime 的权限，不将人工 config.json 写入称作平台功能。

本地附件：[客户端与恢复](../linux-native-client-recovery-validation.md)、[运行库与恢复](../linux-native-runtime-recovery.md)。
