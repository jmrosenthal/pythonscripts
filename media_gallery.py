#!/usr/bin/env python3
"""
Media Gallery Generator
Scans a directory for images, videos, and PDFs and generates a nice HTML gallery page.
"""

import os
import argparse
from pathlib import Path
from html import escape

# Supported file types
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.svg', '.ico', '.tiff', '.tif'}
VIDEO_EXTS = {'.mp4', '.webm', '.ogg', '.mov', '.avi', '.mkv', '.m4v'}
PDF_EXTS = {'.pdf'}

def get_media_files(directory: Path, recursive: bool = False):
    """Collect media files from the directory."""
    files = []
    if recursive:
        for root, _, filenames in os.walk(directory):
            for name in filenames:
                path = Path(root) / name
                files.append(path)
    else:
        for path in directory.iterdir():
            if path.is_file():
                files.append(path)
    
    # Filter and categorize
    media = {'images': [], 'videos': [], 'pdfs': []}
    for path in sorted(files, key=lambda p: p.name.lower()):
        ext = path.suffix.lower()
        if ext in IMAGE_EXTS:
            media['images'].append(path)
        elif ext in VIDEO_EXTS:
            media['videos'].append(path)
        elif ext in PDF_EXTS:
            media['pdfs'].append(path)
    return media

def generate_html(media, directory: Path, title: str = "Media Gallery"):
    """Generate a self-contained HTML gallery."""
    rel_dir = directory.resolve()
    
    html = f'''<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escape(title)}</title>
    <style>
        :root {{
            --bg: #0f0f0f;
            --card: #1a1a1a;
            --text: #e0e0e0;
            --accent: #3b82f6;
            --border: #2a2a2a;
        }}
        * {{ box-sizing: border-box; }}
        body {{
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: var(--bg);
            color: var(--text);
            margin: 0;
            padding: 2rem;
            line-height: 1.5;
        }}
        h1 {{
            margin-top: 0;
            font-weight: 600;
            font-size: 1.8rem;
        }}
        h2 {{
            margin-top: 2.5rem;
            font-size: 1.3rem;
            color: #aaa;
            border-bottom: 1px solid var(--border);
            padding-bottom: 0.5rem;
        }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 1.5rem;
            margin-top: 1rem;
        }}
        .card {{
            background: var(--card);
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid var(--border);
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        .card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 8px 24px rgba(0,0,0,0.4);
        }}
        .card img, .card video {{
            width: 100%;
            height: 200px;
            object-fit: cover;
            display: block;
            background: #111;
        }}
        .card video {{
            height: auto;
            max-height: 300px;
        }}
        .info {{
            padding: 0.75rem 1rem;
            font-size: 0.9rem;
            word-break: break-all;
        }}
        .info a {{
            color: var(--accent);
            text-decoration: none;
        }}
        .info a:hover {{
            text-decoration: underline;
        }}
        .pdf-card {{
            padding: 1.5rem;
            text-align: center;
        }}
        .pdf-icon {{
            font-size: 3rem;
            margin-bottom: 0.5rem;
        }}
        .count {{
            color: #888;
            font-size: 0.9rem;
        }}
        footer {{
            margin-top: 3rem;
            text-align: center;
            color: #666;
            font-size: 0.85rem;
        }}
    </style>
</head>
<body>
    <h1>{escape(title)}</h1>
    <p class="count">Verzeichnis: {escape(str(rel_dir))}</p>
'''
    
    # Images
    if media['images']:
        html += f'    <h2>Bilder <span class="count">({len(media["images"])})</span></h2>\n'
        html += '    <div class="grid">\n'
        for path in media['images']:
            rel = path.relative_to(rel_dir) if path.is_relative_to(rel_dir) else path.name
            html += f'''        <div class="card">
            <img src="{escape(str(rel))}" alt="{escape(path.name)}" loading="lazy">
            <div class="info"><a href="{escape(str(rel))}" target="_blank">{escape(path.name)}</a></div>
        </div>
'''
        html += '    </div>\n'
    
    # Videos
    if media['videos']:
        html += f'    <h2>Videos <span class="count">({len(media["videos"])})</span></h2>\n'
        html += '    <div class="grid">\n'
        for path in media['videos']:
            rel = path.relative_to(rel_dir) if path.is_relative_to(rel_dir) else path.name
            html += f'''        <div class="card">
            <video controls preload="metadata">
                <source src="{escape(str(rel))}" type="video/{path.suffix[1:]}">
                Dein Browser unterstützt das Video-Tag nicht.
            </video>
            <div class="info"><a href="{escape(str(rel))}" target="_blank">{escape(path.name)}</a></div>
        </div>
'''
        html += '    </div>\n'
    
    # PDFs
    if media['pdfs']:
        html += f'    <h2>PDFs <span class="count">({len(media["pdfs"])})</span></h2>\n'
        html += '    <div class="grid">\n'
        for path in media['pdfs']:
            rel = path.relative_to(rel_dir) if path.is_relative_to(rel_dir) else path.name
            html += f'''        <div class="card pdf-card">
            <div class="pdf-icon">📄</div>
            <div class="info">
                <a href="{escape(str(rel))}" target="_blank">{escape(path.name)}</a>
            </div>
            <iframe src="{escape(str(rel))}" style="width:100%; height:300px; border:none; margin-top:0.5rem; border-radius:8px; background:#fff;"></iframe>
        </div>
'''
        html += '    </div>\n'
    
    if not any(media.values()):
        html += '    <p>Keine Medien-Dateien gefunden.</p>\n'
    
    html += '''    <footer>Generiert mit Media Gallery Generator</footer>
</body>
</html>'''
    
    return html

def main():
    parser = argparse.ArgumentParser(
        description="Generiert eine HTML-Galerie für Bilder, Videos und PDFs in einem Verzeichnis."
    )
    parser.add_argument("directory", nargs="?", default=".", help="Verzeichnis mit den Medien (Standard: aktuelles Verzeichnis)")
    parser.add_argument("-o", "--output", default="gallery.html", help="Ausgabedatei (Standard: gallery.html)")
    parser.add_argument("-r", "--recursive", action="store_true", help="Auch Unterverzeichnisse durchsuchen")
    parser.add_argument("-t", "--title", default="Media Gallery", help="Titel der HTML-Seite")
    
    args = parser.parse_args()
    
    directory = Path(args.directory).resolve()
    if not directory.is_dir():
        print(f"Fehler: '{directory}' ist kein Verzeichnis.")
        return 1
    
    print(f"Durchsuche: {directory}")
    media = get_media_files(directory, recursive=args.recursive)
    
    total = sum(len(v) for v in media.values())
    print(f"Gefunden: {len(media['images'])} Bilder, {len(media['videos'])} Videos, {len(media['pdfs'])} PDFs")
    
    html_content = generate_html(media, directory, title=args.title)
    
    output_path = Path(args.output)
    # If output is just a filename, put it in the media directory
    if not output_path.is_absolute() and len(output_path.parts) == 1:
        output_path = directory / output_path
    
    output_path.write_text(html_content, encoding="utf-8")
    print(f"HTML-Galerie geschrieben: {output_path}")
    print(f"Öffne die Datei im Browser, um die Medien anzuzeigen.")
    
    return 0

if __name__ == "__main__":
    exit(main())
