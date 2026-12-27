# [Feature / Desktop] 为禁止 iframe 嵌入的 Web 应用提供打开方式声明和可操作提示

状态：2026-12-27 已按用户授权提交为 [buckyos/buckyos#980](https://github.com/buckyos/buckyos/issues/980)，标题、正文和 enhancement/suggestion 标签逐字回读一致。此文件保留提案草稿；[正式提交正文](../issue-submissions/desktop-embedding-fallback.md)与[回执](../../evidence/20261227-desktop-embedding-issue-submission.json)单独存档。平台实现等待负责人审核，复用既有打开链路后在正式版本验收。

## 场景与证据

Vaultwarden 实验应用通过 BuckyOS 的浏览器桌面打开后，用户看到应用窗口中的浏览器“拒绝了我们的连接请求”。直接网页和原生 Bitwarden 客户端已有实验成功记录。本轮只读公网检查，首页、`/alive`、`/api/config` 都为 200，匿名 `/api/sync` 为 401。

首页响应包含：

```text
X-Frame-Options: SAMEORIGIN
Content-Security-Policy: …; frame-ancestors 'self' chrome-extension://… moz-extension://*; …
```

frame-ancestors 不包含 Desktop 的跨域父来源。这足以阻止正常浏览器将该页面嵌进 Desktop；应用自身的嵌入限制是有效策略。平台问题是缺少适合这类应用的电脑端打开声明和可操作反馈，不要求网关移除 CSP/X-Frame-Options。

证据分层：拒绝连接窗口由用户报告；响应头与 HTTP 状态为本轮实测；Desktop 行为根据本地源码核对。未捕获用户浏览器控制台/网络轨迹，未重新登录其 Desktop 重放，也未确认线上 Desktop 静态包构建。不能把所有相似错误都归因于 iframe，网络/TLS/服务未就绪应保持独立诊断。

## 当前已有能力和缺口

本地 BuckyOS 0.7.1，HEAD `91eab6aafc47bc3d38d311bb2619c3669e14c443`；其中 native 实验原型保留，但本轮未修改或部署。相关 Desktop 文件最近修改提交 `f11d619d38a373f09d40a868591ef7fb053c8570`。

- `src/kernel/buckyos-api/src/app_doc.rs:635` 的 AppWindowDeclaration 已有 `mobile_browser_open`，没有找到等价的电脑浏览器打开方式声明。该类型拒绝未知字段，不能只向应用包随意加一个新字段。
- `src/frame/desktop/src/desktop/DesktopRoute.tsx:484` 仅在手机浏览器使用该声明选择 openSiteTab；移动窗口标题菜单也已有新标签页入口（约 925 行）。
- `src/frame/desktop/src/app/standalone/host.ts:118` 的 openSiteTab 与 `/app-launch` 路由可以复用，能保留应用目标、路径及标准启动/认证处理，不应另写一套会话传递。
- `src/frame/desktop/src/app/web-frame/WebAppFramePanel.tsx:175` 在启动返回 ready 后直接渲染 iframe；现有 onError 仅对带内容打开请求的情况转预览，普通点击应用没有“无法内嵌 / 打开网页”的替代界面。
- `AppLaunchStatus.tsx` 覆盖准备启动阶段的状态。控制面 ready、HTTP 可达、浏览器能显示页面和 AppFrame 协议就绪应分别理解；未使用 BuckyOS SDK 的普通第三方页面不能因缺少握手就一律判为失败。

## 建议的最小方案

1. 复用/扩展现有 AppDoc 窗口声明，让应用能声明电脑浏览器首选在桌面内或独立网页打开，具体字段及与手机、原生客户端的关系由平台设计审核。明确“不允许内嵌”与“偏好独立页”的区别，旧包缺省行为保持兼容；联动共享类型、SDK/CLI、包校验、安装回读和 Desktop。
2. 对已声明必须独立页的应用，用户点击图标时直接走现有标准新标签页启动链路，避免先创建失败 iframe。处理弹窗被拦截、没有用户手势和重复点击的情况，提供明确的可点击入口，不在异步超时后反复弹窗。
3. 普通电脑应用窗口提供可发现的“在新标签页打开 / 复制地址”入口。对已知不支持内嵌，提示“此应用需要在独立网页中打开。”；若原因未确认，提示“暂时无法在桌面内显示此应用，可重试或在新标签页打开。”，不能用“服务已停止”等无证据结论替代。
4. 保留上游 CSP/X-Frame-Options、来源隔离及现有启动权限；不以反向代理删头、通配允许来源或转为 Desktop 同源作为默认适配。重试需要重新申请标准启动地址，诊断与“复制地址”不得带一次性 SSO nonce/令牌。

浏览器不能提供通用、可靠的跨域 iframe 失败信号：error 事件并不可靠触发，加载失败仍可能触发 load，父页也不能直接读取跨域错误页。因此先支持明确声明和手动替代入口；如增加策略探测，只能作为受限诊断，不能把超时/无 SDK 握手视作必然禁止内嵌。

## 验收建议

- 用正常可内嵌页面、`X-Frame-Options: SAMEORIGIN/DENY` 页面、CSP frame-ancestors 拒绝页面、未接 SDK 的普通页面和真正的网络失败分别回归。
- 明确独立网页的应用从电脑桌面启动后可正常使用，默认不创建失败 iframe；已有包、可内嵌应用及手机的 mobile_browser_open 行为保持原语义。
- 未声明或诊断不确定时仍有清楚的新标签页/复制地址入口；不能把网络故障误报成禁止嵌入，亦不能把 iframe load 当作业务成功。
- 验证 guest/public 且应用自行认证的 Vaultwarden，以及需要平台 SSO 的应用；保留目标路径、授权检查、弹窗受阻处理和重复启动的可预期行为。电脑 Chrome、Firefox、Safari 分别验证，移动端做回归。
- 应用和网关响应的嵌入安全策略未被放宽；日志只记录 app/阶段/安全错误分类，不记录登录回调凭据。仅本地实现不代表正式版本/实际 OOD 验收完成。

## 关联和去重

- [#863](https://github.com/buckyos/buckyos/issues/863) 已关闭，提供手机浏览器声明与菜单，适合作为复用基础；本草稿关注电脑端及禁止嵌入时的完整体验，不重复宣称手机能力缺失。
- [#895](https://github.com/buckyos/buckyos/issues/895) 仍 open，关注 ready 后的回调/首屏超时与重新连接；可复用错误界面，但嵌入策略及打开方式声明是不同条件，不应混为一次网络故障。
- 本轮按 iframe、新标签、frame-ancestors、禁止内嵌检索，未找到完全覆盖上述电脑端声明和提示的现有议题；检索不保证绝对无重复。
- 浏览器限制依据：[MDN iframe 事件行为](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/iframe#error_and_load_event_behavior)、[MDN frame-ancestors](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/frame-ancestors)。
