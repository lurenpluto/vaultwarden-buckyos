# Zone 密码库：前端、多设备客户端与 OOD 服务设计草案

日期：2026-12-26。状态：用户已同意分阶段实验，容器服务、Web Vault、真实数据保留与独立恢复已开展验证；桌面内嵌、SSO、跨 OOD 自动迁移仍为后续建议。当前实测见 product-validation.md；平台问题保持单独跟踪。

## 产品形态

一个 Zone 内安装一个 Vaultwarden 服务，提供稳定的 HTTPS 应用域名；BuckyOS Desktop 提供密码库入口和服务管理，多个设备上的 Web Vault、Bitwarden 浏览器扩展、桌面和手机客户端连接这个域名。前端代码在访问设备执行，后端进程和服务端持久数据位于 OOD。没有容器运行时的客户端设备也可以使用远端 OOD 的服务。

客户端多设备同步由 Bitwarden/Vaultwarden 协议承担；BuckyOS 负责部署、可达性、入口管理和数据运维。实际官方客户端兼容性仍需针对选定版本验证，不能把本轮 HTTP/WebSocket 冒烟等同于完整协议验收。

```mermaid
flowchart LR
  W[BuckyOS Desktop 入口 / Web Vault] --> H[稳定 HTTPS 应用域名]
  C[Bitwarden 手机 / 扩展 / 桌面客户端] --> H
  H -->|局域网直连| G[OOD 网关]
  H -->|公网 SN 转发| G
  G --> V[Vaultwarden 单实例]
  V --> D[OOD 持久目录：数据库与附件等]
  D -.一致性备份与恢复：后续设计.-> R[另一 OOD 或备份存储]
```

服务地址稳定性应优先于具体节点 IP。跨节点迁移以后由平台调整后端放置和路由，客户端尽量保持同一地址。内外网访问策略和 SN 备用路径仍须结合实际 DNS、证书与节点能力验证。

## 前端复用路径

| 形式 | 作用 | 建议顺序 |
| --- | --- | --- |
| 镜像已有的 Web Vault | 多设备浏览器访问、从 BuckyOS Desktop 启动 | 第一阶段直接复用，与服务器按上游兼容版本组合交付 |
| 官方移动 App / 浏览器扩展 / 桌面 App | 系统自动填充、设备解锁、日常使用 | 同阶段通过自托管 Server URL 接入，逐端测试 |
| BuckyOS Desktop 内嵌 Web App | 桌面窗口、主题语言、导航、服务状态 | 第二阶段做有限适配，不改密码库协议或加解密流程 |
| 自行构建原生客户端发行版 | 特定平台能力和定制交付 | 有明确需求后再评估构建、依赖、更新和授权成本 |

Vaultwarden 官方镜像已经包含经过兼容补丁的 Web Vault。其构建项目 bw_web_builds 以 Bitwarden clients/apps/web 为来源。因此第一阶段可以保持一个容器 PIKG 同时提供前后端，逻辑上分层，不必立即拆成两个独立包。后续独立打包前端需要额外处理服务地址、版本配套、跨域与静态资源升级。

BuckyOS Desktop 当前 WebAppFramePanel 使用 iframe，并提供 AppFrameHost。2026-12-26 对实验站点的只读请求确认 X-Frame-Options=SAMEORIGIN，CSP 的 frame-ancestors 只允许 self 和指定浏览器扩展来源，没有 BuckyOS Desktop origin。当前不能把桌面图标或 HTTP 200 当作已经支持内嵌。

第一阶段从桌面打开独立标签页即可。若选择内嵌，需要精确允许可信 Desktop origin，并验证登录、WebAuthn/Passkey、剪贴板和锁定行为；保持密码库独立 origin。不要把删除全部 CSP 当作桌面适配。嵌入限制是集成条件，不直接列为 BuckyOS 平台缺陷。

## 开源与发行边界

2026-12-26 读取官方仓库：

- bitwarden/clients 包含 Web、浏览器扩展、桌面和 CLI；LICENSE.txt 声明默认 GPLv3，bitwarden_license 目录使用另一份 Bitwarden License，商标不随代码许可授予。
- bitwarden/android 与 bitwarden/ios 的根 LICENSE.txt 为 GPLv3；实际选定构建的依赖及额外授权尚未逐项审核。
- Bitwarden 于 2026-10-09 公告商店开始使用商业许可构建，同时继续在 GitHub 更新、发布 GPLv3 版本。使用现有官方客户端连接自托管服务器，与重新分发自有移植版是不同的交付决策。
- 自建 BuckyOS 版本应明确采用 GPL 构建路径，核对实际依赖、保留相应来源和声明，并使用不混淆官方身份的名称。当前未拉取客户端依赖、未构建或重新分发客户端。

## 数据与身份

“数据在 OOD”指服务端持久数据与同步中心归属用户的 OOD，不意味着每个客户端没有数据。Bitwarden 客户端会保存加密缓存，正常解锁后在设备内使用内容；自托管服务仍有账号和服务运行元数据，不能概括为服务器上所有字段都不可读。

保持两层身份语义：BuckyOS 身份用于安装、管理和进入 Zone；Vaultwarden 账号与解锁机制用于访问密码库。第一阶段不自动复用两边密码，也不把主密码、解锁密钥或完整解密密码库交给 Desktop 宿主处理。未来 SSO 接入需另外验证账号映射、登录与解锁的区别及官方客户端兼容性。

建议先使用每 Zone 一个服务、多 Vaultwarden 账号的模型；家庭或团队共享沿用 Vaultwarden 组织与集合权限。BuckyOS Zone 成员资格不自动意味着某个密码库内容的读取权。若改成每用户独立服务，应另算隔离、资源、地址及备份成本。

## 怎样使用 BuckyOS 的分布式能力

建议按以下顺序推进，均不声称当前已经自动实现：

1. 稳定服务地址、内外网可达性、版本和健康管理；这让不同设备直接使用 OOD 上的个人服务。
2. 一致性备份：协调数据库、附件和必要配置，先验证恢复，再将完整备份保存到另一 OOD 或备份存储。
3. 单写实例的迁移或主备切换：明确数据版本、唯一写入者、恢复检查、切换及回滚；处理旧节点恢复后的双写风险。
4. 只有确有需求时才评估后端多活；不能因为平台是分布式，就复制活动中的 SQLite/WAL 目录让多个 Vaultwarden 同时写。

现阶段 BUCKYOS_DATA_DIR 是节点上的持久 bind mount。放入该目录并不自动等于跨 OOD 复制、备份或故障转移。2026-12-27 已对照实际挂载、进程环境与源码核实；兼容目录与 RDB/对象桶接入的区别见 [存储核对](storage-integration.md)。

OOD 不在线时，已有加密缓存且可解锁的客户端通常仍能离线只读；新增、修改和同步需要服务器连接。浏览器初次加载和 Web Vault 的离线能力要单独测试，不能将原生客户端离线行为直接套到所有前端。

## 下一轮产品验证建议

- 一次安装对应一个稳定服务地址，BuckyOS Desktop 可打开已有 Web Vault。
- 两台设备使用同一测试账号，在 OOD 保存虚构条目并验证登录、同步、自动填充和附件。
- 测试锁定、退出登录、断网、OOD 重启后的行为，记录缓存和数据恢复边界。
- 完整备份恢复到隔离目录或备用 OOD，核对测试账号、条目和附件。
- 完成上述结果后，再决定桌面内嵌、独立前端包及 SSO 的投入；当前平台问题维持单独跟踪。

## 核对来源

- [Bitwarden 客户端仓库](https://github.com/bitwarden/clients)
- [客户端授权入口](https://github.com/bitwarden/clients/blob/main/LICENSE.txt)
- [Android 授权](https://github.com/bitwarden/android/blob/main/LICENSE.txt)、[iOS 授权](https://github.com/bitwarden/ios/blob/main/LICENSE.txt)
- [2026-10-09 官方发行公告](https://community.bitwarden.com/t/published-version-update-in-app-stores/102750)
- [官方客户端连接自托管服务器](https://bitwarden.com/help/change-client-environment/)
- [Vaultwarden 说明](https://github.com/dani-garcia/vaultwarden)、[兼容 Web Vault 构建](https://github.com/dani-garcia/bw_web_builds)
- [Bitwarden 数据存储说明](https://bitwarden.com/help/data-storage/)、[离线行为](https://bitwarden.com/help/using-bitwarden-offline/)
- 本地 BuckyOS a99e27235：sdk/zh_CN/app-types.md、doc/zh_CN/reuse-for-apps.md、src/frame/desktop/src/app/web-frame/WebAppFramePanel.tsx。

本设计最初只核对源码、官方资料和响应头；后续 Web Vault、单应用自动重建与隔离恢复的结果见 [产品验收记录](product-validation.md)。两台真实电脑的跨网络 Web Vault 同步现已通过。Desktop 内嵌与扩展自动填充按用户选择延后；iPhone 登录、双向手动同步、同域自动填充与双向附件已通过，见 [iOS 实测](ios-client-validation.md)。手机自动更新及多 OOD 恢复仍未验收。

## 2026-12-27 桌面打开方式反馈

用户实际遇到 iframe 的“拒绝连接”提示，本轮公网响应仍为 SAMEORIGIN/CSP 限制且服务可达。保留上游安全策略，先补齐电脑端独立网页声明与友好入口；不把“支持在 Desktop 找到并打开应用”强制等同于“必须嵌入 iframe”。移动端已有 mobile_browser_open 与新标签页菜单，电脑端方案尚需平台审核。需求已提交为 [#980](https://github.com/buckyos/buckyos/issues/980)，详见 [正式正文](issue-submissions/desktop-embedding-fallback.md)。没有修改包、网关或线上 Desktop，平台实现等待负责人审核。
