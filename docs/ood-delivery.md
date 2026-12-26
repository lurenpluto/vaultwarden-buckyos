# OOD 交付步骤

本轮已在用户指定的 OOD 专用目录准备安装包、私有配置、Node 24.12.0 可执行文件及 Cookbook 交付工具。没有安装系统级 Node，没有修改现有应用或网关。目录的绝对路径和 SSH 目标只记录在本机 private/ 和本次交付消息中。

## 已完成与阻断

以下保留安装前基线。当前实例已安装并运行，详见末尾“当前实例”。后续回读用 status，不重复首装。

- BuckyOS Activated / Running；配套 CLI/SDK 0.7.233。
- 0.1.0 PIKG 共 102328653 字节，SHA-256 `f8a223f98bae9606dbc95a8bbb948e8ed6e449990582a852c0ff035838c5893e`。开发机和 OOD 验包一致，内容校验通过，未带作者签名。
- 计划应用域名的 TLS 证书在节点直连校验通过；这只证明证书覆盖该主机名，不证明应用路由或 SN 已通。
- owner CLI 身份尝试得到 DEVELOPER_IDENTITY_DISABLED，没有可用的 owner 会话。保持当前身份策略，使用 Cookbook 的普通密码登录及按需二次确认。

公网基线补充：DNS 同时有 A/AAAA，默认客户端选择 IPv6。强制连接配置中的 SN IPv4 并保留 Host/SNI 时，TLS 通过、证书与节点直连相同；两条 /alive 都返回未安装阶段的 403。尚未验证应用服务或关联 SN 会话日志，安装后仍须单独验证。

## 目标机终端操作

通过 SSH 分配交互终端后，进入已经准备好的任务目录运行：

```bash
bash scripts/ood-delivery.sh check
bash scripts/ood-delivery.sh install
```

check 不登录、不提交。install 会校验固定摘要、登录、暂存包、生成计划并检查权限和预检阻断，再提交首装；需要确认时会再次隐藏询问密码。口令留在目标机交互过程，不写入命令参数、报告或聊天。脚本只调用 Cookbook 现有工具，未另做认证或安装实现。

这是实验包：没有作者签名，声明允许 guest 到达 Vaultwarden、以 container_param 设置非敏感 DOMAIN；Vaultwarden 自己认证业务请求，默认关闭注册，未启用管理后台。请求的 BuckyOS API 权限为空。

若只想检查计划，使用 plan。若命令中断、超时或出现安装状态不确定，先运行 status 回读，不盲目再次 install，也不要把安装失败改为直接 docker run。

```bash
bash scripts/ood-delivery.sh plan
bash scripts/ood-delivery.sh status
```

## 安装后的验收

1. 核对计划用途、owner、App DID、包摘要、实例运行版本、镜像 ID、数据挂载和实际应用域名；与私有 DOMAIN 不一致时先记录并处理。
2. 交付工具通过节点 loopback HTTPS 检查 /alive、/api/config、未认证 /api/sync=401。该探针不证明 SN 路径。
3. 另做容器与网关的 WebSocket / Apple association 对照，以及公网 DNS/SNI/中继证据。/.well-known 路由问题尚待 Zone 实测，不列入安装成功的自动断言。
4. 经确认的实验账号创建策略准备后再测官方客户端，使用虚构数据；关闭注册不等于已经具备可登录的账号。

原始安装结果保留在任务目录 private/receipts/；只将脱敏的结论和问题摘要加入 evidence/。每轮更新平台问题、验证计划及工作日志。

工具来源：本机已有 buckyos-app-cookbook，commit `f9c05967999c098381b050d35de1ebaecd5095c3`，`tools/pikg-delivery/`。此为最初复制基线；后续 Cookbook 提示修复见“当前实例”，BuckyOS 平台源码未修改。

## 当前实例

用户完成密码登录和安装确认；控制面板任务完成后，node-daemon 因嵌套 OCI index 解析失败未能启动应用。已核对并用 Docker 官方 load 预载原子包的同摘要镜像，再由 BuckyOS 自动创建容器，当前 healthy。安装包、AppDoc、目标域名和应用配置都未改变，网关未手工调整。

基本 Web/API 与标准 Host 的匿名 WebSocket 在节点网关、默认公网、固定 SN IPv4 均通过。/.well-known/apple-app-site-association 仍被网关接管而返回 404；Host 显式 :443 返回 403。详见平台记录。尚未创建账号，注册关闭，暂不能宣称产品试用及官方客户端验证完成。

节点 Cookbook 的错误提示已经应用 patches/cookbook-auth-error.patch，原版 cli.mjs 在节点 private/ 备份。它只改善明确的密码拒绝提示，不改变登录、提权或安装行为。原来的空安装回执不能当作任务未提交；本轮状态依据控制面板任务日志、网关 deployment、容器 inspect 和端点探针交叉核对。

## 2026-12-26：0.1.1 正式升级完成

0.1.0 原包保留。针对 VW-CLIENT-001 构建 0.1.1，目标离线 check、六分钟自动同步回归和新数据快照通过后，用户执行 `scripts/ood-upgrade.sh upgrade` 完成 owner 认证。回执 running，新容器 healthy，镜像与修复脚本一致，原账号、条目和附件保留；其他应用与网关未重启。必要回读使用 `scripts/ood-upgrade.sh status`，不要再执行旧版 install。

仍沿用 BKO-VW-008 的人工镜像预载，未将冷安装标为通过。包摘要、验证边界与数据记录见 [修复验收](client-retry-fix.md)。
