#!/usr/bin/env python3
"""Sync upstream Quantumult X / Surge rules into Concord-compatible .sgmodule files.

Uses Python standard library only. Intended to run in GitHub Actions (weekly or manual)
for both `mitm-android.sgmodule` and `mitm-windows.sgmodule`.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.request


USER_AGENT = "Mozilla/5.0 (compatible; Clash-meta-Config-Sync/1.0)"
FETCH_TIMEOUT = 20
FETCH_RETRIES = 3

QX_FILTER_MAP = {
    "host": "DOMAIN",
    "host-suffix": "DOMAIN-SUFFIX",
    "host-keyword": "DOMAIN-KEYWORD",
    "host-wildcard": "DOMAIN-WILDCARD",
    "ip-cidr": "IP-CIDR",
    "ip6-cidr": "IP-CIDR6",
    "user-agent": "USER-AGENT",
}

# Windows-only built-in lightweight rules (pure regex, zero JS scripts)
WINDOWS_BUILTIN_URL_REWRITES = [
    (
        "维基百科移动版自动切桌面版",
        [
            r"^https?:\/\/([a-z-]+)\.m\.wikipedia\.org\/(.*) https://$1.wikipedia.org/$2 302",
        ],
        ["*.m.wikipedia.org"],
    ),
    (
        "主流站点外链直达（跳过安全中间页，仅对无编码路径做安全 307 跳转）",
        [
            r"^https?:\/\/link\.zhihu\.com\/\?target=(https?)%3A\/\/((?!.*%(?:2[Ff6]|3[AaDdFf]))[^\s]+)$ $1://$2 307",
            r"^https?:\/\/link\.csdn\.net\/\?target=(https?)%3A\/\/((?!.*%(?:2[Ff6]|3[AaDdFf]))[^\s]+)$ $1://$2 307",
            r"^https?:\/\/link\.juejin\.cn\/\?target=(https?)%3A\/\/((?!.*%(?:2[Ff6]|3[AaDdFf]))[^\s]+)$ $1://$2 307",
            r"^https?:\/\/www\.jianshu\.com\/go-wild\?ac=2&url=(https?)%3A\/\/((?!.*%(?:2[Ff6]|3[AaDdFf]))[^\s]+)$ $1://$2 307",
        ],
        ["link.zhihu.com", "link.csdn.net", "link.juejin.cn", "www.jianshu.com"],
    ),
    (
        "B 站视频链接去除常见追踪参数（保留含 p=/t= 等正常参数的链接）",
        [
            r"^https?:\/\/www\.bilibili\.com\/video\/(BV[0-9A-Za-z]+|av\d+)(\/?)\?(?:spm_id_from|vd_source)=[^&#]+(?:&(?:spm_id_from|vd_source)=[^&#]+)*$ https://www.bilibili.com/video/$1$2 302",
        ],
        ["www.bilibili.com"],
    ),
]


@dataclass(frozen=True)
class Source:
    title: str
    urls: tuple[str, ...]
    mode: str  # qx_conf | qx_js_header | surge_url_rewrite | surge_rules_only | qx_youtube_web_lite


@dataclass
class ParsedSource:
    rules: list[str] = field(default_factory=list)
    url_rewrites: list[str] = field(default_factory=list)
    qx_rewrites: list[str] = field(default_factory=list)
    host_excludes: list[str] = field(default_factory=list)
    host_includes: list[str] = field(default_factory=list)


WINDOWS_SOURCES: list[Source] = [
    Source(
        title="B 站 PCDN 屏蔽",
        urls=("https://raw.githubusercontent.com/Maasea/sgmodule/master/Bilibili.Helper.sgmodule",),
        mode="surge_rules_only",
    ),
    Source(
        title="Google & Google Maps 重定向",
        urls=("https://raw.githubusercontent.com/Maasea/sgmodule/master/URLRewrite.sgmodule",),
        mode="surge_url_rewrite",
    ),
    Source(
        title="B 站 Upos 海外 Akamai 重定向至腾讯 COS",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/Function/UposRedirect.conf",),
        mode="qx_conf",
    ),
    Source(
        title="YouTube 网页端轻量广告/埋点接口拦截（不解密 googlevideo 视频流）",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/YoutubeAds.conf",),
        mode="qx_youtube_web_lite",
    ),
    Source(
        title="微信解锁被屏蔽的 URL",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/Function/UnblockURLinWeChat.conf",),
        mode="qx_conf",
    ),
    Source(
        title="BoxJS 本地脚本参数面板",
        urls=("https://raw.githubusercontent.com/chavyleung/scripts/master/box/rewrite/boxjs.rewrite.quanx.conf",),
        mode="qx_conf",
    ),
]

ANDROID_SOURCES: list[Source] = [
    Source(
        title="B 站 PCDN 屏蔽",
        urls=("https://raw.githubusercontent.com/Maasea/sgmodule/master/Bilibili.Helper.sgmodule",),
        mode="surge_rules_only",
    ),
    Source(
        title="Google & Google Maps 重定向",
        urls=("https://raw.githubusercontent.com/Maasea/sgmodule/master/URLRewrite.sgmodule",),
        mode="surge_url_rewrite",
    ),
    Source(
        title="哔哩哔哩 Upos 重定向",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/Function/UposRedirect.conf",),
        mode="qx_conf",
    ),
    Source(
        title="YouTube 去广告 (@Maasea / @ddgksf2013)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/YoutubeAds.conf",),
        mode="qx_conf",
    ),
    Source(
        title="哔哩哔哩广告净化 Lite (@ddgksf2013)",
        urls=(
            "https://ddgksf2013.top/rewrite/BiliBiliAdsLite.conf",
            "https://raw.githubusercontent.com/suversal/qx-config-sync/main/rules/rewrite_remote/BiliBiliAdsLite.conf",
        ),
        mode="qx_conf",
    ),
    Source(
        title="小红书净化 + 去水印 (@ddgksf2013)",
        urls=(
            "https://ddgksf2013.top/rewrite/XiaoHongShuAds.conf",
            "https://raw.githubusercontent.com/suversal/qx-config-sync/main/rules/rewrite_remote/XiaoHongShuAds.conf",
        ),
        mode="qx_conf",
    ),
    Source(
        title="知乎净化助手 2.0 (提取自 zhihu.ads.js)",
        urls=(
            "https://ddgksf2013.top/scripts/zhihu.ads.js",
            "https://raw.githubusercontent.com/suversal/qx-config-sync/main/rules/rewrite_remote/zhihu.ads.js",
        ),
        mode="qx_js_header",
    ),
    Source(
        title="微博 & 微博国际版净化 (@ddgksf2013 / @zmqcherish)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/WeiboAds.conf",),
        mode="qx_conf",
    ),
    Source(
        title="高德地图净化 (@ddgksf2013)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/AmapAds.conf",),
        mode="qx_conf",
    ),
    Source(
        title="网易云音乐净化 (@ddgksf2013)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/NeteaseAds.conf",),
        mode="qx_conf",
    ),
    Source(
        title="闲鱼净化 (@ddgksf2013)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/GoofishAds.conf",),
        mode="qx_conf",
    ),
    Source(
        title="菜鸟净化 (@ddgksf2013)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/CainiaoAds.conf",),
        mode="qx_conf",
    ),
    Source(
        title="彩云天气净化 (@ddgksf2013)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/CaiYunAds.conf",),
        mode="qx_conf",
    ),
    Source(
        title="什么值得买净化 (@blackmatrix7 / @ddgksf2013)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/SmzdmAds.conf",),
        mode="qx_conf",
    ),
    Source(
        title="淘票票净化 (@ddgksf2013)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/TaoPiaoPiaoAds.conf",),
        mode="qx_conf",
    ),
    Source(
        title="百度贴吧净化 (@app2smile / @ddgksf2013)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/TieBaAds.conf",),
        mode="qx_conf",
    ),
    Source(
        title="百度网盘净化 (提取自 bdpan.ads.js)",
        urls=(
            "https://ddgksf2013.top/scripts/bdpan.ads.js",
            "https://raw.githubusercontent.com/suversal/qx-config-sync/main/rules/rewrite_remote/bdpan.ads.js",
        ),
        mode="qx_js_header",
    ),
    Source(
        title="百度网盘倍速解锁 (提取自 bdpan.unlock.js)",
        urls=(
            "https://ddgksf2013.top/scripts/bdpan.unlock.js",
            "https://raw.githubusercontent.com/suversal/qx-config-sync/main/rules/rewrite_remote/bdpan.unlock.js",
        ),
        mode="qx_js_header",
    ),
    Source(
        title="Reddit 增强 (@ddgksf2013)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/AdBlock/RedditAds.conf",),
        mode="qx_conf",
    ),
    Source(
        title="Spotify VIP 去广告 (@app2smile)",
        urls=("https://raw.githubusercontent.com/app2smile/rules/master/module/spotify.conf",),
        mode="qx_conf",
    ),
    Source(
        title="微信解锁被屏蔽 URL (@zZPiglet)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/Function/UnblockURLinWeChat.conf",),
        mode="qx_conf",
    ),
    Source(
        title="豆瓣移动网页版增强 (@ddgksf2013)",
        urls=("https://raw.githubusercontent.com/ddgksf2013/Rewrite/master/Html/Douban.conf",),
        mode="qx_conf",
    ),
    Source(
        title="BoxJS (@chavyleung)",
        urls=("https://raw.githubusercontent.com/chavyleung/scripts/master/box/rewrite/boxjs.rewrite.quanx.conf",),
        mode="qx_conf",
    ),
]


def warn(message: str) -> None:
    print(f"::warning::{message}", file=sys.stderr)


def dedup_preserve(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def is_comment(line: str) -> bool:
    return line.startswith("#") or line.startswith(";") or line.startswith("//")


def is_html_payload(text: str) -> bool:
    head = text.lstrip()[:256].lower()
    return head.startswith("<!doctype html") or head.startswith("<html")


def fetch_text(urls: tuple[str, ...]) -> tuple[str | None, str | None]:
    for url in urls:
        for attempt in range(1, FETCH_RETRIES + 1):
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=FETCH_TIMEOUT) as resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                if raw.strip() and not is_html_payload(raw):
                    return raw, url
                warn(f"Unexpected empty/HTML payload from {url} (attempt {attempt}/{FETCH_RETRIES})")
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                warn(f"Fetch failed for {url} (attempt {attempt}/{FETCH_RETRIES}): {exc}")
            if attempt < FETCH_RETRIES:
                time.sleep(attempt * 2)
    return None, None


def extract_js_header(text: str) -> str:
    match = re.search(r"/\*[\s\S]*?\*/", text)
    if not match:
        return ""
    body = match.group(0)[2:-2]
    # Strip decorative leading '*' characters if present
    cleaned_lines = [re.sub(r"^\s*\*+\s?", "", line) for line in body.splitlines()]
    return "\n".join(cleaned_lines)


def parse_hostname_value(value: str) -> tuple[list[str], list[str]]:
    val = value.strip()
    for mark in ("%INSERT%", "%APPEND%"):
        if val.startswith(mark):
            val = val[len(mark) :].strip()
    excludes: list[str] = []
    includes: list[str] = []
    for raw_item in val.split(","):
        item = raw_item.strip()
        if not item:
            continue
        if item.startswith("-"):
            excludes.append(item)
        else:
            includes.append(item)
    return excludes, includes


def parse_qx_filter_line(line: str) -> str | None:
    parts = [p.strip() for p in line.split(",")]
    if len(parts) < 3:
        return None
    kind = parts[0].lower()
    if kind not in QX_FILTER_MAP:
        return None
    surge_kind = QX_FILTER_MAP[kind]
    value = parts[1]
    raw_policy = parts[2].lower()
    if raw_policy == "direct":
        policy = "DIRECT"
    elif raw_policy == "reject" or raw_policy.startswith("reject-"):
        policy = "REJECT"
    else:
        policy = parts[2]
    if not value or not policy:
        return None
    extra = [p for p in parts[3:] if p and not p.lower().startswith("via-interface")]
    if surge_kind in ("IP-CIDR", "IP-CIDR6") and not any(
        e.lower() == "no-resolve" for e in extra
    ):
        extra.append("no-resolve")
    return ",".join([surge_kind, value, policy, *extra])


def is_qx_rewrite_line(line: str) -> bool:
    if " url-and-header " in line:
        return True
    parts = line.split()
    return len(parts) >= 3 and parts[1].lower() == "url"


def parse_qx_text(text: str) -> ParsedSource:
    parsed = ParsedSource()
    section: str | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or is_comment(line):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip().lower()
            continue
        if "=" in line:
            key, _, val = line.partition("=")
            if key.strip().lower() == "hostname":
                exc, inc = parse_hostname_value(val)
                parsed.host_excludes.extend(exc)
                parsed.host_includes.extend(inc)
                continue
        if section == "mitm":
            continue
        rule = parse_qx_filter_line(line)
        if rule is not None:
            parsed.rules.append(rule)
            continue
        if is_qx_rewrite_line(line):
            parsed.qx_rewrites.append(line)
    return parsed


def parse_surge_module(text: str, *, rules_only: bool = False) -> ParsedSource:
    parsed = ParsedSource()
    section: str | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or is_comment(line):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip().lower()
            continue
        if section == "rule":
            parsed.rules.append(line)
        elif not rules_only and section == "url rewrite":
            parsed.url_rewrites.append(line)
        elif not rules_only and section == "mitm" and "=" in line:
            key, _, val = line.partition("=")
            if key.strip().lower() == "hostname":
                exc, inc = parse_hostname_value(val)
                parsed.host_excludes.extend(exc)
                parsed.host_includes.extend(inc)
    return parsed


def parse_youtube_web_lite(text: str) -> ParsedSource:
    full = parse_qx_text(text)
    parsed = ParsedSource()
    for line in full.qx_rewrites:
        # Keep only lightweight (www|s).youtube.com reject-200 lines; skip googlevideo & mobile scripts
        if re.search(r"youtube\\?\.com", line) and " url reject-200" in line:
            pattern = line.split()[0]
            parsed.url_rewrites.append(f"{pattern} - reject-200")
    for host in full.host_includes:
        if host.lower() in ("www.youtube.com", "s.youtube.com"):
            parsed.host_includes.append(host)
    return parsed


def parse_source(source: Source, text: str) -> ParsedSource:
    if source.mode == "qx_conf":
        return parse_qx_text(text)
    if source.mode == "qx_js_header":
        return parse_qx_text(extract_js_header(text))
    if source.mode == "surge_rules_only":
        return parse_surge_module(text, rules_only=True)
    if source.mode == "surge_url_rewrite":
        return parse_surge_module(text, rules_only=False)
    if source.mode == "qx_youtube_web_lite":
        return parse_youtube_web_lite(text)
    raise ValueError(f"Unsupported mode: {source.mode}")


def load_safe_exclusions(exclude_file: Path) -> list[str]:
    if not exclude_file.exists():
        raise FileNotFoundError(f"Missing baseline exclusion module: {exclude_file}")
    excludes: list[str] = []
    for raw in exclude_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or is_comment(line) or "=" not in line:
            continue
        key, _, val = line.partition("=")
        if key.strip().lower() == "hostname":
            exc, _ = parse_hostname_value(val)
            excludes.extend(exc)
    excludes = dedup_preserve(excludes)
    if len(excludes) < 10:
        raise ValueError(f"Too few MITM exclusions parsed from {exclude_file}: {len(excludes)}")
    return excludes


@dataclass
class ExistingState:
    blocks: dict[str, list[str]] = field(default_factory=dict)
    rules: list[str] = field(default_factory=list)
    host_includes: list[str] = field(default_factory=list)


def extract_existing_state(path: Path) -> ExistingState:
    """Fallback cache: read blocks, rules, and %APPEND% hosts from existing .sgmodule."""
    state = ExistingState()
    if not path.exists():
        return state
    current_title: str | None = None
    section: str | None = None
    header_re = re.compile(r"^#\s*=+\s*(?:\d+\.\s*)?(.+?)\s*=+\s*#?$")
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip().lower()
            current_title = None
            continue
        if not line:
            continue
        if section == "rule":
            if not is_comment(line):
                state.rules.append(line)
            continue
        if section == "mitm":
            if not is_comment(line) and "=" in line:
                key, _, val = line.partition("=")
                if key.strip().lower() == "hostname":
                    _, inc = parse_hostname_value(val)
                    state.host_includes.extend(inc)
            continue
        m = header_re.match(line)
        if m:
            current_title = m.group(1).strip()
            state.blocks.setdefault(current_title, [])
            continue
        if current_title and not is_comment(line) and section in ("url rewrite", "rewrite_local"):
            state.blocks[current_title].append(line)
    return state


def qx_redirect_to_surge(line: str) -> str | None:
    parts = line.split()
    if len(parts) == 4 and parts[1].lower() == "url" and parts[2] in ("302", "307"):
        return f"{parts[0]} {parts[3]} {parts[2]}"
    return None


def surge_redirect_to_qx(line: str) -> str | None:
    parts = line.split()
    if len(parts) == 3 and parts[2] in ("302", "307"):
        return f"{parts[0]} url {parts[2]} {parts[1]}"
    return None


def build_windows(repo_root: Path) -> str:
    out_path = repo_root / "mitm-windows.sgmodule"
    safe_excludes = load_safe_exclusions(repo_root / "mitm-safe-exclude.sgmodule")
    existing = extract_existing_state(out_path)

    rules: list[str] = []
    url_rewrite_blocks: list[tuple[str, list[str]]] = []
    qx_rewrite_blocks: list[tuple[str, list[str]]] = []
    host_excludes = list(safe_excludes)
    host_includes: list[str] = []
    seen_url_rewrites: set[str] = set()
    seen_qx_rewrites: set[str] = set()
    success_count = 0
    failed_count = 0

    for source in WINDOWS_SOURCES:
        text, _used_url = fetch_text(source.urls)
        if text is None:
            failed_count += 1
            warn(f"[windows] All URLs failed for '{source.title}', preserving existing rules if any")
            fallback = existing.blocks.get(source.title, [])
            if fallback:
                if any(is_qx_rewrite_line(line) for line in fallback):
                    fresh = [l for l in fallback if l not in seen_qx_rewrites]
                    seen_qx_rewrites.update(fresh)
                    if fresh:
                        qx_rewrite_blocks.append((source.title, fresh))
                else:
                    fresh = [l for l in fallback if l not in seen_url_rewrites]
                    seen_url_rewrites.update(fresh)
                    if fresh:
                        url_rewrite_blocks.append((source.title, fresh))
            continue

        success_count += 1
        parsed = parse_source(source, text)
        rules.extend(parsed.rules)
        host_excludes.extend(parsed.host_excludes)
        host_includes.extend(parsed.host_includes)

        if source.mode == "surge_url_rewrite":
            lines = [l for l in parsed.url_rewrites if l not in seen_url_rewrites]
            seen_url_rewrites.update(lines)
            if lines:
                url_rewrite_blocks.append((source.title, lines))
                # Ensure google.cn / g.cn / ditu.google.cn / maps.google.cn are all included
                host_includes.extend(["google.cn", "g.cn", "ditu.google.cn", "maps.google.cn"])
        elif source.mode == "qx_youtube_web_lite":
            lines = [l for l in parsed.url_rewrites if l not in seen_url_rewrites]
            seen_url_rewrites.update(lines)
            if lines:
                url_rewrite_blocks.append((source.title, lines))
        elif source.mode == "qx_conf":
            converted_redirects: list[str] = []
            remaining_qx: list[str] = []
            for line in parsed.qx_rewrites:
                conv = qx_redirect_to_surge(line)
                if conv is not None:
                    if conv not in seen_url_rewrites:
                        seen_url_rewrites.add(conv)
                        converted_redirects.append(conv)
                else:
                    if line not in seen_qx_rewrites:
                        seen_qx_rewrites.add(line)
                        remaining_qx.append(line)
            if converted_redirects:
                url_rewrite_blocks.append((source.title, converted_redirects))
            if remaining_qx:
                qx_rewrite_blocks.append((source.title, remaining_qx))

    if success_count == 0:
        raise RuntimeError("[windows] All upstream sources failed; aborting update")

    # Insert built-in Windows-only desktop web enhancements before YouTube block
    insert_at = len(url_rewrite_blocks)
    for idx, (title, _) in enumerate(url_rewrite_blocks):
        if "YouTube" in title:
            insert_at = idx
            break
    builtin_blocks: list[tuple[str, list[str]]] = []
    for title, lines, hosts in WINDOWS_BUILTIN_URL_REWRITES:
        fresh = [l for l in lines if l not in seen_url_rewrites]
        seen_url_rewrites.update(fresh)
        if fresh:
            builtin_blocks.append((title, fresh))
        host_includes.extend(hosts)
    url_rewrite_blocks[insert_at:insert_at] = builtin_blocks

    if failed_count > 0:
        rules.extend(existing.rules)
        host_includes.extend(existing.host_includes)

    rules = dedup_preserve(rules)
    host_excludes = dedup_preserve(host_excludes)
    excluded_set = {h.lstrip("-").lower() for h in host_excludes}
    host_includes = [
        h for h in dedup_preserve(host_includes) if h.lower() not in excluded_set
    ]

    if not url_rewrite_blocks or not host_includes:
        raise RuntimeError("[windows] Generated module is unexpectedly empty")

    out: list[str] = [
        "#!name=Windows 桌面端 MITM 与实用重写模块",
        "#!desc=顶部置顶排除银行/金融/AI/邮箱/账户域名，下方提供适合 Windows 桌面端（FlClash Concord 内核）的轻量重定向、外链直达、B站 PCDN/Upos 优化、YouTube 网页广告接口精简与微信外链解锁。",
        "#!category=MITM",
        "",
    ]
    if rules:
        out.append("[Rule]")
        out.append("# B 站 PCDN 屏蔽（纯分流规则，无 MITM 开销）")
        out.extend(rules)
        out.append("")

    out.append("[URL Rewrite]")
    for idx, (title, lines) in enumerate(url_rewrite_blocks):
        if idx > 0:
            out.append("")
        out.append(f"# ======= {title} ======= #")
        out.extend(lines)
    out.append("")

    if qx_rewrite_blocks:
        out.append("[rewrite_local]")
        for idx, (title, lines) in enumerate(qx_rewrite_blocks):
            if idx > 0:
                out.append("")
            out.append(f"# ======= {title} ======= #")
            out.extend(lines)
        out.append("")

    out.extend(
        [
            "[MITM]",
            "h2 = true",
            f"hostname = %INSERT% {', '.join(host_excludes)}",
            f"hostname = %APPEND% {', '.join(host_includes)}",
            "",
        ]
    )
    return "\n".join(out)


def build_android(repo_root: Path) -> str:
    out_path = repo_root / "mitm-android.sgmodule"
    safe_excludes = load_safe_exclusions(repo_root / "mitm-safe-exclude.sgmodule")
    existing = extract_existing_state(out_path)

    rules: list[str] = []
    qx_blocks: list[tuple[str, list[str]]] = []
    host_excludes = list(safe_excludes)
    host_includes: list[str] = []
    seen_qx: set[str] = set()
    success_count = 0
    failed_count = 0

    for source in ANDROID_SOURCES:
        text, _used_url = fetch_text(source.urls)
        if text is None:
            failed_count += 1
            warn(f"[android] All URLs failed for '{source.title}', preserving existing rules if any")
            fallback = existing.blocks.get(source.title, [])
            if fallback:
                fresh = [l for l in fallback if l not in seen_qx]
                seen_qx.update(fresh)
                if fresh:
                    qx_blocks.append((source.title, fresh))
            continue

        success_count += 1
        parsed = parse_source(source, text)
        rules.extend(parsed.rules)
        host_excludes.extend(parsed.host_excludes)
        host_includes.extend(parsed.host_includes)

        if source.mode == "surge_url_rewrite":
            converted: list[str] = []
            for line in parsed.url_rewrites:
                qx_line = surge_redirect_to_qx(line)
                if qx_line and qx_line not in seen_qx:
                    seen_qx.add(qx_line)
                    converted.append(qx_line)
            if converted:
                qx_blocks.append((source.title, converted))
                host_includes.extend(["google.cn", "g.cn", "ditu.google.cn", "maps.google.cn"])
        elif source.mode in ("qx_conf", "qx_js_header"):
            fresh = [l for l in parsed.qx_rewrites if l not in seen_qx]
            seen_qx.update(fresh)
            if fresh:
                qx_blocks.append((source.title, fresh))

    if success_count < 5:
        raise RuntimeError(
            f"[android] Too few upstream sources succeeded ({success_count}/{len(ANDROID_SOURCES)}); aborting"
        )

    if failed_count > 0:
        rules.extend(existing.rules)
        host_includes.extend(existing.host_includes)

    rules = dedup_preserve(rules)
    host_excludes = dedup_preserve(host_excludes)
    excluded_set = {h.lstrip("-").lower() for h in host_excludes}
    host_includes = [
        h for h in dedup_preserve(host_includes) if h.lower() not in excluded_set
    ]

    total_rewrites = sum(len(lines) for _, lines in qx_blocks)
    if total_rewrites < 50 or len(host_includes) < 20:
        raise RuntimeError(
            f"[android] Sanity check failed (rewrites={total_rewrites}, hosts={len(host_includes)})"
        )

    out: list[str] = [
        "#!name=Android Root MITM 与去广告综合模块",
        "#!desc=顶部置顶排除银行/金融/AI/邮箱/账户域名，下方整合 QuantumultX-Config 的核心重写规则（含知乎、百度网盘已转换规则）与 B 站 PCDN 屏蔽；仅适用于已 Root 的 Android 设备（需将 FlClash CA 安装至系统证书存储）。",
        "#!category=MITM",
        "",
    ]
    if rules:
        out.append("[Rule]")
        out.extend(rules)
        out.append("")

    out.append("[rewrite_local]")
    for idx, (title, lines) in enumerate(qx_blocks, start=1):
        if idx > 1:
            out.append("")
        out.append(f"# ======= {idx}. {title} ======= #")
        out.extend(lines)
    out.append("")

    out.extend(
        [
            "[MITM]",
            "h2 = true",
            f"hostname = %INSERT% {', '.join(host_excludes)}",
            f"hostname = %APPEND% {', '.join(host_includes)}",
            "",
        ]
    )
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync Concord MITM sgmodule from upstreams.")
    parser.add_argument(
        "--target",
        required=True,
        choices=("windows", "android"),
        help="Which module to rebuild.",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root containing mitm-*.sgmodule files.",
    )
    args = parser.parse_args()

    if args.target == "windows":
        content = build_windows(args.repo_root)
        target_path = args.repo_root / "mitm-windows.sgmodule"
    else:
        content = build_android(args.repo_root)
        target_path = args.repo_root / "mitm-android.sgmodule"

    target_path.write_text(content, encoding="utf-8", newline="\n")
    print(f"Updated {target_path.name} ({len(content.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
