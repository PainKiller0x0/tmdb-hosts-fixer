# 🎬 Emby-Hosts-Fixer (TMDB Edition)

[![Docker Pulls](https://img.shields.io/docker/pulls/your-username/tmdb-hosts-fixer)](https://hub.docker.com/r/your-username/tmdb-hosts-fixer)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9--slim-yellow.svg)](Dockerfile)

**[🇨🇳 中文说明](#-中文说明-cn) | [🇺🇸 English Instructions](#-english-instructions-en)**

---

## 🇨🇳 中文说明 (CN)

**专为解决国内网络环境下（如腾讯云、阿里云、家庭宽带）Emby/Plex/Jellyfin 无法刮削 TMDB 元数据、图片加载失败的问题。**

### ⚠️ 核心痛点
在国内使用 Emby 等媒体服务器时，经常遇到：
* TMDB 连接超时 (Connection Timeout)
* 演员图片、海报无法下载
* DNS 污染导致解析到不可用的 IP

### ✨ 功能特性
1.  **⚡ 自动竞速**：内置/自定义优质 Cloudfront IP 池，每 15 分钟自动进行 TCP 延迟测试，筛选出当前网络环境下**最快、最稳**的 IP。
2.  **🛡️ 安全写入**：通过 `[TMDB-FIXER-START]` 标记操作 `/etc/hosts`，**绝对不覆盖**用户原有的 hosts 配置，只修改属于 TMDB 的部分。
3.  **🔧 灵活配置**：支持挂载外部 `ip_list.txt`，你可以随时添加自己收集的优选 IP。
4.  **🐳 极简部署**：基于 Python Slim 镜像，体积小，零依赖，开箱即用。

### 🚀 快速开始 (Docker Compose)

这是最推荐的部署方式。

1. 创建 `docker-compose.yml` 文件：

```yaml
version: '3.8'
services:
  tmdb-fixer:
    # 请替换为你的镜像名，或直接构建
    image: your-username/tmdb-hosts-fixer:latest 
    container_name: tmdb-hosts-fixer
    restart: always
    environment:
      - TZ=Asia/Shanghai
    volumes:
      # ⚠️ 必须：映射宿主机 hosts 文件，赋予修改权限
      - /etc/hosts:/etc/hosts
      # (可选) 如果你想用自己的 IP 列表，取消下面注释并创建文件
      # - ./ip_list.txt:/app/ip_list.txt