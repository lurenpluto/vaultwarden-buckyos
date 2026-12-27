# 待提交草稿 D

目标：`buckyos/buckyos`；实机确认 Bug，建议 P2。标题：**[Bug][node-daemon] 镜像声明的匿名卷在应用重建后失去实例归属与回收路径**。

## 实机复现

Linux x86_64 实验 OOD，BuckyOS 0.7.1，安装构建 `a8b04f04c17c7b966fdadc5113c0bf2685887cb4`，CLI 0.7.233，Vaultwarden 1.38.0。应用通过正式容器 PIKG 安装，业务数据使用受管 bind，镜像仍声明 `VOLUME /data`。

1. 在隔离应用中用虚构账号、条目与附件，记录容器镜像、实际挂载及卷 ID。
2. 只停止该实验容器，让平台按期望状态自动重建，不中断其他 App。
3. 约 5.26 秒恢复，镜像和持久 bind 不变，重新登录与附件读取通过。
4. 旧匿名卷仍存在，引用容器数为 0，内容为空；证据保存后仅删除已确认空且无引用的那个实验卷。

这证明重建遗留，不证明数据丢失，也未覆盖该实例卸载 retain/delete 的卷语义。其他有内容的卷不可按本例直接删除。

## 源码与建议

源码核对基线 `a99e27235`：`app_loader.rs::remove_current_docker_container` 使用 `docker rm -f`；实例卸载处理已知命名卷，但镜像自动创建的匿名卷未见同等归属/处置记录。

- 安装/部署时识别镜像声明的 VOLUME，与受管目录/卷映射对应；将实际创建卷纳入实例清单，或显式要求应用声明该存储用途。
- 重建/升级复用需要保留的数据；缓存/临时卷按合同回收，不能为消除空卷现象全局增加 `docker rm -v` 或 `volume prune`。
- retain/delete、失败中断和重装须给出一致结果及可核对回执，不误删共享卷、bind 数据或其他实例卷。
- 分别测试空匿名卷、有数据匿名卷、已声明持久卷、相同镜像多实例和连续重建；核对卷归属、内容保留及实际磁盘回收。

此项与 [#955](https://github.com/buckyos/buckyos/issues/955) 的镜像解析/装载不同；预载镜像不能解决卷生命周期。未修改平台回收实现。

附件：[机器证据](../../evidence/20261226-product-validation.json)的 lifecycle/orphan_volumes、[产品验证](../product-validation.md)、[平台记录](../platform-findings.md)。
