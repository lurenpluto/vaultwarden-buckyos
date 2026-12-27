# 向其他 Linux OOD 分发试用包

2026-12-27。用户选择分享安装包，由接收者部署到自己的 Linux OOD，数据各自独立。本轮完成包与工具核对，不上传货架、不创建下载链接、不改变现有实例或平台原型。机器结果见 [分发预检](../evidence/20261227-publication-readiness.json)。

## 当前判断

Cookbook 的 `pikg-delivery` 已提供上架、货架分享和匿名下载验包流程；容器 `dapp` 属于支持的包类型。当前 0.1.1 是面向原实验节点的包，不适合原样分享为通用安装包。native 仍待平台审核与发布，首轮对外试用应以 Linux x86_64 容器版为候选，不宣称支持 Lite、ARM64 或 Windows。

已在原 OOD 对既有包重新运行离线 `check` 并读取包内 APPDOC.json：版本 0.1.1，`amd64_docker_image`，103,988,667 字节，SHA-256 `ba47b5f9f5b0c4fbdb1be4bbcd9e7c4f17b1d4575d943a3be0d4e902d3e9b520`，作者签名 not-present，权限数组为空。包内确实包含固定 `DOMAIN=https://...`，不是仅文档遗留描述。

## 发布门槛与执行顺序

2026-12-28 补充：仓库已明确自有代码采用 `AGPL-3.0-only`，第三方内容保留原许可。正式分享运行包前还须逐项完成[对应源码与许可材料清单](release-source-checklist.md)，并核对包内声明和源码获取入口；当前尚未完成，现有 0.1.1 包未重建或补装材料。下列三个功能条件与许可/源码交付条件需分别满足。

货架上架、下载分享和接收方无需人工介入的标准安装分别验收。现有分发工具可用，不代表 0.1.1 已达到同包跨 Zone 自由安装的标准。

当前实例地址和镜像冷装两个问题的正式解决路径尚未落定。平台修复/能力发布是一条路径；若应用能采用平台已经支持且经过验证的配置或产物格式，也可能满足要求，不能把两个 issue 的关闭状态本身当作唯一条件。但目前没有后者的完整证据，不承诺单靠应用侧改包即可解决。

应先确认平台负责人认可的解决路径与目标版本，再完成候选包，并在未打本地实验补丁、无预载镜像的独立 Zone 验证同一包的冷安装、实例地址、账号初始化和数据独立。使用本地原型或人工预载通过的试验只作为研发证据，不能替代此项验收。达到门槛后再上架和分享；当前保留开发者实验状态。

## 需要补齐的三个条件

| 条件 | 已有证据 | 通用试用包的验收 |
| --- | --- | --- |
| 每个实例自己的公开地址 | `prepare-pikg.py` 把 DOMAIN 写入 AppDoc container_param；运行入口要求存在该值。当前源码没有把 bash_envs 交给容器 | 同一字节的包在两个独立 Zone 使用各自真实 HTTPS 地址；客户端 API、附件和生成链接均不回到发布者实例 |
| 接收者能完成冷安装 | 原包曾遇嵌套 OCI index 导入失败，人工预载镜像后才运行；不能把升级通过当作新节点首装通过 | 在无预载镜像的独立测试环境，用正式 PIKG 入口安装并验证业务。若试用仍需人工步骤，明确列出环境限制和步骤 |
| 首次创建账号 | 镜像默认关闭注册；原实验账号由人工执行受控邀请流程创建 | 空库有明确的 owner 初始化/邀请操作，完成后回读注册/管理入口状态；包内不携带实验数据库、账号、主密码或共享 admin token |

在线回读 [#958](https://github.com/buckyos/buckyos/issues/958) 和 [#955](https://github.com/buckyos/buckyos/issues/955)，本轮仍为 open，未发现新的已发布修复结论。#958 影响同包跨 Zone 配置，不等于货架 API 不可用。可按平台正式配置能力继续，或另行设计、验证应用自身的受控初始化；不能猜域名、静默开放匿名首用户抢注，或把手改 system-config 当作正式安装功能。平台原型继续按原约定等待审核。

建议通用容器候选使用新版本，例如 0.1.2，保留原 0.1.1 字节与现有实例。本轮未修改版本、未构建候选。发布者 DID 继续表示包的来源；安装者使用自己的账号和 Zone，二者不要求同名。服务端数据落在接收方的实例目录，客户端连接接收方的地址；发布安装包不会自动迁移或共享发布者密码库。

## 可直接复用的 Cookbook 交付链路

工具入口为 Cookbook 的 `tools/pikg-delivery/cli.mjs`。`ood-upgrade.sh` 目前仅有 check/plan/upgrade/status，不是上架脚本。后续应用封装可只转发给 Cookbook，不另实现登录、App DID 登记或链接管理。

以下是候选包通过上面验收后，在发布者 OOD 的交互终端执行的模板。本轮没有执行在线命令。工具应先从已维护的 Cookbook 版本部署到该节点并核对；不要假定原实验目录的工具副本会随源仓库自动更新。

```bash
TOOL=/path/to/buckyos-app-cookbook/tools/pikg-delivery/cli.mjs
PKG=/path/to/verified-portable-trial.pikg
CFG=/path/to/private/publish.json
SHA=replace-with-verified-sha256
ARGS=("$PKG" --config "$CFG" --sha256 "$SHA")

node "$TOOL" check "${ARGS[@]}"
node "$TOOL" published "${ARGS[@]}" --auth password
```

CFG 的 zone/owner 是发布者所在 Zone 与账号，appDid 是实际包 DID；容器包的 appType 为 dapp，subpackages 为 `["amd64_docker_image"]`，无新增系统权限时 grant 为 `[]`。`serviceConfig` 仅核对包声明，不能借此注入安装参数。requireSigned 和 requireAppDid 按实际交付要求配置，分别报告包内作者签名、OOD 登记验签以及 missing/未验证，不能混为一种签名。

确认没有冲突记录后上架，回读与包摘要一致：

```bash
node "$TOOL" publish "${ARGS[@]}" --auth password --apply
node "$TOOL" published "${ARGS[@]}" --auth password
node "$TOOL" links "${ARGS[@]}" --auth password
```

上架是放入发布者 Zone 的应用货架，不自动等于进入全网公共商店。发布与创建分享是两个动作。测试链接期限应在执行时确认；下面以一天为例：

```bash
node "$TOOL" share "${ARGS[@]}" --auth password --days 1 --apply
RECEIPT=/path/to/receipt-returned-by-share.json
node "$TOOL" verify "${ARGS[@]}" --receipt "$RECEIPT"
```

正常口令由发布者在目标终端隐藏输入，使用 BuckyOS Desktop owner 登录密码，不是密码库主密码；不把口令发到聊天。回执保存在命令工作目录的 `.local/`，链接和回执保留私有，不提交到公开仓库。share 默认走原生货架链接，不自动降级为 Documents 分享。超时先回读 published/links，不盲目重复创建；撤销已下载副本不会随链接一起删除。

## 接收者验收和分发说明

1. 同一候选包的匿名下载字节数/摘要一致，并核对 AppDoc、版本和签名状态；该步骤不代表安装已成功。
2. 接收者在自己的 Linux x86_64 OOD 用自己的 owner 授权安装，回读运行版本、独立数据目录和 HTTPS 应用地址。
3. 从空库完成受控初始化，使用虚构账号与数据；用网页及一个实际客户端验证登录、写入、双向同步和附件，确认没有请求发布者的服务地址。
4. 更新后旧数据保留，备份恢复到独立实例，确认接收者能够自行维护。保留平台冷安装与配置问题的实际结果。

试用说明须列明容器/Docker 和架构要求、初始配置、备份方式、已知平台问题、手机客户端自动同步限制，以及服务端/前端来源、实验补丁和许可证材料。当前没有做过同一包的跨 Zone 空库回归，没有查询真实货架或生成分享链接，不能把已有 204 的产品验收作为这些步骤已通过的证据。

## 后续：阻塞已补充，首次初始化仅本地验证

本轮按用户授权补充 [#958](https://github.com/buckyos/buckyos/issues/958#issuecomment-8121792826) 和 [#955](https://github.com/buckyos/buckyos/issues/955#issuecomment-8121793669)，明确同包、两个独立 Zone、正式平台、无预载镜像、owner 受控初始化、数据独立和升级保留的验收；[两条评论回执](../evidence/20261227-cross-zone-issue-comments.json)逐字回读一致。

[首次账号初始化工具](first-account-initialization.md)已在独立本地目录验证原版邀请/注册/登录及收尾。它只服务本机开发验证，没有加入现有 0.1.1 PIKG、没有平台 owner UI，也没有解决实际 DOMAIN 注入或镜像冷装。新包、完整首装验收、上架和分享仍等待平台正式支持；204 本轮未连接或改动。
