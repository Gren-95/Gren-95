#!/usr/bin/env python3
"""Generate the tech stack pills in assets/stack and the matching README section.

Usage: python3 scripts/generate-stack.py path/to/font.ttf
Needs the fonttools package. Logos come from Simple Icons (https://simpleicons.org).
To add a tool, add its name and Simple Icons slug to STACK and run this again.
"""
import re
import sys
import urllib.request
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

STACK = {
    "Languages": {
        "Go": "go", "TypeScript": "typescript", "JavaScript": "javascript", "Python": "python",
        "Rust": "rust", "PHP": "php", "Bash": "gnubash",
    },
    "Web and data": {
        "Svelte": "svelte", "React": "react", "Next.js": "nextdotjs", "Node.js": "nodedotjs",
        "Bun": "bun", "Tailwind": "tailwindcss", "PostgreSQL": "postgresql", "MySQL": "mysql",
        "MariaDB": "mariadb", "SQLite": "sqlite",
    },
    "Infrastructure": {
        "Linux": "linux", "Docker": "docker", "Podman": "podman", "Proxmox": "proxmox",
        "Ansible": "ansible", "Terraform": "terraform", "Nginx": "nginx", "Caddy": "caddy",
        "GitHub Actions": "githubactions", "Prometheus": "prometheus",
    },
    "Homelab": {
        "TrueNAS": "truenas", "Tailscale": "tailscale", "WireGuard": "wireguard",
        "Home Assistant": "homeassistant",
    },
}
THEMES = {
    "dark": {"background": "#1c2430", "icon": "#33ccff", "text": "#f0f6fc"},
    "light": {"background": "#eaeef2", "icon": "#0e7490", "text": "#1f2328"},
}
LOGO_URL = "https://cdn.jsdelivr.net/npm/simple-icons@16.41.0/icons"
RAW_URL = "https://raw.githubusercontent.com/Gren-95/Gren-95/master/assets/stack"
ROOT = Path(__file__).resolve().parent.parent
HEIGHT, ICON_SIZE, PADDING, GAP, FONT_SIZE = 28, 16, 9, 6, 13


def fetch_logo(slug):
    with urllib.request.urlopen(f"{LOGO_URL}/{slug}.svg", timeout=20) as response:
        return re.search(r'<path[^>]* d="([^"]+)"', response.read().decode()).group(1)


def outline_text(font, text):
    """Return the text as SVG paths plus its width, so no viewer font is needed."""
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    paths, x = [], 0
    for char in text:
        glyph = glyphs[cmap[ord(char)]]
        pen = SVGPathPen(glyphs, ntos=lambda value: f"{value:g}")
        glyph.draw(pen)
        if pen.getCommands():
            paths.append(f'<path transform="translate({x:g})" d="{pen.getCommands()}"/>')
        x += glyph.width
    return "".join(paths), x


def render_pill(font, name, logo, colors):
    scale = FONT_SIZE / font["head"].unitsPerEm
    paths, text_width = outline_text(font, name)
    text_x = PADDING + ICON_SIZE + GAP
    width = round(text_x + text_width * scale + PADDING)
    baseline = (HEIGHT + font["OS/2"].sCapHeight * scale) / 2
    icon_y = (HEIGHT - ICON_SIZE) / 2
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{HEIGHT}" role="img" aria-label="{name}">'
        f'<rect width="{width}" height="{HEIGHT}" rx="6" fill="{colors["background"]}"/>'
        f'<path transform="translate({PADDING} {icon_y:g}) scale({ICON_SIZE / 24:.4f})" fill="{colors["icon"]}" d="{logo}"/>'
        f'<g transform="translate({text_x} {baseline:.2f}) scale({scale:.5f} -{scale:.5f})" fill="{colors["text"]}">{paths}</g>'
        "</svg>\n"
    )


def render_markup(name, slug):
    return (
        f'<picture><source media="(prefers-color-scheme: light)" srcset="{RAW_URL}/{slug}-light.svg">'
        f'<img src="{RAW_URL}/{slug}-dark.svg" alt="{name}" height="{HEIGHT}"></picture>'
    )


def main():
    font = TTFont(sys.argv[1])
    output = ROOT / "assets" / "stack"
    output.mkdir(parents=True, exist_ok=True)
    sections = []
    for title, tools in STACK.items():
        for name, slug in tools.items():
            logo = fetch_logo(slug)
            for theme, colors in THEMES.items():
                (output / f"{slug}-{theme}.svg").write_text(render_pill(font, name, logo, colors))
        pills = "\n".join(render_markup(name, slug) for name, slug in tools.items())
        sections.append(f"**{title}**\n\n<p>\n{pills}\n</p>\n")
    readme = ROOT / "README.md"
    intro = readme.read_text().split("## Tech stack")[0]
    readme.write_text(intro + "## Tech stack\n\n" + "\n".join(sections))


if __name__ == "__main__":
    main()
