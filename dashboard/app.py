#!/usr/bin/env python
"""LCEDA MCP 测试上位机（Flask）：浏览项目库、电路/芯片目录索引并做检索自测。

启动：
  python dashboard/app.py            # http://127.0.0.1:7860
  python dashboard/app.py --port 7860 --host 127.0.0.1
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from flask import Flask, abort, jsonify, render_template, request, send_from_directory  # noqa: E402

from lceda_mcp.catalog import CatalogStore  # noqa: E402
from lceda_mcp.config import get_settings  # noqa: E402

app = Flask(__name__, template_folder=str(Path(__file__).resolve().parent / "templates"))
app.config["JSON_AS_ASCII"] = False


def _settings():
    return get_settings()


def _mode_from_query() -> str:
    return request.args.get("mode", "preview")


def _template_context():
    settings = _settings()
    with CatalogStore(settings) as store:
        stats = store.stats()
        projects = store.list_projects()
    return {"stats": stats, "projects": projects}


@app.route("/")
def index():
    return render_template("index.html", **_template_context())


@app.route("/api/projects")
def api_projects():
    with CatalogStore() as store:
        return jsonify({"ok": True, "projects": store.list_projects(), "stats": store.stats()})


@app.route("/api/project/<project_id>")
def api_project(project_id: str):
    import json as _json

    with CatalogStore() as store:
        project = store.get_project(project_id)
        if project is None:
            abort(404)
        detail = dict(project)
        pcbs: list[str] = []
        for page in detail.get("pages", []):
            raw_pcbs = page.pop("pcbs_json", "[]")
            try:
                pcbs = _json.loads(raw_pcbs or "[]") or pcbs
            except Exception:
                pass
            raw_texts = page.pop("texts_json", "[]")
            try:
                page["texts"] = _json.loads(raw_texts or "[]")
            except Exception:
                page["texts"] = []
        detail["pcbs"] = pcbs
        detail["circuits"] = store.circuits_for_project(project["id"])
        detail["chips"] = store.chips_for_project(project["id"])
        return jsonify({"ok": True, "project": detail})


@app.route("/api/search")
def api_search():
    query = request.args.get("q", "")
    kind = request.args.get("kind", "all")
    limit = int(request.args.get("limit", "20"))
    with CatalogStore() as store:
        items = store.search(query=query, kind=kind, limit=limit)
    return jsonify({"ok": True, "query": query, "kind": kind, "total": len(items), "items": items})


@app.route("/api/circuit/<path:circuit_id>")
def api_circuit(circuit_id: str):
    with CatalogStore() as store:
        circuit = store.get_circuit(circuit_id)
    if circuit is None:
        abort(404)
    return jsonify({"ok": True, "circuit": circuit})


@app.route("/api/chip/<path:chip_id>")
def api_chip(chip_id: str):
    with CatalogStore() as store:
        chip = store.get_chip(chip_id)
    if chip is None:
        abort(404)
    return jsonify({"ok": True, "chip": chip})


@app.route("/api/reindex", methods=["POST"])
def api_reindex():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "catalog_build.py")],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT), timeout=600,
    )
    return jsonify({"ok": proc.returncode == 0, "stdout": proc.stdout[-3000:], "stderr": proc.stderr[-1500:]})


@app.route("/renders/<path:filename>")
def serve_render(filename: str):
    for base in (ROOT / "library" / "renders", ROOT / "reference" / "renders"):
        if (base / filename).is_file():
            return send_from_directory(base, filename)
    abort(404)


@app.route("/static/<path:filename>")
def serve_static(filename: str):
    base = Path(__file__).resolve().parent / "static"
    return send_from_directory(base, filename)


@app.after_request
def add_headers(response):
    response.headers["Cache-Control"] = "no-store"
    return response


def main() -> None:
    parser = argparse.ArgumentParser(description="LCEDA MCP 测试上位机")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7860)
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()
