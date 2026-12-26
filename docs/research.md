# 预研与已接受决策

日期：2026-12-26。用户已认可先用容器版验证产品价值与公网链路，并要求重点跟踪 BuckyOS 平台问题。

## 已核对的实现

- 普通第三方服务当前以容器 App 为主要入口。`HostScript` 调用 Worker 容器；native 分支已有 Agent、Deno 脚本和模型专用能力，但不等于通用 native 二进制服务。依据：`buckyos/src/kernel/node_daemon/src/app_loader.rs` 的 `resolve_runtime`、`start_host_script`、`own_script_permissions`，以及 `buckyos/src/kernel/scheduler/src/app.rs` 的 `app_run_mode`。
- Windows 已有 WSL containers 适配。依据：`buckyos/src/kernel/node_daemon/src/wslc.rs`、`app_loader.rs::run_command`。不能把“没有 Docker Desktop”直接判为“不支持容器”。
- 应用 `www` 服务可得到子域名；其他服务名目前不能等价地获得域名。依据：`system_config_agent.rs::build_gateway_endpoints`。
- 网关公开入口取决于运行期应用访问范围中的 guest Allow 规则；AppDoc `allow_guest` 只是首次安装时的输入。Vaultwarden 客户端应直接走自身认证，不接受被 BuckyOS 登录页拦截。依据：`system_config_agent.rs::app_guest_allowed` 和 `boot_gateway.yaml::check_oauth`。
- 当前 `boot_gateway.yaml` 对所有应用域名接管 `/.well-known/*`；Vaultwarden 在该前缀提供 Apple association 路由，存在已确认的静态路由冲突，尚待真实 Zone 复现。
- 最新 cyfs-gateway main 已实现 WebSocket Upgrade 和双向转发，并有相关测试。此次只阅读实现和测试，没有运行这些网关测试。本机同级 gateway checkout 较旧，不作为最新实现的依据。
- SN 配置支持 SNI 到节点的 RTCP TLS 转发；BuckyOS scheduler 有证书/ACME 和 self_cert 上报配置。源码具备能力不等于测试节点已配置好或真实流量经过 SN。

## 方案边界

第一阶段：Linux amd64 容器、单实例、独立实验身份、虚构数据，复用 BuckyOS PIKG 和 App 管理。服务器协议及认证不改成 kRPC，不把 Vaultwarden 提升为内核服务。最初验证不引入新 SDK 集成或 SSO。

先适配 `BUCKYOS_DATA_DIR`，不能沿用上游默认 `/data` 就认为重建后数据可靠。`DOMAIN` 必须与最终客户端使用的 HTTPS URL 一致。对持久数据做迁移/恢复验证前，不做自动扩容或跨节点调度实验。

第二阶段再决定是否增加受信任 native service：复用已有进程管理，补包入口、OS 身份、数据目录、端口、健康检查、升级和 Windows 验收。进程管理本身不是权限隔离。

## 来源

- [BuckyOS 移植已有应用](../../buckyos/sdk/zh_CN/app-port-existing.md)
- [BuckyOS AppLoader](../../buckyos/src/kernel/node_daemon/src/app_loader.rs)
- [BuckyOS 网关模板](../../buckyos/src/rootfs/etc/boot_gateway.yaml)
- [BuckyOS 网关生成](../../buckyos/src/kernel/scheduler/src/system_config_agent.rs)
- [cyfs-gateway WebSocket 测试](https://github.com/buckyos/cyfs-gateway/blob/main/src/components/cyfs-gateway-lib/src/server/http_server_tests.rs)
- [SN 转发配置](https://github.com/buckyos/cyfs-gateway/blob/main/src/web3-gateway/web3_gateway.yaml)
- [Vaultwarden 1.38.0](https://github.com/dani-garcia/vaultwarden/releases/tag/1.38.0)
- [构建二进制](https://github.com/dani-garcia/vaultwarden/wiki/Building-binary)
- [配置项](https://github.com/dani-garcia/vaultwarden/blob/main/.env.template)
- [WebSocket 通知](https://github.com/dani-garcia/vaultwarden/wiki/Enabling-WebSocket-notifications)
- [备份](https://github.com/dani-garcia/vaultwarden/wiki/Backing-up-your-vault)
