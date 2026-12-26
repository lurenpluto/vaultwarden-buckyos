# VW-CLIENT-001 客户端补丁

修复文件：`libs/common/src/platform/server-notifications/internal/signalr-connection.service.ts`。

来源是当前镜像 Web Vault 2026.11.5 的 source map，源码 SHA-256 为 `c93f9946e07bda156410490e425f5f9691458d35b3220bc6627e563687ed9886`。2026-12-26 在线核对的 [Bitwarden main 实现](https://github.com/bitwarden/clients/blob/main/libs/common/src/platform/server-notifications/internal/signalr-connection.service.ts)包含相同重试逻辑，Git blob 为 `033e2b61d156942e621fc35540945220109656b9`。这些摘要用于核验证据，没有新增 Git 源码依赖。

`web-vault-signalr-retry.patch` 在计时器触发时取消并清空已触发的订阅，使本次连接失败后可以继续安排重试。没有缩短 2～5 分钟随机间隔、改变认证或增加后台刷新。

在对应第三方源码目录可用 `git apply /path/to/web-vault-signalr-retry.patch` 应用。源文件属于 Bitwarden 客户端默认 GPL-3.0 区域，原项目许可及声明保持适用；补丁没有包含 `bitwarden_license` 目录的代码。

## 本实验镜像中的交付

当前实验以固定摘要的 Vaultwarden 1.38.0 镜像为基线，没有引入整套前端构建依赖。`container/patch-web-vault-retry.sh` 在构建期对该镜像已编译的对应回调应用等价修改，并同时校验完整输入/输出摘要及唯一匹配点。输入不符即构建失败，必须重新核对上游版本，不能模糊匹配或静默跳过。

新脚本名 `main.vw-client-001.3448c77e56e276fa3.js` 同步进入 index.html，避免新页面复用旧 URL 的缓存。原 source map 不再随修改后的脚本引用；原始源码/补丁和摘要另存用于复核。修复标识在镜像 label 和 `/vw-client-001.json`，应用包版本升为 0.1.1；上游后端与 Web Vault 基础版本号不变。已经打开的旧页面需要加载一次新版本，此后长离线回归不允许手动刷新。

这是固定实验版本的交付适配。后续优先纳入 Vaultwarden Web Vault 的正常源码构建，或者升级到已经包含修复的上游版本，再删除编译产物适配。候选上报入口先遵循 [Vaultwarden Web Vault 的说明](https://github.com/dani-garcia/bw_web_builds#readme)，后续已提交 [Vaultwarden #8154](https://github.com/dani-garcia/vaultwarden/issues/8154)；维护者已转为 [Discussion #8155](https://github.com/dani-garcia/vaultwarden/discussions/8155) 并指向客户端归属，尚未采纳补丁。未向镜像仓库发布实验镜像。

## 验证入口

```bash
bash scripts/test-web-vault-retry.sh
./scripts/build-image.sh
python3 scripts/smoke.py
```

回归入口使用现有 Docker、tar、patch 和 Node.js 24，不安装 npm 包。测试从原镜像提取真实 TypeScript 和编译脚本；对原始逻辑确认停止重试，对补丁后逻辑覆盖多次失败、首次连接失败、重复关闭、等待中取消和连接中取消。Observable/Subscription 与连接/计时器使用测试替身，真实 RxJS、SignalR、TLS、通知补同步由 OOD 浏览器长离线回归另行验证。

升级正式包前先保留数据快照。容器内部为回归临时替换静态文件不改变已安装包版本，也不会在 BuckyOS 重建容器后保留；持久生效须用 `ood-upgrade.sh upgrade` 走正式 owner 确认流程。
