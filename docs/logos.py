"""Render the actual Fastfetch art with librsvg and DejaVu Sans Mono Bold."""
from html import escape
from pathlib import Path
import re
import subprocess

folder = Path(__file__).resolve().parent
profiles = [
    ('samurai', 'SAMURAI', '#ff435a'),
    ('arasaka', 'ARASAKA', '#ff363c'),
    ('david', 'EDGERUNNERS', '#54f78b'),
]
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="314">',
    '<rect width="840" height="314" rx="10" fill="#080b1b"/>',
    '<path d="M280 24V290 M560 24V290" stroke="#222945"/>',
    '<g font-family="DejaVu Sans Mono" font-weight="bold" font-size="7.2">',
]
for i, (stem, name, accent) in enumerate(profiles):
    center = i * 280 + 140
    lines = (folder.parent / 'terminal' / (stem + '.txt')).read_text().splitlines()
    width = max(len(re.sub(r'\$[12]', '', row)) for row in lines)
    for y, row in enumerate(lines):
        x = center - (width - 1) * 2.2
        color = accent
        for token in re.findall(r'\$[12]|.', row):
            if token in ('$1', '$2'):
                color = accent if token == '$1' else '#f8faff'
                continue
            if token != ' ':
                svg.append(f'<text x="{x:.2f}" y="{24+y*8.4:.2f}" text-anchor="middle" fill="{color}">{escape(token)}</text>')
            x += 4.4
    svg.append(f'<text x="{center}" y="291" text-anchor="middle" font-size="13" letter-spacing="2" fill="{accent}">{name}</text>')
svg.append('</g></svg>')
subprocess.run(['rsvg-convert', '--zoom', '3', '-o', folder / 'logos.png'],
               input=''.join(svg).encode(), check=True)
