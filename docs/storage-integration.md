# Vaultwarden 数据位置与 BuckyOS 存储适配

2026-12-27。仅核对既有容器实例和当前源码，不改变挂载、配置、平台原型或部署。真实用户、域名、完整实例路径及图片保存在私有证据中；下文使用占位符。iOS 附件结果见 [验收记录](ios-client-validation.md)和[机器回执](../evidence/20261227-ios-client-validation.json)。

## 当前实际落盘

| 层 | 本轮核对 |
| --- | --- |
| OOD 宿主 | `$BUCKYOS_ROOT/data/home/<owner>/.local/share/<appid>/`；目标运行根为 `/opt/buckyos` |
| 容器 | 同路径的读写 bind mount，注入 `BUCKYOS_DATA_DIR` |
| Vaultwarden 进程 | `DATA_FOLDER` 与 `BUCKYOS_DATA_DIR`、实际 bind mount 目标完全一致 |
| 上游默认 `/data` | 镜像另外创建匿名卷，本轮确认为空；不是实际业务数据目录，保留不清理 |
| 临时挂载 | 容器 `/tmp` 对应宿主 `/tmp/buckyos/<owner>/<appid>/` |

适配入口是 `container/buckyos-entrypoint.sh`：要求平台提供 `BUCKYOS_DATA_DIR`，创建目录，执行 `export DATA_FOLDER="$BUCKYOS_DATA_DIR"`，再运行上游 `/start.sh`。因此不能仅查看镜像默认 `/data` 或 Docker Config.Env 中是否有 DATA_FOLDER 来推断真实数据位置，本轮另核对了运行进程的两个路径环境变量。

当前目录内容：

| 文件或目录 | 应用语义与处理 |
| --- | --- |
| `db.sqlite3` | 账号、设备、密码库条目及附件索引等；由 Vaultwarden 维护 schema |
| `db.sqlite3-wal`、`db.sqlite3-shm` | SQLite 运行旁文件；运行时不可只复制主库当作一致备份 |
| `attachments/` | 附件密文，当前三个文件，必须与数据库索引一起保留和恢复 |
| `rsa_key.pem` | Vaultwarden 应用签名材料；随应用备份保留，不是用户密码库主密码 |
| `icon_cache/` | 可重建站点图标缓存，目前随 DATA_FOLDER 放在兼容目录内 |
| `tmp/` | 上游临时上传目录，目前也在兼容目录内；不是容器另挂的 `/tmp` |

没有 `config.json` 或 `sends/`。这描述当前实例，不代表以后不会出现；如启用管理配置或 Sends，应重新核对备份范围。本轮在线备份包含数据库、引用附件及应用签名文件，排除缓存和临时文件；新的三附件快照已检查完整性和采集稳定性，尚未独立恢复。

## 平台管位置，应用管格式

这是 BuckyOS 为传统应用保留的兼容数据目录，符合当前默认路径与生命周期模型。一个 owner 安装的应用实例拥有该目录；Vaultwarden 内部多个账号会共用它的数据库和附件树，不会自动变成每个 Zone 成员一份目录。Zone 身份与密码库账号、组织权限继续分开。

第三方应用的数据不是完全不可控：可以通过其环境变量、参数或配置决定存储位置，同时维持原有数据库格式、迁移和认证协议。平台负责提供目录、权限和实例生命周期；不能仅凭挂载就替应用理解表结构、协调数据库与附件的一致性，或保证新版迁移后的旧版程序能直接回滚。

当前 BuckyOS 源码明确区分兼容文件系统目录与新应用的 RDB、NamedStore、对象桶。此 Vaultwarden 未接入受管 RDB 或对象桶；把一个 SQLite 文件移到 RDB 目录也不等于注册了数据库实例、版本契约和升级机制。

## 可选的适配层次

| 方式 | 对应用的要求 | 本实验状态 |
| --- | --- | --- |
| 环境变量/启动参数 + 平台默认持久目录 | 应用支持自定义数据路径；容器由平台 bind mount | 当前采用，已验证重建、升级、附件和备份 |
| 声明容器内固定路径的挂载 | 应用不能改路径时，包声明需求，安装配置选择 Zone 路径及权限 | 当前源码有 data/external/cache 挂载机制；此实例未另做该方案回归 |
| Linux native 指向受管目录 | 不依赖 Docker，启动适配器传递路径；身份、权限、隔离及生命周期仍要受平台管理 | 本地原型已有实验，目标 OOD 等待 #769 设计审核和正式版本 |
| 接入 RDB/对象桶或兼容后端 | 适配 schema/存储接口、授权、迁移、配额与回收；可能用已支持的协议后端，也可能需要源码适配 | 未在当前部署验证，不能由 mount 自动获得 |

上游当前 main 的 `.env.template` 还列有分目录配置、外部数据库，以及需构建特性的 S3 路径。它们说明适配不只限于 Docker；但 main 的能力不等于本实验 1.38.0 镜像已启用对应特性，也不证明能直接接 BuckyOS S3/RDB。若考虑该路线，应先验明版本、构建特性、接口与鉴权，再设计数据迁移。本轮不引入依赖或修改存储实现。

## 分布式能力和后续建议

本实例的数据现在实际在一台 OOD 的磁盘上。SN 解决可达性，不复制业务数据；bind mount 解决容器重建后的持久化，不提供跨 OOD 复制、主备接管或多写者协调。当前源码文档也明确：多节点目录各自独立，实例换节点时数据不会自动迁移；DCFS、分布式 RDB 等仍列为规划。

建议保持当前兼容接入，先把生命周期契约补全：

1. **数据分类及清单**：区分业务数据、密钥/配置、缓存、临时文件和备份产物；镜像隐式卷必须有明确归属。对应已有 [#978](https://github.com/buckyos/buckyos/issues/978)，本轮确认 `/data` 为空，不代表所有匿名卷都可删除。
2. **配置与权限**：持久路径、缓存路径和必要配置可受控注入，按平台运行身份授权。对应 [#958](https://github.com/buckyos/buckyos/issues/958) 与 [#769](https://github.com/buckyos/buckyos/issues/769)。图标缓存/上传临时目录后续可评估用上游配置分离，当前没有移动。
3. **一致性备份与恢复**：平台管理任务、目标和保留策略，应用适配器负责数据库与附件的一致快照及恢复检查。当前实验脚本是专用夹具，不是平台通用能力。继续跟踪 BKO-VW-005；新图片快照的独立恢复是下一项可验收工作。
4. **单写迁移和版本回滚**：先建立备份清单、来源版本、恢复验收和唯一写入者约束，再讨论备用 OOD。不能直接同步活动 SQLite/WAL 目录并让两个服务同时写，也不能把程序包回滚当作 schema 自动回滚。

以上是保留待讨论的设计输入，未向外部新增 issue/comment，也未实施新的平台接口。

## 核对来源

- 实机：Docker mounts、运行进程 DATA_FOLDER/BUCKYOS_DATA_DIR、只读 SQLite 检查、附件文件大小与私有快照摘要，见本轮回执。
- 实验：`container/buckyos-entrypoint.sh`、`scripts/capture-lab-backup.py`。
- 本地 BuckyOS HEAD `91eab6aafc47bc3d38d311bb2619c3669e14c443`，含保留中的 native 原型；本轮未改动。核对 `src/kernel/node_daemon/src/app_loader.rs` 的 app_data_dir/default_volume_mounts/declared_mounts，以及 `src/kernel/buckyos-api/src/app_lifecycle.rs` 的实例路径。
- BuckyOS 当前文档：`sdk/zh_CN/app-port-existing.md`、`doc/zh_CN/kernel-storage.md`、`design/path_usage.md`。这些源码/设计描述不能代替目标 OOD 的功能验收；实际目录另有实机证据。
- [Vaultwarden 数据路径配置](https://github.com/dani-garcia/vaultwarden/blob/main/.env.template)、[上游备份说明](https://github.com/dani-garcia/vaultwarden/wiki/Backing-up-your-vault)。
