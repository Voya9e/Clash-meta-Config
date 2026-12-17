# Clash-meta-Config

一份面向 **OpenClash**、**Clash Verge Rev**、**Clash Party** 和 **FlClash** 的 [Mihomo（Clash Meta）](https://github.com/MetaCubeX/mihomo) 分流配置。配置基于 [liuran001 的 mihomo 懒人配置](https://gist.github.com/liuran001/5ca84f7def53c70b554d3f765ff86a33) 修改；感谢原作者的整理与维护。

> 使用前请先填写自己的机场订阅地址。仓库中的订阅地址留空，不包含可直接使用的代理节点。

## 配置文件

| 文件 | 说明 |
| --- | --- |
| [Config.yaml](Config.yaml) | 完整配置，包含 DNS、TUN、Smart 参数、订阅提供者、代理组和分流规则。 |
| [ConfigGUI.yaml](ConfigGUI.yaml) | 界面管理配置，包含订阅提供者、代理组和分流规则；已包含 DNS 上游分流，DNS 监听、增强模式、TUN、Smart 等由客户端管理。 |
| [ConfigCON.yaml](ConfigCON.yaml) | **FlClash（Concord 内核，v0.9.6+）** 专用界面管理配置（**当前仅暂存于本仓库**）。基于 `ConfigGUI.yaml` 适配 Concord 内核，移除不兼容的 `override-expr`，启用原生无模型 `smart` 策略组，并合并部分 Quantumult X 精细规则与防误杀白名单。 |
| [mitm-windows.sgmodule](mitm-windows.sgmodule) | 配套 **FlClash（Concord 内核）Windows / 桌面端** 的 MITM 与轻量重写模块（**仅暂存于本仓库**）。置顶排除银行/金融/AI/邮箱/账户域名，提供 Google 重定向、B 站 PCDN/Upos 与追踪参数清理、外链直达、维基移动版切桌面版、YouTube 轻量广告接口拦截与微信外链解锁。 |
| [mitm-android.sgmodule](mitm-android.sgmodule) | 配套 **FlClash（Concord 内核）Android 端** 的 MITM 与去广告综合模块（**仅暂存于本仓库，适合已 Root 用户**）。置顶排除敏感域名，并整合 Quantumult X 配置的 20 组核心重写规则（含知乎、百度网盘已转换规则）。 |
| [mitm-safe-exclude.sgmodule](mitm-safe-exclude.sgmodule) | 仅含 MITM 敏感域名置顶排除规则的纯安全基线模块（**仅暂存于本仓库**），适合自行订阅第三方重写模块时放在列表最顶部兜底。 |
| [archive/ConfigTiny.yaml](archive/ConfigTiny.yaml) | 历史配置，已存档，停止维护（2026-11-30）。 |

## DNS 分流

三份配置均通过“自动选择”访问 Cloudflare 和 Google DoH。引导解析仅使用阿里云的两个 IP 地址（`223.5.5.5`、`223.6.6.6`）。国内域名、直连出站与代理节点域名使用阿里云和 DNSPod（`doh.pub`），不设置并发 fallback。

## 运行参数

- 现有五条本地及共享地址段规则优先匹配，并设为 `no-resolve`，避免为检查这些网段额外解析域名。
- 节点健康检查超时 5 秒。URL-Test 容差为 50 毫秒，手动组只继承订阅来源。OpenClash 转换为 Smart 后可由界面另外设置容差。
- AWAvenue-Ads 每 24 小时更新一次。BankHK 规则和图标统一来自 Rules 仓库的 BankHK 目录。
- 完整版控制接口仅监听 `127.0.0.1:9090`，Geo 数据每 24 小时自动更新。GUI 版由客户端管理这两项。

## 如何选择

- 希望在 YAML 中管理 DNS、TUN 和内核参数，使用 `Config.yaml`。
- 希望由客户端界面（如 OpenClash、Clash Party、FlClash Mihomo 内核）管理这些设置，使用 `ConfigGUI.yaml`。
- 使用 **FlClash（Concord 内核）**，使用 `ConfigCON.yaml`（**仅暂存于本仓库**，后续可能移至独立仓库）；如需开启 MITM 与重写，桌面端可搭配 [mitm-windows.sgmodule](mitm-windows.sgmodule)，已 Root 的 Android 设备可搭配 [mitm-android.sgmodule](mitm-android.sgmodule)。

以上配置均需要填写自己的订阅地址，导入时按对应客户端选择其中一份使用。

## 快速开始

### 共用步骤

1. 下载选定的配置文件。
2. 在 `proxy-providers` 中填写 `A.url`；如需第二个订阅，再填写 `B.url`。
3. 只用一个订阅时，同时从 `use` 列表和 `proxy-providers` 中移除 `B`。
4. 完成对应配置的设置后，作为本地配置导入客户端并选择 **规则模式**。

请勿把包含个人订阅令牌的配置公开上传或分享。

### Config.yaml

文件包含 DNS、TUN、嗅探、监听端口、Geo 数据和 Smart 相关参数；使用客户端覆写时，请核对最终生效配置。

当前 TUN 默认关闭，DNS 配置为 Fake-IP 模式。自动选点组的类型仍为 `url-test`；仅填写 LightGBM 参数不会将组变成 Smart。使用支持 Smart 的内核后，可通过客户端转换，或将 `use: &use` 中的 `type` 改为 `smart`。带 👉 的手动地区组仍使用 `select`。

### ConfigGUI.yaml

订阅填写方式同上。保持客户端默认设置即可直接使用，如需更完善的分流、DNS 与 Smart 体验，可按下方对应客户端的推荐设置调整。

### ConfigCON.yaml（暂存 · FlClash Concord 内核）

> 本文件与配套 `.sgmodule` 模块**仅暂存于本仓库**，专门面向搭载 **Concord 内核** 的 **FlClash（v0.9.6+，Android / Windows / macOS / Linux）**，不适用于 Mihomo 客户端。

- 订阅填写方式同上；已移除 Concord 不支持的 `override-expr`（保留该字段会导致 Concord 将对应订阅置空为 0 节点）。
- 自动选点组直接使用 Concord 原生无模型 `type: smart`（无需 LightGBM）。
- Geo 数据库请保持 Concord 默认的 **`geoip.metadb`**（勿替换为仅含国家代码的 `country.mmdb`，如目录残留旧版 `Country.mmdb` 请先删除），以确保 `GEOIP,telegram / twitter / google / CN` 正常命中。
- 建议在 FlClash 中关闭「覆写 DNS」，沿用文件内的上游分流与 `fake-ip-filter`。
- **配套 MITM 模块（可通过 GitHub Raw URL 直接导入 FlClash）**：
  - **Windows / 桌面端**（安装并信任 CA 即可使用）：[mitm-windows.sgmodule](https://raw.githubusercontent.com/Voya9e/Clash-meta-Config/main/mitm-windows.sgmodule)
  - **Android 端（适合已 Root 用户）**：[mitm-android.sgmodule](https://raw.githubusercontent.com/Voya9e/Clash-meta-Config/main/mitm-android.sgmodule)（Android 端需 **Root** 权限将自签名 CA 写入系统证书存储，未 Root 设备不建议启用；如需额外覆盖 300+ 小众 App 开屏，可在其下方另行导入 `https://ddgksf2013.top/rewrite/StartUpAds.conf`）
  - **仅敏感域名排除基线**：[mitm-safe-exclude.sgmodule](https://raw.githubusercontent.com/Voya9e/Clash-meta-Config/main/mitm-safe-exclude.sgmodule)

## 客户端推荐设置

### 配置文件选型总览

| 客户端 | 推荐配置文件 | 原因 |
| --- | --- | --- |
| **OpenClash** | `ConfigGUI.yaml` | OpenClash 启动时会按插件界面覆写 DNS、端口、嗅探、Geo 和 Smart 参数，使用 `ConfigGUI.yaml` 可避免与 YAML 冲突。 |
| **Clash Party** | `ConfigGUI.yaml` | 界面原生管理 DNS、TUN、嗅探、Geo 和 Smart 覆写；如偏好纯 YAML 管理，也可用 `Config.yaml` 并关闭界面覆写。 |
| **Clash Verge Rev** | `Config.yaml` | 默认直接沿用 YAML 中的 DNS、嗅探与 `geodata-mode`；若用 `ConfigGUI.yaml`，需在「全局扩展覆写配置」中补充嗅探、Geo 和 DNS 监听及增强模式。 |
| **FlClash（Concord 内核）** | `ConfigCON.yaml`（暂存） | 专为 Concord 内核适配，移除不兼容的 `override-expr` 并启用原生无模型 `smart` 组，同时合并常用防误杀与精细规则。 |
| **FlClash（Mihomo 内核）** | `ConfigGUI.yaml`（开启界面 DNS 覆写）或 `Config.yaml`（关闭界面 DNS 覆写） | FlClash 自带较强的界面覆写，二选一即可，避免客户端 DNS 覆写与 YAML 内 DNS 配置互相冲突。 |

### 所有客户端共用前提（必看）

1. **运行模式**：选择 **规则模式（Rule）**。
2. **Geo 数据库要求**：
   - 本仓库的 `GEOIP` 规则用到了 `CN`、`google`、`twitter` 和 `telegram`（服务类 `GEOIP` 均已配置 `no-resolve`，避免 Fake-IP 模式下触发多余本地 DNS 解析）。
   - **Mihomo 内核**：必须启用 GeoData 模式（`geodata-mode: true`）并使用完整版 `geoip.dat` 与 `geosite.dat`（或完整 `geoip.metadb`），避免精简 `Country.mmdb` 导致服务类 `GEOIP` 失效。
   - **Concord 内核（`ConfigCON.yaml`）**：不读取 `GeoIP.dat`，请保持默认的 **`geoip.metadb`** 与 `GeoSite.dat`。
   - 推荐使用完整版数据库（已有可访问的镜像也可以使用）：
     - GeoIP (MMDB / Concord)：[geoip.metadb](https://github.com/MetaCubeX/meta-rules-dat/releases/download/latest/geoip.metadb)
     - GeoIP (DAT / Mihomo)：[geoip.dat](https://github.com/MetaCubeX/meta-rules-dat/releases/download/latest/geoip.dat)
     - GeoSite：[geosite.dat](https://github.com/MetaCubeX/meta-rules-dat/releases/download/latest/geosite.dat)
3. **开启域名嗅探（Sniffer）**：建议至少启用 `TLS` 与 `HTTP`（按需启用 `QUIC` 和 `parse-pure-ip`），确保透明代理或 TUN 模式下能还原域名命中 `GEOSITE` 与 `RULE-SET`。
4. **规则集拉取**：配置包含远程 `rule-providers`（`AWAvenue-Ads`、`BankHK`、`GooglePlay`、`Apple*`、`OneDrive` 等），首次启动后建议确认规则集已正常拉取（非空）。
5. **Smart 内核说明**：`Config.yaml` 与 `ConfigGUI.yaml` 默认使用 `type: url-test` 以兼容官方 Mihomo 内核；`ConfigCON.yaml` 直接使用 Concord 原生 `type: smart`。`proxy-providers` 已预留 `[A] `、`[B] ` 前缀，可按前缀设置 `policy-priority`。

---

> 以下各客户端的 GUI 推荐设置**不配置也能正常使用**（保持客户端默认设置即可运行）；按需对照调整可进一步提升分流准确度、DNS 解析速度与稳定性。

### 1. OpenClash（OpenWrt 软路由）

推荐使用 **`ConfigGUI.yaml`**，核心界面设置如下：

- **模式与内核**
  - 运行模式：`Fake-IP（增强 / 混合）`；代理模式：`Rule`。
  - 内核：推荐使用 **Smart 内核**（或 Meta 内核）；`find-process-mode` 设为 **`off`**（路由器端无法获取终端进程名）。
  - 建议开启 **绕过中国大陆 IP**、**启用规则代理**（保证规则集和 Geo 数据库可通过代理正常更新）、**TCP 并发** 与 **统一延迟**。
- **Geo 数据库（关键）**
  - **务必开启「使用 GeoIP Dat 数据库」**（写入 `geodata-mode: true`），不要只依赖精简 `Country.mmdb`。
  - 开启 `GeoIP.dat`、`GeoSite.dat` 自动更新；使用 Smart 内核且开启 `prefer-asn` 时，一并启用 `GeoIP ASN` 数据库自动更新。
- **DNS 设置**
  - 开启本地 DNS 劫持与 `respect-rules`（遵守规则）。
  - 关闭自定义 DNS 上游覆写和追加 WAN DNS，保留配置内的 `nameserver`、`nameserver-policy`、`direct-nameserver` 和 `proxy-server-nameserver`。
  - Fake-IP 过滤使用国内域名集（如 `oc-cn-domain`）或常规直连域名列表，**切勿保留 `'*'`**（`'*'` 会使所有域名退化为真实 IP）。
- **域名嗅探**
  - 开启 **Meta 域名嗅探** 与 **纯 IP 解析（`parse-pure-ip`）**，协议开启 `TLS`、`HTTP`、`QUIC`。
- **Smart 设置（使用 Smart 内核时）**
  - 开启 **Smart 自动切换**（自动将 `url-test` 转为 `smart`），按需开启 **LightGBM 模型自动更新**、**ASN 优先（`prefer-asn`）**，并在策略优先级中按机场前缀配置权重。
- **可选注意**
  - 本配置未拆分独立的 Netflix / Disney+ / HBO 策略组，如不需要 OpenClash 每 10 分钟探测并切换 `漏网之鱼`，建议关闭「流媒体解锁自动切换」。

---

### 2. Clash Party（原 Mihomo Party，Windows / macOS / Linux）

推荐使用 **`ConfigGUI.yaml`**，核心界面设置如下：

- **内核与基础设置**
  - 可选用官方 Mihomo 或内置 **Smart 内核**；桌面端 `find-process-mode` 保持 **`strict`**。
  - 按需开启局域网访问、外部控制、TCP 并发与统一延迟。
- **Geo 数据库**
  - 在 **内核设置 / Geo 数据库** 中开启 **GeoData 模式（DAT）**，使用完整版 `geoip.dat` 与 `geosite.dat` 并开启自动更新。
- **DNS 设置**
  - 开启 DNS 覆写，增强模式选择 **`fake-ip`**，开启 **遵守规则（`respect-rules`）**。
  - 在覆写中复制 YAML 的完整 DNS 上游和分流策略，避免覆盖代理组标记。
  - 确认 `fake-ip-filter` 中**不含 `'*'`**，仅保留局域网（`+.lan`、`+.local`）及需要真实 IP 的白名单域名。
- **域名嗅探**
  - 开启 **域名嗅探**，启用 `TLS`、`HTTP`、`QUIC` 及 `parse-pure-ip`。
- **代理接管方式**
  - 仅浏览器上网可用 **系统代理**；如需同时接管 OneDrive 客户端、Telegram 桌面端、终端或游戏流量，推荐开启 **虚拟网卡（TUN）**（堆栈选 `system` 或 `mixed`，开启自动路由与 DNS 劫持）。
- **Smart 设置（使用 Smart 内核时）**
  - 开启 Smart 覆写将 `url-test` 自动转换为 `smart`，并按需启用 LightGBM 与 ASN 优先。

---

### 3. Clash Verge Rev（Windows / macOS / Linux）

推荐使用 **`Config.yaml`**（填入订阅后基本开箱即用），核心检查与设置如下：

- **导入与 GeoData 模式**
  - `Config.yaml` 已内置 `geodata-mode: true`、`sniffer` 与完整 `dns` 配置。
  - 导入后在 **设置 → 杂项 / GeoData** 中手动点击更新一次 `geoip.dat` 与 `geosite.dat`。
  - 若 `Config.yaml` 内默认的 `ghproxy.net` 镜像下载失败，可在配置文件或 **全局扩展覆写配置** 中将 `geox-url` 替换为 `https://testingcf.jsdelivr.net/gh/MetaCubeX/meta-rules-dat@release/...` 或直连 GitHub Releases。
- **Fake-IP 过滤说明**
  - `Config.yaml` 已移除上游模板默认的 `'*'`，仅保留局域网（`+.lan`、`+.local`、`geosite:private`）、NTP 及系统连通性检测白名单；如需对特定国内或内网域名返回真实 IP，可按需追加。
- **代理接管与进程模式**
  - 桌面端保持 `find-process-mode: strict`。
  - 如需接管 OneDrive、Telegram、命令行和游戏流量，安装并启用 **服务模式（Service Mode）** 后开启 **TUN 模式**（堆栈推荐 `system` 或 `mixed`，开启严格路由 / DNS 劫持）。
- **如果改用 `ConfigGUI.yaml`**
  - 需在 **设置 → 全局扩展覆写配置** 中自行补充 `geodata-mode: true`、`sniffer` 和 `dns` 的监听及增强模式，保留已有上游策略。
- **Smart 内核（可选）**
  - 若手动替换为 Smart 内核，可将 `Config.yaml` 中 `use: &use` 的 `type: url-test` 改为 `type: smart`，或通过全局扩展脚本统一替换。

---

### 4. FlClash（Android / Windows / macOS / Linux）

- **FlClash（Concord 内核，v0.9.6+）—— 推荐使用 `ConfigCON.yaml`（暂存）**
  - 在 FlClash 设置中**关闭「覆写 DNS」**，直接沿用 `ConfigCON.yaml` 中的上游分流与 `fake-ip-filter`；保持 Fake-IP 与域名嗅探开启。
  - 保持 Concord 默认的 **`geoip.metadb`** 与 `GeoSite.dat`，不要替换为精简 `Country.mmdb`。
  - **MITM 与重写模块（支持通过 Raw URL 导入，建议开启自动阻断 QUIC 与 HTTP/2）**：
    - **Windows / 桌面端**（在 FlClash 安装信任 CA 即可使用；Firefox 需在 `about:config` 开启 `security.enterprise_roots.enabled`）：导入 [mitm-windows.sgmodule](https://raw.githubusercontent.com/Voya9e/Clash-meta-Config/main/mitm-windows.sgmodule)。
    - **Android 端（适合已 Root 用户）**：需 **Root** 权限将 FlClash 自签名 CA 安装到系统证书存储（未 Root 设备大多数 App 不信任用户证书，不建议启用 MITM）。导入 [mitm-android.sgmodule](https://raw.githubusercontent.com/Voya9e/Clash-meta-Config/main/mitm-android.sgmodule)（已内置 `%INSERT%` 置顶敏感域名排除）。

- **FlClash（旧版 Mihomo 内核）—— 以下两种方式二选一：**
  - **方式 A（推荐，省心）：导入 `ConfigGUI.yaml` + 使用界面覆写**
    - 如开启 DNS 覆写，请同步 YAML 中的 DNS 分流和代理组标记。界面不支持时使用方式 B。
    - 确认 `fake-ip-filter` 不含 `'*'`。
  - **方式 B：导入 `Config.yaml` + 关闭界面 DNS 覆写**
    - 在 FlClash 设置中**关闭「覆写 DNS」**，直接使用 `Config.yaml` 内的 `dns`、`direct-nameserver` 与 `nameserver-policy`。
  - **Geo 数据库与嗅探（Mihomo 内核必做）**
    - 在设置 / 覆写中确保开启 **GeoData 模式（`geodata-mode: true`）**，使用完整版 `geoip.dat` 与 `geosite.dat` 并手动更新一次。
    - 确保开启 **域名嗅探（Sniffer）**（`TLS`、`HTTP`、`QUIC`）。

- **移动端（Android）专项建议**
  - 使用 VPN / TUN 模式接管流量，开启「绕过局域网」，按需将国内银行、政务类 App 加入分应用绕过列表。
  - 若移动网络环境下 IPv6 导致分流异常或延迟变高，可在设置中关闭 IPv6。
  - 配置文件已设置 `keep-alive-interval: 1800`，有助于减少移动端后台心跳耗电。

---

### 配置后快速自检

- **规则检查**：在客户端「规则」页面确认 `GEOIP,telegram`、`GEOIP,twitter`、`GEOIP,google`、`GEOIP,CN` 条目数均大于 `0`（若为 `0`，Mihomo 请检查 `GeoIP.dat` 模式，Concord 请检查是否使用了 `geoip.metadb`）。
- **规则集检查**：在「规则集 / Providers」页面确认 `OneDrive`（18 条）、`AWAvenue-Ads`、`BankHK`、`GooglePlay`、`Apple*` 均已拉取成功且条目数非空。
- **分流验证**：
  - OneDrive 下载连接（`my.microsoftpersonalcontent.com`、`*.sharepoint.com`、`onedrive*.blob.core.windows.net`）应命中 `OneDrive`；
  - Telegram 客户端纯 IP 连接应命中 `Telegram`；
  - Apple 常规服务直连，Apple Intelligence 命中 `AI`。[AppleMusicAPI](https://github.com/Voya9e/Rules/tree/main/AppleMusicAPI) 的指定接口走 `AppleMusic` 手动策略组（默认美国，可独立切换地区或直连），其余音频请求沿用 AppleCDN 等原有规则。

## 历史存档

`ConfigTiny.yaml` 已移至 [archive/ 目录](archive/README.md)，内容保持原样，停止维护。新配置建议使用根目录的 [Config.yaml](Config.yaml)。根目录和原 `archive` 分支的旧地址已失效；如需继续获取历史文件，请使用 [存档 Raw 地址](https://raw.githubusercontent.com/Voya9e/Clash-meta-Config/main/archive/ConfigTiny.yaml)。

## 分流与策略组

配置按用途组织策略组，方便在客户端中选择节点：

- **金融**：PayPal、[BankHK](https://github.com/Voya9e/Rules/blob/main/BankHK/BankHK.yaml)、Crypto。两份配置均在广告规则后引用香港银行远程规则，每 24 小时更新。 `BankHK` 默认直连，可手动选区。升级后若保留了旧选择，请手动切回直连。
- **AI**：AI 服务及 Apple Intelligence / Siri 相关域名
- **视频与下载**：YouTube、Twitch 与 X 的 `twimg.com` 资源及 Google Play 相关下载走 `Stream` 策略组；TikTok 使用独立策略组
- **其他服务**：Telegram、GitHub、OneDrive、游戏和 X
- **平台与兜底**：Google、Apple、Microsoft、国内直连及漏网之鱼
- **地区节点**：香港、台湾、韩国、日本、美国、新加坡及其他地区

哔哩哔哩和巴哈姆特策略组放在服务组末尾。启用哔哩哔哩代理可能影响部分版权视频的可用性或播放速度。

具体匹配顺序以所用配置文件的 `rules` 列表为准；规则从上到下匹配，较具体的规则应放在较宽泛的规则之前。末尾将 `GEOSITE,geolocation-!cn` 置于 `GEOIP,CN` 之前，确保常规海外域名直接走代理并交由远程节点解析，减少不必要的本地 DNS 预解析与 GeoIP 误判。

## 自定义提示

- 订阅与自动选点组设置位于配置文件的“基础配置”区域；分流行为通过 `proxy-groups` 和 `rules` 调整。
- 代理组名称需要与规则中使用的策略组名称一致。
- 如果修改了订阅提供者名称，也要同步更新 `use` 列表。
- 规则集按 YAML 中的地址更新；`Config.yaml` 提供 Geo 数据设置，`ConfigGUI.yaml` 与 `ConfigCON.yaml` 的 Geo 数据由客户端管理。

## 致谢

- 配置模板与说明：[liuran001](https://github.com/liuran001)
- Mihomo 内核：[MetaCubeX/mihomo](https://github.com/MetaCubeX/mihomo)
- 上游配置：[mihomo 懒人配置](https://gist.github.com/liuran001/5ca84f7def53c70b554d3f765ff86a33)

如本项目对你有帮助，也欢迎为上游项目点亮 Star。
