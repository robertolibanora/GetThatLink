from flask import Flask, send_file, abort
from pathlib import Path
import os
import re

app = Flask(__name__)

# Directory base
BASE_DIR = Path(__file__).parent


@app.route("/")
def root():
    """Homepage - Template neutro con selezione dei file HTML disponibili"""
    
    # Carica il template
    template_file = BASE_DIR / "home.html"
    if not template_file.exists():
        return "<h1>Template home.html non trovato</h1>", 404
    
    template = template_file.read_text(encoding="utf-8")
    
    # Trova tutti i file HTML nella directory templates (escludendo home.html)
    templates_dir = BASE_DIR / "templates"
    html_files = []
    if templates_dir.exists():
        for file_path in templates_dir.glob("*.html"):
            if file_path.is_file():
                name = file_path.stem  # Nome senza estensione
                # Estrai il nome completo e la professione dal file HTML
                display_name = name.replace("_", " ").replace("-", " ").title()  # Fallback
                description = ""
                try:
                    html_content = file_path.read_text(encoding="utf-8")
                    # Cerca il tag <h1> per il nome completo
                    h1_match = re.search(r'<h1>([^<]+)</h1>', html_content)
                    if h1_match:
                        display_name = h1_match.group(1).strip()
                    # Cerca il tag <p class="description"> per la professione
                    desc_match = re.search(r'<p class="description">([^<]+)</p>', html_content)
                    if desc_match:
                        description = desc_match.group(1).strip()
                except:
                    pass  # Se non riesce a leggere, usa i valori di fallback
                
                html_files.append({
                    "name": name,
                    "display_name": display_name,
                    "url": f"/{name}",
                    "description": description
                })
    
    # Ordina per nome, ma metti liba prima di tutti
    def sort_key(item):
        name = item["name"]
        if name == "liba":
            return (0, name)  # Priorità 0 per liba
        elif name == "dileo":
            return (1, name)  # Priorità 1 per dileo
        return (2, name)  # Priorità 1 per gli altri
    
    html_files.sort(key=sort_key)
    
    # Genera le opzioni HTML
    links_html = ""
    for html_file in html_files:
        description_html = ""
        if html_file.get("description"):
            description_html = f'<p class="description">{html_file["description"]}</p>'
        links_html += f'<li class="link-item"><a href="{html_file["url"]}" class="link-button"><span class="link-name">{html_file["display_name"]}</span>{description_html}</a></li>\n'
    
    if not links_html:
        links_html = '<li class="link-item"><p style="padding: 20px; color: #999999;">Nessun file HTML trovato</p></li>'
    
    # Sostituisci il placeholder nel template
    html_content = template.replace("{links}", links_html)
    
    return html_content


@app.route("/<path:filename>")
def serve_static(filename: str):
    """Serve file statici (CSS, immagini, etc.) e pagine HTML"""
    # Prevenzione path traversal
    if ".." in filename or filename.startswith("/"):
        abort(400)
    
    file_path = BASE_DIR / filename
    
    # Directory permesse (css, logos, wallpapers, shared, templates, pwa, svg) o nella root
    allowed_dirs = {"css", "logos", "wallpapers", "shared", "templates", "pwa", "svg"}
    file_parent = file_path.parent
    
    # Verifica sicurezza: il file deve essere nella root o in una delle directory permesse
    is_root_file = file_parent == BASE_DIR
    is_allowed_subdir = file_parent.parent == BASE_DIR and file_parent.name in allowed_dirs
    
    if file_path.exists() and file_path.is_file() and (is_root_file or is_allowed_subdir):
        # Determina il mimetype
        mimetype = None
        if filename.endswith(".css"):
            mimetype = "text/css"
        elif filename.endswith((".png", ".jpg", ".jpeg", ".gif", ".JPG", ".PNG", ".JPEG", ".ico")):
            ext = filename.split(".")[-1].lower()
            mimetype = f"image/{ext}"
        elif filename.endswith((".svg", ".SVG")):
            mimetype = "image/svg+xml"
        elif filename.endswith(".html"):
            mimetype = "text/html"
        elif filename.endswith(".js"):
            mimetype = "application/javascript"
        elif filename.endswith(".json"):
            mimetype = "application/json"
        
        return send_file(
            str(file_path),
            mimetype=mimetype
        )
    
    # Se non è un file statico, prova a cercarlo come pagina HTML nella cartella templates
    # Controlla se esiste un file HTML con questo nome (senza estensione nel path)
    if "." not in filename:  # Se non ha estensione, potrebbe essere una pagina HTML
        templates_dir = BASE_DIR / "templates"
        html_file = templates_dir / f"{filename}.html"
        if html_file.exists() and html_file.is_file():
            return html_file.read_text(encoding="utf-8")
    
    abort(404)


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True, port=8000)
