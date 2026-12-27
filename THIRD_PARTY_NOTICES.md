# 第三方许可声明

核对日期：2026-12-28。本文件区分本仓库中的源码与未来发行包携带的组件；不是完整依赖审计报告，也不表示现有实验镜像或 PIKG 已完成许可材料交付。

## 自有代码和上游代码的边界

除下列第三方内容及另有声明的文件外，本仓库自有代码采用 `AGPL-3.0-only`，见 [LICENSE](LICENSE)。版权归相应作者所有。已有上游版权、许可和归属声明继续有效，不因本仓库添加许可证而被替换。

包含上游代码的补丁和适配文件按下表许可提供；对这些上游文件的本项目修改也沿用相应许可。通用许可文本中的示例版权行不是对上游作品的版权认领。第三方独立程序与本项目一起打包，不因此改用本项目许可证。

## 本仓库包含的上游内容

| 文件或范围 | 来源和归属 | 适用许可及保留材料 |
| --- | --- | --- |
| `patches/web-vault-signalr-retry.patch`；`container/patch-web-vault-retry.sh`（含上游编译代码片段及对应修改） | Bitwarden 客户端的 `libs/common/src/platform/server-notifications/internal/signalr-connection.service.ts`；Bitwarden 及原作者/贡献者 | GPLv3；见 [GPL 文本](LICENSES/GPL-3.0.txt)和[上游许可/商标说明原文](LICENSES/Bitwarden-NOTICE.txt)。补丁来源与源码摘要见[补丁说明](patches/web-vault-signalr-retry.md) |
| 已提交的 `patches/buckyos-*.patch`，但不含下列 WebSDK 补丁；源自 BuckyOS 的 PIKG 模板片段 | [BuckyOS](https://github.com/buckyos/buckyos) 及其贡献者 | `AGPL-3.0-only`；见本仓库 [LICENSE](LICENSE)及[上游 NOTICE](https://github.com/buckyos/buckyos/blob/main/NOTICE)。候选补丁不是平台已发布实现 |
| `patches/buckyos-websdk-native-capabilities.patch` | [buckyos-websdk](https://github.com/buckyos/buckyos-websdk)；BuckyOS Core Dev Team 及原作者/贡献者 | Apache-2.0；见 [Apache 文本](LICENSES/Apache-2.0.txt)和[上游 NOTICE 原文](LICENSES/buckyos-websdk-NOTICE.txt)，保留其中对历史 MIT 来源部分的声明 |
| `patches/cookbook-auth-error.patch` | [buckyos-app-cookbook](https://github.com/lurenpluto/buckyos-app-cookbook) 及原作者/贡献者 | AGPLv3；见[上游 LICENSE](https://github.com/lurenpluto/buckyos-app-cookbook/blob/main/LICENSE)。本仓库 [LICENSE](LICENSE)提供同一 AGPLv3 条款文本 |

测试会从指定上游镜像临时提取客户端源码及编译文件，完整客户端源码没有随本仓库提交。临时提取不改变其许可，也不能代替发行时需要提供的对应源码。

## 镜像和 native 包涉及的组件

| 组件 | 当前使用方式 | 上游许可与发行边界 |
| --- | --- | --- |
| Vaultwarden 1.38.0 | [Dockerfile](container/Dockerfile)引用固定摘要的 `ghcr.io/dani-garcia/vaultwarden:1.38.0`；native 实验提取其可执行文件 | [Cargo 声明](https://github.com/dani-garcia/vaultwarden/blob/1.38.0/Cargo.toml)为 `AGPL-3.0-only`，[许可文本](https://github.com/dani-garcia/vaultwarden/blob/1.38.0/LICENSE.txt)。当前未修改后端可执行文件；重新分发仍须按许可提供相应材料 |
| Web Vault 2026.11.5 | 上游镜像携带，实验应用 VW-CLIENT-001；不是本项目独立开发的前端 | 来自 [Vaultwarden Web Vault 构建项目](https://github.com/dani-garcia/bw_web_builds)对 Bitwarden Web 客户端的适配；构建项目的 [LICENSE](https://github.com/dani-garcia/bw_web_builds/blob/master/LICENSE.txt)及客户端默认许可为 GPLv3。须保留实际发行版本的声明、上游补丁和本项目修改 |
| 容器基础系统、Rust/前端依赖、native 私有运行库 | 由上游镜像、构建过程或本地 native 装配带入 | 各自原许可；尚未完成全部组件与对应源码核对。不能将其统一标为 AGPL，也不能只凭 ELF/ABI 装载通过声明许可材料完整 |

上述上游链接用于核对来源，不是本项目对完整对应源码已经交付的承诺；具体发行版本必须保存自己的来源记录、材料和可用的获取入口，见[发行前清单](docs/release-source-checklist.md)。

## Bitwarden 的许可例外和名称使用

[Bitwarden 客户端的上游声明](https://github.com/bitwarden/clients/blob/main/LICENSE.txt)规定：默认 GPLv3，文件头另有声明的除外；`bitwarden_license/` 使用单独的 Bitwarden License。当前客户端补丁不涉及该目录，本项目也未从该目录引入源码。本声明不授予使用或重新分发该目录代码的额外权利；发行包仍须核对实际包含的内容。

本项目是独立的 BuckyOS 集成实验，不代表 Bitwarden 或 Vaultwarden 官方产品。开源许可不授予额外的商标、服务标记或徽标权利，保留上游名称用于说明来源；具体使用遵循相应权利人的规则。

## 本次保存的许可文本来源

以下 Git blob 标识仅用于核对许可文本，不是新增 Git 构建依赖或版本锁定。

| 本地文件 | 核对来源 | 上游 Git blob |
| --- | --- | --- |
| [LICENSE](LICENSE) | Vaultwarden 1.38.0 的 `LICENSE.txt`，完整 AGPLv3 标准文本 | `0ad25db4bd1d86c452db3f9602ccdbe172438f52` |
| [GPL-3.0.txt](LICENSES/GPL-3.0.txt) | Bitwarden clients `main` 的 `LICENSE_GPL.txt` | `30ace6a87310f143f38bc99a5b22a0f6ae231718` |
| [Bitwarden-NOTICE.txt](LICENSES/Bitwarden-NOTICE.txt) | Bitwarden clients `main` 的 `LICENSE.txt` | `8ad59f788b3687397bbabc374591e8f7d12ae091` |
| [Apache-2.0.txt](LICENSES/Apache-2.0.txt) | buckyos-websdk `main` 的 `LICENSE` | `d645695673349e3947e8e5ae42332d0ac3164cd7` |
| [buckyos-websdk-NOTICE.txt](LICENSES/buckyos-websdk-NOTICE.txt) | buckyos-websdk `main` 的 `NOTICE` | `0ae5af9df0a4a10f8a7d5a04450f2540bdd7c109` |
