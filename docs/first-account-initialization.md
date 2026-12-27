# 首次账号初始化：本地隔离验证

2026-12-27。入口为 `scripts/initialize-first-account.py`，使用 Python 标准库、既有 Docker 镜像和本机 OpenSSL。没有修改 Vaultwarden 服务端/Web Vault 的认证实现，没有添加运行依赖、后台服务或平台接口。当前是开发者使用的本地初始化工具，尚未接入 PIKG 安装或 BuckyOS owner 界面；不作为接收者的正式安装步骤。

## 流程与权限边界

1. 指定新的私有工作目录和唯一受邀邮箱。目录必须属于当前用户、权限 0700、无符号链接；非空的外来目录会被拒绝，不能把现有实例的数据目录传进来。工作区锁防止两个初始化操作并发执行，状态记录版本、邮箱、镜像 ID 和阶段。
2. 使用已存在的 Linux amd64 应用镜像，以当前开发者 UID/GID 启动临时容器。根文件系统只读、移除 capabilities，数据只挂在工作区的 `data/`。直接挂到上游 `/data`，不另产生匿名数据卷。
3. 上游 Rocket 只监听 `127.0.0.1` 的随机 HTTPS 端口。本轮证书只用于该回环入口，不改系统证书信任，不配置网关/SN。容器使用 host 网络，因此不是完整网络沙箱；本机回环访问也不是 BuckyOS owner 鉴权，只适用于受信任的单用户开发环境。
4. 自助注册与组织邀请均关闭，镜像不得预置邮件配置。工具生成短期 admin token，经权限 0600 的临时 env 文件送入容器，创建后立即删除该文件；令牌不出现在命令参数、普通输出、共享包或持久应用配置。Docker 管理员仍可以查看临时容器配置，这属于本地受信任操作者边界。
5. 用上游 `/admin` 登录和 `/admin/invite` 邀请指定邮箱。已有邀请可在同一工作区恢复，不能改邮箱或镜像，也不会再发一份邀请；出现其他账号或禁用账号时拒绝继续。主密码由用户在原版 Web Vault 设置，工具不接受、生成或持久保存主密码。
6. 用户完成注册并首次登录后，工具回读上游账号状态与 `lastActive`，停止临时容器、确认移除，再原子记录 complete。它不会自动启动公网实例。此时不要在初始化页面保存业务条目；普通实例生命周期由后续正式平台入口接管。
7. 超时或 SIGTERM/SIGINT 自动移除临时容器、保留数据和 pending 状态；下次用相同命令恢复。容器内还使用镜像已有的 `timeout`：即使工具被 SIGKILL，也会在配置时限加 60 秒启动余量内发 TERM，再最多等 10 秒强制退出。工具不会重启残留的运行中初始化容器；需等其到期并检查。完整工作区可保留，不能只复制 data 后将 pending 邀请公开到网络。

`complete` 目录重复执行只报告 already_complete，不启动管理员入口，不修改数据库。工具不接收现有平台容器名或远程 URL，也不控制已部署应用。初始化账号、密码库主密码与 BuckyOS owner 身份保持分离。

## 本地复现

在应用仓库根目录运行；仅使用虚构资料。镜像构建使用单独标签，不覆盖原 0.1.1 包或运行实例：

```bash
./scripts/build-image.sh local/buckyos-vaultwarden-bootstrap-test:0.1.1-amd64
python3 scripts/initialize-first-account.py \
  --workspace "$PWD/runtime/first-account-demo" \
  --image local/buckyos-vaultwarden-bootstrap-test:0.1.1-amd64 \
  --email owner-demo@vaultwarden-test.invalid \
  --timeout 900
```

在本机独立浏览器打开输出的 `https://127.0.0.1:<port>/#/signup`，只对本轮自签证书作临时信任，输入同一受邀邮箱，自行设置主密码并登录。退出码 0 且输出 complete 才表示本地初始化完成；超时返回 1，中断返回 130。若中断发生在邀请已创建之后，重新运行完全相同的命令即可恢复，不能删除 state 来绕过校验。启动失败查看工作区 `data/first-account-init.log`；Docker 命令错误在私有 `docker-error.log`，不直接贴出原始日志。

运行自动化回归（全部是新建的本地合成目录/容器）：

```bash
VW_BOOTSTRAP_IMAGE=local/buckyos-vaultwarden-bootstrap-test:0.1.1-amd64 \
  python3 -m unittest discover -s tests -p test_first_account.py -v
```

不设置 `VW_BOOTSTRAP_IMAGE` 时仅跑六项目录/状态边界检查，三项真实 Docker 回归会显示 skip，不能据此宣称容器测试通过。

## 本轮证据

见 [机器记录](../evidence/20261227-first-account-initialization.json)。上游版本 Vaultwarden 1.38.0 / Web Vault 2026.11.5；测试镜像来自原 Dockerfile，包含既有 VW-CLIENT-001 修复，未生成新版 PIKG。

- 九项自动化测试通过：外来目录保持原样、符号链接/宽权限拒绝、并发互斥、邮箱/镜像身份不变、其他/禁用账号拒绝，以及真实超时恢复、SIGTERM 清理和 SIGKILL 后服务自行到期。
- 实际 Web Vault 对未受邀邮箱显示 Registration not allowed or user already exists；受邀邮箱正常注册并登录，初始化工具完成。超时恢复后仍只有一个用户和一份待注册邀请，完成后邀请数为零。
- 关闭临时容器后，以未配置 admin token 的普通隔离容器打开同一数据；`/admin` 与 `/admin/users` 为 404，匿名 `/api/sync` 为 401。普通实例上退出并重新输入主密码，新登录可见空密码库。完成后重复初始化，数据库字节摘要不变，SQLite quick_check=ok。
- 首次调试发现空 `SMTP_HOST` 被上游视为已配置邮件服务，导致启动失败；已改为不设置该选项，并拒绝带邮件配置的测试镜像。这是本地初始化工具的配置错误，已修复，不另提平台 issue。

本轮临时容器、回环监听和专用浏览器已清理，合成数据及私有诊断材料保留。平台 HEAD/diff 与六个 native 原型文件指纹均与开始时相同。

## 与发布的关系

首次账号创建的应用逻辑可以在本地验证，但此工具没有补齐跨 Zone 配置或冷镜像装载。正式平台需明确 owner 受控初始化的入口和时序、初始化完成前的公开范围，以及最终 DOMAIN 的注入/回读；不得把本地回环流程原样暴露为匿名首用户创建页面。

[#958 补充](https://github.com/buckyos/buckyos/issues/958#issuecomment-8121792826)与 [#955 补充](https://github.com/buckyos/buckyos/issues/955#issuecomment-8121793669)已提交并逐字回读，原文及回执在 [提交记录](../evidence/20261227-cross-zone-issue-comments.json)。下一步仍是平台审核并发布支持版本，再按 [分发门槛](publication-readiness.md)验证同一包在两个无预载镜像的独立 Zone 完整首装。现有 204、容器基线和平台 native 原型均未改动；未上架、分享或部署。

依据：[Vaultwarden 关闭注册与管理员邀请](https://github.com/dani-garcia/vaultwarden/wiki/Disable-registration-of-new-users)、[1.38.0 管理接口](https://github.com/dani-garcia/vaultwarden/blob/1.38.0/src/api/admin.rs)、[上游账号状态](https://github.com/dani-garcia/vaultwarden/blob/1.38.0/src/db/models/user.rs)。这些是核对既有上游行为的来源，不是新增 Git 源码依赖。
