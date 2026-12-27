# iOS 客户端接入：现有容器实例可开始验收

2026-12-27。当前可以用已部署的容器实例开始 iOS 产品测试，无需等待 Linux native 支持。native 的本地运行库和业务回归通过，但目标 OOD 尚未安装受审核的平台支持；该路线继续等待 [平台评审](platform-issue-review.md)和版本更新。本轮没有部署或重启服务。

## 本轮只读结果

目标为用户指定的既有 Linux OOD。实验容器包 0.1.1 仍 running/healthy，启动时间保持 2026-12-26T15:04:22Z；容器内 `--version` 返回 Vaultwarden 1.38.0、Web Vault 2026.11.5。

从 OOD 请求现有公开 HTTPS 地址，证书校验通过：`/alive` 和 `/api/config` 为 200，未认证 `/api/sync` 为 401；`/.well-known/apple-app-site-association` 仍为 404，对应 [#956](https://github.com/buckyos/buckyos/issues/956)。本次未固定 SN 地址或关联隧道，因此只证明当前域名可达，不新增 SN 验收结论。手机自身网络、iOS 客户端及其具体版本仍待实测。

容器环境未设置 `PUSH_ENABLED`，本轮未确认私有 config.json 是否覆盖；不能把推送记为启用或验收通过。`/api/config.version` 的兼容 API 版本与服务端二进制版本分别记录，不能混用。机器摘要见 [只读回执](../evidence/20261227-ios-readiness.json)。

## 接入方式

1. 使用 App Store 的 Bitwarden iOS 客户端，记录 iOS 和客户端版本。
2. 登录页选择 Self-hosted / 自托管，将 Server URL 设为浏览器打开 Vaultwarden 时使用的 HTTPS 根地址。不填 BuckyOS Desktop 地址、内网 IP、`/api` 或 `/#/`；本实验先省略显式的默认 `:443`，相关兼容性见 [#957](https://github.com/buckyos/buckyos/issues/957)。
3. 登录现有 Vaultwarden 实验账号，使用该密码库的主密码。BuckyOS owner 登录密码与此不同；注册当前未开放，新账号需另行走邀请流程。
4. 在 iOS 系统的 AutoFill & Passwords / 自动填充与密码设置中启用 Bitwarden，给虚构登录条目设置与测试网页匹配的 URI，再验证自动填充。

自托管地址设置依据 [Bitwarden 客户端接入说明](https://bitwarden.com/help/change-client-environment/)，自动填充步骤依据 [iOS 自动填充说明](https://bitwarden.com/help/auto-fill-ios/)；界面名称以实际系统版本为准。无需为这一步移植 iOS 客户端或 BuckyOS 桌面前端。

## 首轮验收与边界

- 登录和解密：手机读到现有虚构条目；记录客户端版本、网络和时间，不记录主密码或令牌。
- 双向写入：手机新建或修改一条虚构数据，网页回读；网页再改，手机手动同步核对。自动到达与手动同步分别计时，不能互相替代。
- 自动填充：在测试网页验证匹配 URI、Face ID/解锁及填入内容；关联路径 404 的实际影响单独观察，不直接宣称所有 iOS 自动填充被阻断。
- 附件：手机与网页分别上传/下载虚构小附件，核对内容或摘要。
- 网络和恢复：分别 Wi-Fi、蜂窝网络；离线读取/解锁、恢复网络后的同步分别记录。iOS 后台与长离线行为不继承 Web Vault 的重连补丁结论。
- 备份：手机新增数据后按已有在线备份与独立恢复流程验收，保留此前快照。

手机自动更新通知需要另行配置和验收。[Vaultwarden 推送指南](https://github.com/dani-garcia/vaultwarden/wiki/Enabling-Mobile-Client-push-notification)说明需要启用推送并配置 Bitwarden installation ID/key；本轮不注册密钥、不更改环境或容器。初轮可先验证手动同步，将“后台即时同步”保留为独立项目。

结论是可以开始使用虚构数据做 iOS 试用，不是已完成 iOS 全功能验收，也不是正式密码库迁移完成。平台 native 议题与容器客户端验收可以分别推进。
