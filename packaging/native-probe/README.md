# Linux native 子包离线探针

这两个 JSON 是 2026-12-27 已实测的 **封装探针**，不是已可部署的 native App 模板。合成 DID、0.0.1 版本和名称均与现有容器应用不同；没有 native 执行契约、私有运行库、签名或目标实例配置。不要运行 install/upgrade/publish。

验证使用现有 CLI/SDK 0.7.233；包中放入 0.1.1 实验镜像内未经修改的服务端，以及含 VW-CLIENT-001 修复的 Web Vault。payload 未提交 Git。服务端与容器内 SHA-256 均为 `493a8db74b01082baa7a8ce1f36294c7dd2af09e2eeb1b6d6388f4d54d3057b9`。

重跑时在独立临时工程中建立以下布局，将此处 JSON 复制进 dapp_meta。payload 使用已核对来源的文件，不读取运行实例的数据目录：

```text
<probe-root>/
  dapp_meta/app.json
  dapp_meta/pikg.json
  payload/vaultwarden       # ELF，0755
  payload/web-vault/        # 已核对的静态资源
```

从 `<probe-root>` 执行（BUCKYOS_CLI 指向已核对的 CLI 可执行文件）：

```bash
"$BUCKYOS_CLI" pikg doctor ./dapp_meta
"$BUCKYOS_CLI" pikg build ./dapp_meta
"$BUCKYOS_CLI" pikg pack ./dapp_dist
"$BUCKYOS_CLI" pikg info ./dapp_dist/vaultwarden-native-probe-0.0.1.pikg
```

doctor 不仅要退出成功，还要 healthy=true、各 checks 成功。不要从其他工程 cwd 调用：CLI 的读写路径策略可能拒绝兄弟 payload。现有产物不覆盖，另建空临时目录重跑；AppDoc 含时间，新的封包摘要可能变化，需记录该次结果。

本轮 tar.gz 回读确认 ELF 为 0755、摘要未变、304 个 Web Vault 文件（389 个归档条目含目录）存在；没有测试真实安装或宿主机启动。包的内容完整性、签名状态、目标能力和运行依赖分别判断，不能互相代替。宿主机已确认缺两项动态库，详见 [方案与证据](../../docs/linux-native-pikg-plan.md)。
