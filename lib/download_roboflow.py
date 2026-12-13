"""
download_roboflow.py -- download Coral Quadrat 2 and Coral Quadrat MD from Roboflow Universe (YOLOv8 export) into
Pipeline-V2/data/raw/<name>/v<version>/, using Roboflow's REST API (no extra package needed).

The API key is asked for when the script runs (hidden input) or read from the ROBOFLOW_API_KEY environment variable of the
current terminal. It is never written to a file, printed, or logged. Run this in your own PowerShell window, not through
Claude Code:

    & $env:THESIS_PY Pipeline-V2\\ops\\tools\\download_roboflow.py --list                 # show the versions of both datasets
    & $env:THESIS_PY Pipeline-V2\\ops\\tools\\download_roboflow.py --dataset coral-quadrat-md --version 3
    & $env:THESIS_PY Pipeline-V2\\ops\\tools\\download_roboflow.py --dataset coral-quadrat-2 --version 9

Pick versions WITHOUT augmentation if one exists (the listing shows it): Ultralytics augments during training, and Roboflow's
augmented copies only add near-duplicates (they are detected and reduced to one copy in prepare_detector_data.py anyway).
Each download writes download_info.json (what was downloaded, when, zip SHA-256, version settings) next to the files.
Nothing is overwritten: a version folder that already exists is refused.
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402

API = "https://api.roboflow.com"


def key_from_env_file(path: Path) -> str:
    """Read the key from a .env-style file (KEY=VALUE lines, or a single bare value). Prefers a variable whose name contains
    ROBOFLOW, then one containing API_KEY. The value is returned, never printed or logged."""
    lines = [l.strip() for l in path.read_text(encoding="utf-8-sig").splitlines() if l.strip() and not l.strip().startswith("#")]
    pairs = []
    for l in lines:
        if "=" in l:
            k, v = l.split("=", 1)
            pairs.append((k.strip().removeprefix("export ").strip().upper(), v.strip().strip('"').strip("'")))
    value = None
    for want in ("ROBOFLOW", "API_KEY"):
        value = value or next((v for k, v in pairs if want in k and v), None)
    if value is None and len(lines) == 1 and "=" not in lines[0]:
        value = lines[0].strip('"').strip("'")
    if not value:
        raise SystemExit(f"no Roboflow key found in {path.name} (expected a line like ROBOFLOW_API_KEY=...)")
    if value.endswith("/"):                      # copy artefact seen on 2026-10-16 (key copied with a trailing slash)
        print(f"note: removed a trailing '/' from the key in {path.name} (fix the file to silence this)")
        value = value.rstrip("/")
    return value


def get_key(env_file: Path | None = None) -> str:
    if env_file is not None:
        key = key_from_env_file(env_file)
    else:
        key = os.environ.get("ROBOFLOW_API_KEY") or getpass.getpass("Roboflow API key (hidden): ")
    key = key.strip()
    if not key:
        raise SystemExit("no API key given")
    return key


def api_get(url: str, key: str, accept_202: bool = False) -> dict:
    """GET with the key as a parameter; errors are re-raised WITHOUT the URL (it would contain the key).
    With accept_202, HTTP 202 ('export is being generated') returns {'_pending': True, ...} so the caller can poll."""
    try:
        r = requests.get(url, params={"api_key": key}, timeout=120)
    except requests.RequestException as e:
        raise SystemExit(f"network error: {type(e).__name__}") from None
    if r.status_code == 202 and accept_202:
        try:
            body = r.json()
        except ValueError:
            body = {}
        return dict(body, _pending=True)
    if r.status_code != 200:
        raise SystemExit(f"Roboflow API returned HTTP {r.status_code} for {url.replace(API, '')} "
                         f"(check the API key, the project name and the version)")
    return r.json()


def list_versions(ds: dict, key: str) -> None:
    info = api_get(f"{API}/{ds['workspace']}/{ds['project']}", key)
    proj = info.get("project", {})
    print(f"\n== {ds['name']}: {proj.get('name', '?')} | images {proj.get('images', '?')} | classes {list((proj.get('classes') or {}).keys())}")
    for v in info.get("versions", []):
        vid = str(v.get("id", "")).split("/")[-1]
        aug = v.get("augmentation") or {}
        pre = v.get("preprocessing") or {}
        print(f"  version {vid:>3} | {v.get('name', '')!s:<28} | images {v.get('images', '?')} | splits {v.get('splits', {})}"
              f" | augmentation {'NONE' if not aug else list(aug.keys())} | preprocessing {list(pre.keys())}")


def safe_extract(zf: zipfile.ZipFile, dest: Path) -> int:
    """Extract without path traversal, absolute paths or symlinks (the zip is external, untrusted data)."""
    dest = dest.resolve()
    n = 0
    for m in zf.infolist():
        name = m.filename
        if name.startswith(("/", "\\")) or ".." in Path(name).parts or ":" in name:
            raise SystemExit(f"unsafe path in zip: {name!r}")
        if (m.external_attr >> 16) & 0o170000 == 0o120000:
            raise SystemExit(f"symlink in zip: {name!r}")
        target = (dest / name).resolve()
        if dest not in target.parents and target != dest:
            raise SystemExit(f"zip entry escapes the folder: {name!r}")
        zf.extract(m, dest)
        n += 0 if m.is_dir() else 1
    return n


def list_mine(key: str) -> None:
    """Projects in the workspace that owns the key (e.g. forks), with their versions."""
    me = api_get(f"{API}/", key)
    ws = me.get("workspace")
    info = api_get(f"{API}/{ws}", key)
    projects = (info.get("workspace") or {}).get("projects", [])
    print(f"workspace {ws}: {len(projects)} project(s)")
    for p in projects:
        slug = str(p.get("id", "")).split("/")[-1]
        print(f"\n-- project '{slug}' ({p.get('name')}) images {p.get('images')}")
        list_versions(dict(name=slug, workspace=ws, project=slug), key)


def download(ds: dict, version: int, fmt: str, key: str, tag: str | None = None) -> None:
    out = vc.RAW / ds["name"] / (tag or f"v{version}")
    if out.exists():
        raise SystemExit(f"{out} already exists; refusing to overwrite (delete it yourself to download again)")
    meta = api_get(f"{API}/{ds['workspace']}/{ds['project']}", key)
    vmeta = next((v for v in meta.get("versions", []) if str(v.get("id", "")).split("/")[-1] == str(version)), None)
    if vmeta is None:
        raise SystemExit(f"version {version} not found for {ds['name']} (use --list)")
    link = None
    for attempt in range(60):                       # Roboflow may need time to generate the export
        exp = api_get(f"{API}/{ds['workspace']}/{ds['project']}/{version}/{fmt}", key, accept_202=True)
        link = None if exp.get("_pending") else (exp.get("export") or {}).get("link")
        if link:
            break
        print(f"  export being prepared by Roboflow ({exp.get('progress', 'pending')}), attempt {attempt + 1}/60 ...")
        time.sleep(10)
    if not link:
        raise SystemExit("the export link did not become available; try again later")
    out.mkdir(parents=True)
    zpath = out / "export.zip"
    try:
        with requests.get(link, stream=True, timeout=600) as r:      # signed link; never printed
            r.raise_for_status()
            with open(zpath, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    except requests.RequestException as e:
        raise SystemExit(f"download failed: {type(e).__name__}") from None
    with zipfile.ZipFile(zpath) as zf:
        n_files = safe_extract(zf, out / "export")
    keep = {k: vmeta.get(k) for k in ("id", "name", "created", "images", "splits", "preprocessing", "augmentation")}
    info = dict(dataset=ds["name"], workspace=ds["workspace"], project=ds["project"], version=version, format=fmt,
                downloaded_at=datetime.now().isoformat(timespec="seconds"), zip_sha256=vc.sha256_file(zpath),
                zip_bytes=zpath.stat().st_size, files_extracted=n_files, version_meta=keep,
                project_licence=(meta.get("project") or {}).get("license"))
    (out / "download_info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(f"downloaded {ds['name']} v{version}: {n_files} files -> {out}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true", help="list the versions of both datasets")
    ap.add_argument("--check-key", action="store_true", help="ask Roboflow whether the key is valid (prints the workspace name only)")
    ap.add_argument("--dataset", help="dataset name from configs/datasets.json")
    ap.add_argument("--version", type=int)
    ap.add_argument("--env-file", type=Path, help="read the key from this .env file (never printed, logged or copied)")
    ap.add_argument("--list-mine", action="store_true", help="list the projects (e.g. forks) and versions in the key's own workspace")
    ap.add_argument("--workspace", help="download from this workspace instead of the one in datasets.json (e.g. your fork)")
    ap.add_argument("--project", help="project slug in that workspace")
    ap.add_argument("--tag", help="folder name under data/raw/<dataset>/ (default v<version>)")
    a = ap.parse_args()
    cfg = vc.load_config()
    key = get_key(a.env_file)
    if a.list_mine:
        list_mine(key)
        return
    if a.check_key:
        try:
            r = requests.get(f"{API}/", params={"api_key": key}, timeout=60)
        except requests.RequestException as e:
            raise SystemExit(f"network error: {type(e).__name__}") from None
        body = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
        print(f"key check: HTTP {r.status_code}; workspace: {body.get('workspace', '(none returned)')}; "
              f"key length {len(key)} characters; message: {str(body.get('error', body.get('message', '')))[:120]}")
        return
    if a.list:
        for ds in cfg["datasets"]:
            list_versions(ds, key)
        return
    ds = next((d for d in cfg["datasets"] if d["name"] == a.dataset), None)
    if ds is None or a.version is None:
        raise SystemExit(f"give --list, or --dataset {{{', '.join(d['name'] for d in cfg['datasets'])}}} --version N")
    if a.workspace or a.project:
        ds = dict(ds, workspace=a.workspace or ds["workspace"], project=a.project or ds["project"])
    download(ds, a.version, cfg["export_format"], key, a.tag)


if __name__ == "__main__":
    main()
