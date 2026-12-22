# GreenEye 微信原生小程序

在微信开发者工具中导入本目录，入口为 `app.json`。无需构建 npm。Web 端和小程序使用同一个 FastAPI 服务、分类模型与统计库。

## 本地运行

1. 在 GreenEye 根目录使用已安装项目依赖的 Python 环境运行 `python -m uvicorn server:app --host 127.0.0.1 --port 8765`。已有服务可直接复用。若使用 Docker，可运行 `docker compose up --build`。
2. 访问 [健康检查](http://127.0.0.1:8765/api/health)。确认 `classifier_loaded` 为 true。模型首次加载可能需要下载权重。
3. 导入 `frontend/miniprogram` 目录，选择测试号或填写自己的 AppID。项目中的 `touristappid` 为占位值。仅在本地模拟器调试 HTTP 回环地址时，在开发者工具的项目本地设置中勾选「不校验合法域名、web-view（业务域名）、TLS 版本以及 HTTPS 证书」。
4. 点击相册选择一张照片，或在支持摄像头的设备上授权取景。识别时图片会发给配置的服务。自动识别在上次请求完成 3 秒后再拍摄，切页、进入后台或出错会停止。

## 真机与上线

- 将 `config.js` 的 `baseURL` 换为设备可访问的 HTTPS 服务地址，末尾不带斜杠。手机的 127.0.0.1 指向手机自身。Docker 默认只绑定本机，可在服务器上由 HTTPS 反向代理转发到 127.0.0.1:8765。代理需允许超过 10 MiB 的 JSON 请求体。
- 配置正式 AppID 和 request 合法域名，开启域名校验，按实际用途配置相机、选取图片相关隐私声明及授权。发布前真机检查相机拒绝后恢复、系统拍照与相册返回、自动识别、切后台、双语及深浅色。
- 现有统计是全服务共享的，未做用户隔离。公网部署前应限制访问范围，尤其是原后端的明细导出接口。小程序只读取汇总数据。网页和小程序各自保存本地历史，无法互相读取。
- 首页显示今天和近 365 天统计，每 30 秒刷新。服务端从 5% 起记入统计，本机仅保存置信度达到 50% 的最近 50 条，不保存原图。统计页上榜数受服务端 Top 20 限制。
- 默认使用英文，支持切换中文。物品名称、投放建议与统计分类随界面切换，错误提示统一为英文。统计环图使用原生 Canvas 2D，趋势图可横向滚动。标签栏图标取自 Lucide，许可见 icons/LICENSE。

## 维护与测试

以下命令在 GreenEye 根目录执行。

- 更新 data/guides.json 和 data/translations.json 后运行 `node frontend/miniprogram/tests/sync-guide.js`，同步离线指南。
- `node frontend/miniprogram/tests/frontend.js` 测试小程序逻辑，使用模拟的微信 API。安装 miniprogram-compiler 并设置环境变量 COMPILE=1 可同时检查模板渲染。
- `uv run --isolated --no-project --with-requirements backend/requirements-test.txt python -B -m pytest backend/tests` 使用临时 SQLite 数据库及固定模型输出验证真实路由。不会启动真实模型。
