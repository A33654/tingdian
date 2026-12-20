# 听点 TINGDIAN 部署指南

本文档对应单机全栈部署：Docker 运行 Python 应用，Caddy 负责 HTTPS、反向代理和请求体大小限制。上传材料、复盘记录、课程目录统一保存在宿主机的 `./data` 目录。

## 1. 服务器准备

推荐配置：

- Ubuntu 24.04
- 2 核 2G 内存起步
- 系统盘 40GB 以上，另按上传量预留数据盘
- 安全组只开放 `22`、`80`、`443`；不要开放 `4173`

如服务器位于中国大陆并绑定域名，通常需要先完成 ICP 备案，具体按云厂商和管局当前要求执行。暂时不想等待备案时，可以先使用中国香港或新加坡节点做内测。

## 2. DNS 与服务器初始化

将域名的 `A` 记录指向服务器公网 IP，例如：

```text
tingdian.example.com  A  203.0.113.10
```

登录服务器，安装 Docker Engine 和 Compose 插件，然后确认：

```bash
docker --version
docker compose version
```

## 3. 获取项目并配置环境变量

```bash
sudo mkdir -p /opt/tingdian
sudo chown "$USER:$USER" /opt/tingdian
git clone <your-repository-url> /opt/tingdian
cd /opt/tingdian
cp .env.example .env
```

编辑 `.env`：

```dotenv
DOMAIN=tingdian.example.com
APP_UID=1000
APP_GID=1000
TINGDIAN_ALLOW_EXTERNAL_AI=0
TINGDIAN_AUTH_MODE=token
TINGDIAN_ACCESS_TOKEN=请替换为足够长的随机口令
```

`TINGDIAN_ALLOW_EXTERNAL_AI=0` 时，上传材料只使用本地 CMU 词典、规则对齐和规则解题补全，不会向外部 AI 发送内容。确认需要启用 OpenAI 词级转写或 DeepSeek 解题增强时，再设置为 `1`，并在未纳入 Git 的 `.env` 中配置对应 API Key。

W3 词级对齐默认使用本地 `faster-whisper`（`base.en`、CPU int8），不依赖外部 AI 开关。Docker 构建会从 `requirements.txt` 安装依赖；容器首次处理新上传音频时会下载约 145MB 模型，建议给 `app` 容器至少 2GB 内存并保留模型缓存。中国大陆服务器如访问 HuggingFace 不稳定，可在 `.env` 设置 `HF_ENDPOINT=https://hf-mirror.com`；模型下载或解码失败会自动回退句界估算，不影响上传主流程。内置 24 份材料已经预对齐，无需下载模型即可直接练习和生成声学证据。

在服务器运行 `id` 查看当前用户 UID/GID，并确保 `./data` 目录归属该用户：

```bash
id
sudo chown -R "$(id -u):$(id -g)" data
```

## 4. 检查配置并启动

```bash
docker compose config
docker compose build app
docker compose up -d
docker compose ps
```

正常状态应为：

- `app`：`healthy`
- `caddy`：`running`

查看日志：

```bash
docker compose logs -f --tail=100 app caddy
```

Caddy 会根据 `DOMAIN` 自动申请并续期 HTTPS 证书。确认 DNS 已解析到服务器且 80/443 可访问后再启动，否则证书申请会失败。

## 5. 上线验证

本机执行：

```bash
curl -fsS https://tingdian.example.com/api/health
curl -fsS https://tingdian.example.com/api/papers
curl -fsS https://tingdian.example.com/api/materials
```

还需要在浏览器中完成以下验证：

1. 打开材料库，确认能看到整套试卷与专项材料。
2. 进入四级全真模考，开始播放并确认 8 段音频能按顺序自动衔接。
3. 上传一份音频、原文和题目，确认上传成功并出现在“我的上传”。
4. 拖动音频进度，确认 Range 跳转正常。
5. 完成一次模考并确认复盘记录出现。
6. 执行 `docker compose restart`，确认上传材料、试卷和复盘记录仍然存在。

## 6. 数据备份

所有动态数据都在 `./data`，建议每天备份：

```bash
mkdir -p backups
tar -czf "backups/tingdian-data-$(date +%F-%H%M).tar.gz" data
```

保留最近 7–14 天的备份，并定期把备份复制到另一台服务器或对象存储。恢复时先停止服务：

```bash
docker compose stop
tar -xzf backups/tingdian-data-YYYY-MM-DD-HHMM.tar.gz
docker compose start
```

## 7. 更新与回滚

更新代码：

```bash
git pull
docker compose up -d --build
docker compose ps
```

更新前先备份 `data/`，并记录当前提交：

```bash
git rev-parse HEAD
```

需要回滚代码时，切回旧提交后重新构建；`data/` 不属于 Git，不会随代码回滚被覆盖。

## 8. 运行监控

- 健康检查：`GET /api/health`
- 监控磁盘使用率，尤其是 `/opt/tingdian/data/uploads`
- 查看容器资源：`docker stats`
- 设置日志轮转或接入云日志服务
- 定期清理无用的上传文件并保留备份

## 9. 正式公开前

当前部署适合演示和小范围内测。对任意公众开放前，仍建议继续完成：

- 账号、邀请码或访问控制
- 上传配额、接口限流和防滥用
- 对象存储，避免音频全部挤在服务器磁盘
- PostgreSQL 或 SQLite 数据层
- FastAPI + Uvicorn 或 Flask + Gunicorn 等生产 Web 服务
- 隐私说明、用户数据删除和素材版权管理

当前 `data/` 中除上传材料和复盘外，还包含 `events.jsonl`、`review_cards.json`、备考计划 `plans.json` 与可重建的诊断缓存 `diagnosis_cache.json`。备份时应整体备份 `data/`，不要只备份 `uploads/`。

事件日志会按条数自动压缩归档到 `data/event_archive/`。可通过 `.env` 调整 `TINGDIAN_EVENT_MAX_LINES`、`TINGDIAN_EVENT_MAX_ARCHIVES` 与 `TINGDIAN_PROFILE_WINDOW_DAYS`。当前匿名 `learnerId` 只做数据隔离，不代替正式账号鉴权。

公开测试时设置 `TINGDIAN_AUTH_MODE=token` 和随机 `TINGDIAN_ACCESS_TOKEN` 可启用访问口令门禁；它用于阻止未授权访问全部业务 API，但仍不是完整账号体系。

`http.server` 只适合当前内测规模，应始终放在 Caddy 反向代理后面，不直接暴露到公网。
