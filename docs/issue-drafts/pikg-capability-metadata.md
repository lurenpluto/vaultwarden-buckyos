# 待提交草稿 E

目标：`buckyos/buckyos-websdk`；SDK 能力补齐，建议 P2。标题：**[PIKG] 明确 app.json 到 AppDoc 的目标能力声明与校验链路**。

## 当前边界

BuckyOS AppDoc 已有 `req_capbilities`（沿用现有拼写），Rust 类型为数值映射。SDK 基线 `f973ef1` / 0.7.235 的 `cli/modules/pikg.ts`：AppMeta、parseAppMeta 的允许字段及 buildAppDoc 尚无该入口。2026-12-27 重新读取 main，此文件 blob 仍为 `4898136915ee68290fcb4e5d29f1f60ebf20b59f`，未包含该字段。

在普通 app.json 加入 `req_capbilities` 时会被 schema 拒绝，不能通过正式打包入口表达既有 AppDoc 能力要求。**不是静默丢字段，也不是已经证明能绕过服务端准入。** 此项先请求确认设计：是否正式向应用作者开放该声明，还是应使用另一个已有入口？

本次需求由 Linux native 原型触发，其中 `host_native` 的名字/取值及正式服务模型都尚待 [buckyos/buckyos#769](https://github.com/buckyos/buckyos/issues/769) 审核，不应在 SDK 议题里顺带批准该新能力。

## 建议与验收

- 如果支持该入口，正式定义 key/value、允许范围、未知能力、空映射、序列化和校验；不要新增另一个含义相同的拼写。
- build/pack/info 回读保留要求，不能误称 doctor 离线成功等于目标节点提供能力；目标选择、安装准入和运行时检查仍各自负责。
- 非法值/错误类型明确拒绝；不声明此字段的既有包行为保持；合法声明可在产物中逐项核对。
- 若本来不开放，文档明确标准表达方式和错误提示，避免开发者手改打包产物。

候选补丁只补入口校验/透传及文档；原实验 47 个 PIKG 测试、3 个共享向量测试通过，尚未上游提交。请先确认它是否符合全平台能力模型，再处理示例和发布版本。

代码：[当前 pikg.ts](https://github.com/buckyos/buckyos-websdk/blob/main/cli/modules/pikg.ts)。本地附件：[原实验](../linux-native-local-validation.md)、[补丁](../../patches/buckyos-websdk-native-capabilities.patch)。
