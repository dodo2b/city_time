#!/usr/bin/env python3
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
from html import escape
from datetime import datetime
from zoneinfo import ZoneInfo

from world_clock import get_city_timezone

HOST = "127.0.0.1"
PORT = 8000

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>City Time</title>
<style>
    body {{ font-family: system-ui, sans-serif; margin: 0; padding: 0; background: #f3f4f6; color: #111; }}
    .page {{ max-width: 720px; margin: 2rem auto; padding: 2rem; background: #fff; border-radius: 18px; box-shadow: 0 24px 80px rgba(15, 23, 42, 0.12); }}
    h1 {{ margin-top: 0; }}
    label {{ display: block; margin-bottom: 0.5rem; font-weight: 600; }}
    input[type="text"] {{ width: 100%; padding: 0.9rem 1rem; border: 1px solid #d1d5db; border-radius: 12px; margin-bottom: 1rem; font-size: 1rem; }}
    button {{ padding: 0.9rem 1.4rem; border: none; border-radius: 12px; background: #2563eb; color: white; font-weight: 700; cursor: pointer; }}
    button:hover {{ background: #1d4ed8; }}
    .card {{ padding: 1.2rem 1.4rem; border-radius: 16px; background: #eef2ff; margin-top: 1rem; }}
    .error {{ background: #fee2e2; color: #991b1b; }}
</style>
</head>
<body>
<div class="page">
<h1>City Time</h1>
<p>Entrez une ville pour obtenir l'heure locale.</p>
<form method="post" action="/">
    <label for="city">Ville</label>
    <input id="city" name="city" type="text" value="{city}" placeholder="Paris, Tokyo, New York..." required>
    <button type="submit">Voir l'heure</button>
</form>
{message_section}
{result_section}
</div>
</body>
</html>
"""


def build_section(text, css_class="card"):
    if not text:
        return ""
    return f"<div class=\"{css_class}\">{text}</div>"


class LocalRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        body = PAGE_TEMPLATE.format(
            city="",
            message_section="",
            result_section=""
        )
        self.wfile.write(body.encode("utf-8"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(length).decode("utf-8")
        params = parse_qs(data)
        city = params.get("city", [""])[0].strip()

        if not city:
            message_section = build_section("Veuillez entrer une ville.", css_class="card error")
            result_section = ""
        else:
            tz_name = get_city_timezone(city)
            if tz_name:
                try:
                    local_time = datetime.now(ZoneInfo(tz_name))
                    result_section = build_section(
                        f"<strong>{escape(city)}</strong>: {local_time:%Y-%m-%d %H:%M:%S} <br><small>Fuseau: {escape(tz_name)}</small>"
                    )
                    message_section = ""
                except Exception:
                    message_section = build_section(
                        "Fuseau horaire non reconnu pour cette ville.", css_class="card error"
                    )
                    result_section = ""
            else:
                message_section = build_section(
                    f"Ville non trouvée: {escape(city)}.", css_class="card error"
                )
                result_section = ""

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        body = PAGE_TEMPLATE.format(
            city=escape(city),
            message_section=message_section,
            result_section=result_section,
        )
        self.wfile.write(body.encode("utf-8"))

    def log_message(self, format, *args):
        return


def run_server():
    server = HTTPServer((HOST, PORT), LocalRequestHandler)
    print(f"Serveur local démarré: http://{HOST}:{PORT}")
    print("Ouvrez cette adresse dans votre navigateur.")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
