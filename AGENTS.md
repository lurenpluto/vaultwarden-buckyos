# Vaultwarden on BuckyOS 实验

- 本任务同时验证 Vaultwarden 的使用价值、BuckyOS 第三方应用能力与 SN 公网链路。平台问题和改进建议是正式交付物。
- 保留容器 App 基线，并行推进 Linux x86_64 OOD 的 native PIKG 能力核对与隔离验证；Windows 延后。保留 Vaultwarden 认证及 Bitwarden 客户端协议。
- 修改或试验前读 README.md、docs/platform-findings.md、docs/validation-plan.md、docs/worklog.md。
- 遇到平台限制，先记现象、版本、入口、复现与证据，再记录临时处理。不要把临时配置当成平台已支持的功能。
- 区分源码核对、本地容器验证、BuckyOS 安装、节点直连与真实 SN 中继。只读了测试源码不能记为测试通过。
- 先核对目标节点、运行版本和数据位置；不顺带升级、重装或重启整个 Zone。
- 使用专用实验账号和虚构数据。凭据与未脱敏现场资料放 private/；容器状态放 runtime/；提交材料不得包含令牌、密码、私钥或真实密码库。
- 复用 BuckyOS 的 PIKG、App 生命周期、数据目录和网关。不得自行发明另一套生产安装系统。
- 引入新的运行依赖、公开发布、向外部仓库提交 issue 或部署到新的目标前，核对当前会话的授权范围。
- 每轮结束更新验证结果、平台问题和下一步。新 Git 源码依赖明确使用 main 分支。
