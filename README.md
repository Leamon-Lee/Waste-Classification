# Waste Classification

课程资料位于 `resources/`。原项目 [EcoVision](https://github.com/Lucas-Qh-Lai/EcoVision) 作为子模块保留，Docker 部署改动保存在 `docker.patch`。

## 首次克隆并启动

安装 Git 和 Docker Desktop 后执行以下命令。补丁只需在新克隆的子模块中应用一次。

```sh
git clone --recurse-submodules https://github.com/Leamon-Lee/Waste-Classification.git
cd Waste-Classification/Project/EcoVision
git apply ../../docker.patch
docker compose up -d --build
```

首次运行会下载模型。等待容器状态变为 healthy 后，打开 http://127.0.0.1:8765 。

在 `Project/EcoVision` 中执行 `docker compose down` 停止服务，执行 `docker compose up -d` 再次启动。识别记录保存在 Docker 数据卷中。
