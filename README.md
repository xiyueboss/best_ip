# best_ip

每月自动同步的 Cloudflare 优选 IP 与数据中心坐标数据集，通过 jsDelivr / raw 链接提供稳定端点，可直接被任何程序拉取，无需自行部署测速脚本。

![Last Sync](https://img.shields.io/github/last-commit/xiyueboss/best_ip/main?label=last%20sync)
![Size](https://img.shields.io/github/repo-size/xiyueboss/best_ip)

## 数据集

| 文件 | 内容 | 规模 | 格式 |
|---|---|---|---|
| `ips-v4` | Cloudflare IPv4 优选 IP 列表 | ~7174 行 | 每行一个 IP |
| `ips-v6` | Cloudflare IPv6 优选 IP 列表 | ~840 行 | 每行一个 IPv6（/48） |
| `locations` | Cloudflare 数据中心坐标表 | ~311 条 | 紧凑单行 JSON |

**结构说明**

- `ips-v4` 前置合并了 `xy_v4` 中收集的 **1218 条未公告段**（官方公告差集），随后是官方 15 个聚合段展开的全部 `/24`，整体随机洗牌
- `ips-v6` 由官方 7 个聚合段抽样生成，每段采样 120 个 `/48`
- `locations` 字段：`iata` / `lat` / `lon` / `cca2` / `region` / `city`

## 数据来源

全部官方一手数据，无第三方转载：

| 文件 | 来源 |
|---|---|
| `ips-v4` / `ips-v6` | `https://api.cloudflare.com/client/v4/ips`（官方 API 端点） |
| `locations` | `https://speed.cloudflare.com/locations`（官方 speed 端点） |
| 未公告 v4 段 | 仓库内 `xy_v4`（人工维护的官方公告差集） |

## 自动更新

由 `.github/workflows/sync.yml` 驱动，**每月 1 号 UTC 04:00（北京时间 12:00）**自动运行：

1. 拉取官方 ips API + speed locations
2. 展开聚合段、合并 `xy_v4` 前置、随机洗牌
3. 数量校验（防止官方接口返回残缺数据，校验失败则中止提交）
4. 提交 commit，jsDelivr 约 12 小时后自动刷新

即便官方数据未变化，workflow 也会每月产生一次空提交以保活定时任务。

## 调用方式

**jsDelivr（推荐，国内可访问、自带 CDN）**

```text
https://cdn.jsdelivr.net/gh/xiyueboss/best_ip@main/ips-v4
https://cdn.jsdelivr.net/gh/xiyueboss/best_ip@main/ips-v6
https://cdn.jsdelivr.net/gh/xiyueboss/best_ip@main/locations
```

**raw.githubusercontent（适合服务器 / CI）**

```text
https://raw.githubusercontent.com/xiyueboss/best_ip/main/ips-v4
https://raw.githubusercontent.com/xiyueboss/best_ip/main/ips-v6
https://raw.githubusercontent.com/xiyueboss/best_ip/main/locations
```

**Python 示例**

```python
import requests

V4 = requests.get("https://cdn.jsdelivr.net/gh/xiyueboss/best_ip@main/ips-v4").text.split()
LOC = requests.get("https://cdn.jsdelivr.net/gh/xiyueboss/best_ip@main/locations").json()
```

**curl 示例**

```bash
curl -fsSL https://cdn.jsdelivr.net/gh/xiyueboss/best_ip@main/ips-v4 -o ips-v4.txt
```

## 仓库结构

```text
best_ip/
├── xy_v4                     # 未公告 v4 段（人工维护）
├── ips-v4                    # 生成产物：v4 优选 IP 列表
├── ips-v6                    # 生成产物：v6 优选 IP 列表
├── locations                 # 生成产物：数据中心坐标
├── scripts/
│   ├── format_ips.py         # 官方聚合段 → 全量展开 + 抽样
│   └── format_locations.py   # 官方 locations 规整
└── .github/workflows/
    └── sync.yml              # 每月自动同步
```

## 贡献

发现 Cloudflare 新增未公告的 v4 段？往 `xy_v4` 文件追加一行 CIDR 并提交即可，下月自动并入 `ips-v4`。其余三个生成文件请勿手工编辑。

## 许可

数据来自 Cloudflare 官方公开接口，遵循其使用条款。
