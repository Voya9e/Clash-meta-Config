# Clash-meta-Config

一份面向 OpenClash 和 Clash Party 的 [Mihomo（Clash Meta）](https://github.com/MetaCubeX/mihomo) 分流配置。配置基于 [liuran001 的 mihomo 懒人配置](https://gist.github.com/liuran001/5ca84f7def53c70b554d3f765ff86a33) 修改；感谢原作者的整理与维护。

> 使用前请先填写自己的机场订阅地址。仓库中的订阅地址留空，不包含可直接使用的代理节点。

## 配置文件

| 文件 | 说明 |
| --- | --- |
| `Config.yaml` | 完整配置，包含 DNS、TUN、Smart 参数、订阅提供者、代理组和分流规则。 |
| `ConfigGUI.yaml` | 界面管理配置，包含订阅提供者、代理组和分流规则；DNS、TUN、Smart 等由客户端管理。 |
| [ConfigTiny.yaml（archive 分支）](https://github.com/Voya9e/Clash-meta-Config/blob/archive/ConfigTiny.yaml) | 历史精简配置，已于 2026-11-30 存档并停止维护。 |

## ConfigGUI.yaml 快速开始

1. 下载或克隆本仓库。
2. 用文本编辑器打开 `ConfigGUI.yaml`，在 `proxy-providers` 中填写 `A` 的订阅地址；如需使用第二个订阅，也填写 `B`。
3. 如果只配置一个订阅，同时从上方 `use` 列表和 `proxy-providers` 中移除 `B`。
4. 按下面的说明检查客户端设置，再将填好订阅的文件作为本地配置导入并选择 **规则模式**。

## ConfigGUI.yaml 客户端设置

| 设置 | OpenClash | Clash Party |
| --- | --- | --- |
| 端口、局域网访问、控制面板 | 使用插件的运行设置。 | 使用内核设置，按需开启局域网访问和外部控制。 |
| DNS、TUN、域名嗅探 | 在运行模式和覆写设置中选择 DNS 工作模式、接管方式、上游 DNS 与嗅探。 | 使用内核设置管理 DNS 和嗅探。如之前关闭过 DNS 或嗅探覆写，请在需要对应功能时重新开启。使用虚拟网卡时，在界面配置 TUN。 |
| Smart | 使用 Smart 内核时，可在覆写设置中启用 Smart 自动切换，并配置 LightGBM、ASN、采集等选项。 | 使用 Smart 内核时，可开启 Smart 覆写，将自动测速组转换为 Smart。 |

此前在 YAML 里设置的专用上游 DNS、Fake-IP 范围和过滤策略需要在对应客户端配置。旧过滤列表中的 `'*'` 会匹配所有域名，使用 Fake-IP 黑名单模式时会让所有域名返回真实 IP。

### Geo 数据

这份配置的 `GEOIP` 规则用到 `CN`、`google` 和 `twitter`。在两个客户端的 Geo 设置中启用 DAT 模式，使用完整的 `geoip.dat` 和 `geosite.dat`，然后更新数据库。已有可访问的镜像也可以使用。

- GeoIP：[geoip.dat](https://github.com/MetaCubeX/meta-rules-dat/releases/download/latest/geoip.dat)
- GeoSite：[geosite.dat](https://github.com/MetaCubeX/meta-rules-dat/releases/download/latest/geosite.dat)

请勿把包含个人订阅令牌的配置公开上传或分享。

## 分流与策略组

配置按用途组织策略组，方便在客户端中选择节点：

- **金融**：PayPal、Crypto
- **AI**：AI 服务及 Apple Intelligence / Siri 相关域名
- **视频**：YouTube、Twitch、TikTok；X 的 `video.twimg.com` 视频流量交由 YouTube 策略组处理
- **其他服务**：Telegram、GitHub、OneDrive、游戏和 X
- **平台与兜底**：Google、Apple、Microsoft、国内直连及漏网之鱼
- **地区节点**：香港、台湾、韩国、日本、美国、新加坡及其他地区

哔哩哔哩和巴哈姆特策略组放在服务组末尾。启用哔哩哔哩代理可能影响部分版权视频的可用性或播放速度。

具体匹配顺序以 `ConfigGUI.yaml` 的 `rules` 列表为准；规则从上到下匹配，较具体的规则应放在较宽泛的规则之前。

## 自定义提示

- 主要可调整内容集中在 `ConfigGUI.yaml` 的“基础配置”区域。
- 代理组名称需要与规则中使用的策略组名称一致。
- 如果修改了订阅提供者名称，也要同步更新 `use` 列表。
- 规则集按 YAML 中的地址更新，Geo 数据按客户端设置更新。

## 致谢

- 配置模板与说明：[liuran001](https://github.com/liuran001)
- Mihomo 内核：[MetaCubeX/mihomo](https://github.com/MetaCubeX/mihomo)
- 上游配置：[mihomo 懒人配置](https://gist.github.com/liuran001/5ca84f7def53c70b554d3f765ff86a33)

如本项目对你有帮助，也欢迎为上游项目点亮 Star。

