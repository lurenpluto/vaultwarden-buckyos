# Linux native 本地实验包

版本 0.0.2，合成 App DID 与容器版不同；不用于公开发布或直接装到 204。`host_native` 需要本轮未发布的平台与 SDK 配套变更，运行契约见 BuckyOS `sdk/zh_CN/app-native-linux.md`。

在新的私有实验目录下准备 `dapp_meta/` 与 `package/`：把这里的 app.json、pikg.json 放到 dapp_meta，把 entrypoint.sh、buckyos_native.json 放到 package。复制已审计镜像提取的 vaultwarden 与 web-vault；保留执行位。缺少的动态库放 package/lib，不改系统 ldconfig。然后使用带 req_capbilities 修复的 CLI 执行现有 pikg doctor/build/pack/info。

本次只从本地缓存的 0.1.1-amd64 镜像提取 libmariadb.so.3，其他动态库由开发宿主提供；因此产物只对本机已验证的 ABI 成立，不是完整可移植 Linux 发行包。进入独立 OOD 前需重新核对 glibc、libpq 和传递依赖及随包许可证，不能直接把此次依赖结果外推到 204。

入口使用平台端口，监听 127.0.0.1；DATA_FOLDER、Web Vault、临时目录均与容器版分离，注册和邀请关闭，不设置 admin token。本地 DOMAIN 使用 http://localhost:<分配端口>；外网实例配置尚待独立环境验证。入口不运行 Docker，服务端 ELF 未修改。

真实启动测试在 BuckyOS 的 `test_app_loader::native_binary_vaultwarden_smoke`；先用普通用户 cargo test --no-run 构建，再仅对这个已编译测试使用 sudo，显式设置 NATIVE_VAULTWARDEN_PACKAGE 指向私有包目录。它创建临时空数据库，检查网页、API 401、SQLite 完整性、停止和重启，退出清理。隔离反例使用 native_binary_isolation_and_lifecycle；它只用虚构数据和 nobody 账户，不改账户数据库。

测试夹具覆盖包定位、节点设置和目录根，没有运行真实安装任务；不能把测试成功写成已通过 owner install、204 或 SN 验收。
