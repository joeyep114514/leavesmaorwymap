#!/usr/bin/env python3
"""把本目录中的 SVG 地图同步嵌入 index.html。

默认选择修改时间最新的 .svg 文件。可用 --file 指定文件，--list 查看候选。
嵌入时会移除 SVG 内的 base64 字体，避免页面体积过大，显示时回退到系统字体。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "index.html"
START_MARKER = "<!-- MAP_SVG_START -->"
END_MARKER = "<!-- MAP_SVG_END -->"
SVG_ROOT_RE = re.compile(r"<svg\b([^>]*)>", re.IGNORECASE | re.DOTALL)
ID_RE = re.compile(r"\bid\s*=\s*([\"']).*?\1", re.IGNORECASE | re.DOTALL)
FONT_FACE_RE = re.compile(r"@font-face\s*\{[^{}]*?data:font/[^{}]*?\}", re.IGNORECASE | re.DOTALL)
STYLE_TAG_RE = re.compile(r"(<style\b[^>]*>)(.*?)(</style>)", re.IGNORECASE | re.DOTALL)


def strip_embedded_fonts(svg: str) -> str:
    def clean_style(match: re.Match[str]) -> str:
        css = FONT_FACE_RE.sub("", match.group(2))
        return match.group(1) + css + match.group(3) if css.strip() else ""

    return STYLE_TAG_RE.sub(clean_style, svg)


def find_svgs() -> list[Path]:
    return sorted(
        (path for path in ROOT.glob("*.svg") if path.is_file()),
        key=lambda path: (path.stat().st_mtime_ns, path.name),
        reverse=True,
    )


def pick_svg(filename: str | None) -> Path:
    if filename:
        path = (ROOT / filename).resolve()
        if path.parent != ROOT:
            raise ValueError("只能选择项目根目录下的 SVG 文件")
        if not path.is_file() or path.suffix.lower() != ".svg":
            raise ValueError(f"找不到 SVG 文件：{filename}")
        return path

    candidates = find_svgs()
    if not candidates:
        raise ValueError("目录中没有 .svg 文件")
    return candidates[0]


def read_svg(path: Path) -> tuple[str, set[str]]:
    svg = path.read_text(encoding="utf-8-sig").strip()
    svg = re.sub(r"^\s*<\?xml[^?]*\?>", "", svg, count=1, flags=re.IGNORECASE)
    svg = re.sub(r"^\s*<!DOCTYPE[^>]*>", "", svg, count=1, flags=re.IGNORECASE)
    svg = strip_embedded_fonts(svg)
    svg = "\n".join(line.rstrip() for line in svg.splitlines()).strip()

    root_match = SVG_ROOT_RE.search(svg)
    if not root_match:
        raise ValueError(f"{path.name} 不是有效的 SVG 文件")

    # 页面通过 id="canvas" 查找地图；外部 SVG 没有该 ID 时自动补上。
    root_tag = root_match.group(0)
    if ID_RE.search(root_tag):
        fixed_tag = ID_RE.sub('id="canvas"', root_tag, count=1)
    else:
        fixed_tag = root_tag[:-1] + ' id="canvas">'
    svg = svg[: root_match.start()] + fixed_tag + svg[root_match.end() :]

    try:
        root = ElementTree.fromstring(svg)
    except ElementTree.ParseError as exc:
        raise ValueError(f"{path.name} 无法解析：{exc}") from exc

    if root.tag.rsplit("}", 1)[-1].lower() != "svg":
        raise ValueError(f"{path.name} 的根元素不是 <svg>")
    if not root.get("viewBox"):
        raise ValueError(f"{path.name} 缺少 viewBox，页面无法正确缩放")

    station_ids = {
        element.get("id")
        for element in root.iter()
        if element.get("id", "").startswith("stn_")
        and not element.get("id", "").startswith(("stn_core_", "stn_name_"))
    }
    return svg, station_ids


def data_station_ids(html: str) -> set[str]:
    block = re.search(r"const stations\s*=\s*\[(.*?)\n\];", html, re.DOTALL)
    if not block:
        raise ValueError("index.html 中找不到 stations 数据")
    return set(re.findall(r"id\s*:\s*['\"](stn_[^'\"]+)['\"]", block.group(1)))


def embed_svg(html: str, svg: str) -> str:
    replacement = f"  {START_MARKER}\n  {svg}\n  {END_MARKER}"
    marker_re = re.compile(
        r"[ \t]*" + re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
        re.DOTALL,
    )
    if marker_re.search(html):
        return marker_re.sub(lambda _: replacement, html, count=1)

    inline_re = re.compile(
        r"[ \t]*<svg\b[^>]*\bid=([\"'])canvas\1[^>]*>.*?</svg>",
        re.DOTALL | re.IGNORECASE,
    )
    if not inline_re.search(html):
        raise ValueError("index.html 中找不到内嵌的 canvas SVG")
    return inline_re.sub(lambda _: replacement, html, count=1)


def main() -> int:
    parser = argparse.ArgumentParser(description="把目录中的 SVG 地图同步到 index.html")
    parser.add_argument("--file", help="指定要使用的 SVG 文件名")
    parser.add_argument("--list", action="store_true", help="列出目录中的 SVG 文件")
    args = parser.parse_args()

    candidates = find_svgs()
    if args.list:
        if not candidates:
            print("目录中没有 .svg 文件")
        else:
            print("按修改时间从新到旧：")
            for path in candidates:
                print(f"  {path.name}")
        return 0

    try:
        svg_path = pick_svg(args.file)
        svg, svg_station_ids = read_svg(svg_path)
        html = INDEX.read_text(encoding="utf-8")
        html_station_ids = data_station_ids(html)
        updated = embed_svg(html, svg)
    except (OSError, ValueError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1

    if updated == html:
        print(f"index.html 已是最新（{svg_path.name}）")
    else:
        INDEX.write_text(updated, encoding="utf-8")
        print(f"已把 {svg_path.name} 嵌入 index.html")

    print(f"SVG 站点数：{len(svg_station_ids)}")

    missing_from_data = sorted(svg_station_ids - html_station_ids)
    missing_from_svg = sorted(html_station_ids - svg_station_ids)
    if missing_from_data or missing_from_svg:
        print("\n警告：SVG 站点与 index.html 的 stations 数据不一致。", file=sys.stderr)
        if missing_from_data:
            print("  SVG 中有、stations 中缺少：" + ", ".join(missing_from_data), file=sys.stderr)
        if missing_from_svg:
            print("  stations 中有、SVG 中缺少：" + ", ".join(missing_from_svg), file=sys.stderr)
        print("  地图图片会更新，但下拉列表和路线需要另外同步。", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
