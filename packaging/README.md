# 进入 BuckyOS 的打包入口

复用 `buckyos/test/app_installer_test/pikg_samples/docker/` 的元数据结构。目标 OOD 配套 CLI/SDK 0.7.233 已生成并验证 0.1.0 与 0.1.1 PIKG；当前模板默认 0.1.1，包含 VW-CLIENT-001 修复，已完成正式升级。源模板不含真实部署身份，生成的包是节点专用私有产物。

## 准备

先明确发布者 DID、目标 owner/Zone、应用 Host 和最终 HTTPS URL。发布者身份与安装用户是不同概念，不从主机用户名猜测。

```bash
python3 scripts/prepare-pikg.py --owner did:bns:alice \
  --domain https://vaultwarden-lab.alice.example.test
BUCKYOS_CLI=/path/to/buckyos ./scripts/build-pikg.sh
```

示例身份和域名必须替换为实际值。脚本依次执行 doctor/build/pack/info，配置存在时拒绝覆盖；已交付的同版本包不要重新生成不同内容。记录 CLI/SDK 版本、包摘要及作者签名状态。

本机 Docker socket 需要 sudo，而 CLI 的 LocalDockerClient 直接调用 docker。build-pikg.sh 先尝试普通 Docker；仅遇到 permission denied 时，为此次进程提供临时 docker 包装器，仅把 Docker 命令交给 sudo -n，结束后删除。Node/CLI、元数据和包仍由普通用户运行和写入。该路径已实测成功，不需要修改用户组或以 root 运行整套脚本。

## 配置和入口

- 入口名 `www`，HTTP `inner_port=8080`，单实例 `single`。
- 首次安装提示 `allow_guest=true`，为了让 Bitwarden 客户端使用应用自身认证；安装后核对实际访问范围。
- 入口脚本强制使用 `BUCKYOS_DATA_DIR`，避免不小心写到上游 `/data`。
- 镜像默认关闭自助注册。创建实验账号时需显式、暂时开启或使用已配置的邀请流程，完成后恢复；不要预置真实账号或密码。
- 生成脚本把实际 HTTPS origin 写入 AppDoc 的 `service_config_tips.container_param`：`-e DOMAIN=...`。它属于包内容，会进入安装风险确认；当前没有借助 Cookbook 配置实现独立的安装期变量注入。`serviceConfig` 只核对 AppDoc，不能把它当作设置接口。
- 默认应用名为 vaultwarden-lab；最终域名以安装计划与网关分配为准。出现名称冲突时不能继续假定这个前缀可用。本轮该前缀在节点现有路由中未占用，但尚未取得安装计划。
- 不填 `sdk_version`，因为 Vaultwarden 不使用 BuckyOS SDK；不请求系统 API 权限，不关闭 Vaultwarden 原有认证。
- 不将凭据放进 `container_param`、镜像 ENV 或本目录的模板。

## 安装与记录

复用 Cookbook 的 pikg-delivery，内部使用正式 app fetch / app install --plan。目标已选定，节点私有目录已准备包和交付脚本；安装等待 owner 在目标终端认证。详见 [OOD 交付步骤](../docs/ood-delivery.md)。

参考：[移植已有应用](https://github.com/buckyos/buckyos/blob/main/sdk/zh_CN/app-port-existing.md)、[PIKG Docker 样例](https://github.com/buckyos/buckyos/blob/main/test/app_installer_test/pikg_samples/docker/dapp_meta/app.json)。


## 0.1.1 与已有交付物并存

已有 0.1.0 元数据和包保留。新版本使用独立私有工作目录，避免覆盖历史包：

```bash
python3 scripts/prepare-pikg.py --owner did:bns:alice \
  --domain https://vaultwarden-lab.alice.example.test \
  --project-dir ./private/package-0.1.1
BUCKYOS_CLI=/path/to/buckyos ./scripts/build-pikg.sh ./private/package-0.1.1
```

先构建本版本镜像。build-pikg.sh 从元数据读取包名，目标包存在即拒绝覆盖。实验目标上的 ood-upgrade.sh 固定使用已验过摘要的 0.1.1 包及私有配置，支持 check/plan/upgrade/status；无参数只做离线 check。upgrade 通过正式 owner 密码认证并提交，密码只在 OOD 终端输入。不要用该升级脚本冒充首装。

本次仍因 BKO-VW-008 先人工预载包内镜像，未修复平台加载器。详细验收见 [修复与升级记录](../docs/client-retry-fix.md)。
