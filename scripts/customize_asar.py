#!/usr/bin/env python3
"""Back up and patch ChatGPT/Codex app.asar after preview confirmation."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path


DEFAULT_ASAR = Path("/Applications/ChatGPT.app/Contents/Resources/app.asar")
MAIN_CSS = Path("webview/assets/app-CnsXMFE2.css")
UNPACK_GLOB = "*.node"


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_tool(name: str, fallback: Path | None = None) -> str:
    found = shutil.which(name)
    if found:
        return found
    if fallback and fallback.exists():
        return str(fallback)
    raise FileNotFoundError(f"Could not find required tool: {name}")


def ensure_asar(work: Path, node: str, npm: str) -> Path:
    asar_bin = work / "node_modules" / ".bin" / "asar"
    if asar_bin.exists():
        return asar_bin
    run([node, "-e", "process.exit(0)"])
    if not (work / "package.json").exists():
        run([npm, "init", "-y"], cwd=work)
    run([npm, "install", "@electron/asar"], cwd=work)
    return asar_bin


def node_eval(node: str, package: Path, script: str, cwd: Path) -> str:
    code = script.replace("__PACKAGE__", json.dumps(str(package)))
    return run([node, "-e", code], cwd=cwd).stdout.strip()


def unpacked_node_files(node: str, package: Path, cwd: Path) -> list[str]:
    code = r"""
const asar=require('@electron/asar');
const header=asar.getRawHeader(__PACKAGE__).header;
let files=[];
function walk(node,path='',parent=false){
  if(!node.files) return;
  for(const [name,child] of Object.entries(node.files)){
    const p=path+'/'+name;
    const u=!!child.unpacked;
    if(p.endsWith('.node') && (u || parent)) files.push(p);
    walk(child,p,u||parent);
  }
}
walk(header);
console.log(JSON.stringify(files.sort()));
"""
    return json.loads(node_eval(node, package, code, cwd))


def create_restore_script(outputs: Path, app_asar: Path, backup: Path) -> Path:
    outputs.mkdir(parents=True, exist_ok=True)
    restore = outputs / "restore-codex-original-theme.sh"
    restore.write_text(
        f"""#!/usr/bin/env bash
set -euo pipefail
APP_ASAR={json.dumps(str(app_asar))}
BACKUP_ASAR={json.dumps(str(backup))}
if [[ ! -f "$BACKUP_ASAR" ]]; then
  echo "Backup not found: $BACKUP_ASAR" >&2
  exit 1
fi
cp -p "$BACKUP_ASAR" "$APP_ASAR"
echo "Restored original Codex resource package."
echo "Restart ChatGPT/Codex to load the restored theme."
""",
        encoding="utf-8",
    )
    restore.chmod(0o755)
    return restore


def main() -> int:
    parser = argparse.ArgumentParser(description="Safely patch Codex app.asar with confirmed theme CSS.")
    parser.add_argument("--app-asar", default=str(DEFAULT_ASAR), help="Path to app.asar")
    parser.add_argument("--css", required=True, help="Confirmed CSS override file")
    parser.add_argument("--theme-name", required=True, help="Theme marker name")
    parser.add_argument("--outputs-dir", required=True, help="Directory for restore script")
    parser.add_argument("--work-dir", help="Temporary working directory")
    parser.add_argument("--node", help="Node executable; defaults to PATH node or ChatGPT bundled node")
    parser.add_argument("--npm", help="npm executable; defaults to PATH npm or ChatGPT bundled npm")
    parser.add_argument("--dry-run", action="store_true", help="Build and verify without replacing app.asar")
    parser.add_argument("--confirmed-preview", action="store_true", help="Required: user has approved preview")
    args = parser.parse_args()

    if not args.confirmed_preview:
        print("Refusing to modify resources without --confirmed-preview.", file=sys.stderr)
        return 2

    app_asar = Path(args.app_asar)
    css_file = Path(args.css)
    outputs = Path(args.outputs_dir)
    if not app_asar.exists():
        raise FileNotFoundError(app_asar)
    if not css_file.exists():
        raise FileNotFoundError(css_file)

    bundled_bin = Path("/Applications/ChatGPT.app/Contents/Resources/cua_node/bin")
    node = args.node or resolve_tool("node", bundled_bin / "node")
    npm = args.npm or resolve_tool("npm", bundled_bin / "npm")

    work_root = Path(args.work_dir) if args.work_dir else Path(tempfile.mkdtemp(prefix="codex-skin-"))
    work_root.mkdir(parents=True, exist_ok=True)
    asar_bin = ensure_asar(work_root, node, npm)

    original_hash = sha256(app_asar)
    original_native_files = unpacked_node_files(node, app_asar, work_root)
    backup = app_asar.with_name(f"{app_asar.name}.backup-before-skin-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
    if not args.dry_run:
        shutil.copy2(app_asar, backup)
        if sha256(backup) != original_hash:
            raise RuntimeError("Backup hash does not match original")
        restore = create_restore_script(outputs, app_asar, backup)
    else:
        restore = outputs / "restore-codex-original-theme.sh"

    unpacked = work_root / "asar-unpacked"
    if unpacked.exists():
        shutil.rmtree(unpacked)
    run([str(asar_bin), "extract", str(app_asar), str(unpacked)])

    css_path = unpacked / MAIN_CSS
    if not css_path.exists():
        candidates = sorted((unpacked / "webview" / "assets").glob("app-*.css"))
        if not candidates:
            raise FileNotFoundError("Could not find app CSS under webview/assets")
        css_path = max(candidates, key=lambda p: p.stat().st_size)

    marker = f"Codex local theme: {args.theme_name}"
    override = css_file.read_text(encoding="utf-8")
    if marker not in override:
        override = f"/* {marker}. */\n" + override
    css_path.write_text(css_path.read_text(encoding="utf-8") + "\n" + override + "\n", encoding="utf-8")

    new_asar = work_root / "app.patched.asar"
    if new_asar.exists():
        new_asar.unlink()
    unpacked_sidecar = work_root / "app.patched.asar.unpacked"
    if unpacked_sidecar.exists():
        shutil.rmtree(unpacked_sidecar)
    run([str(asar_bin), "pack", "--unpack", UNPACK_GLOB, unpacked.name, new_asar.name], cwd=work_root)

    new_native_files = unpacked_node_files(node, new_asar, work_root)
    missing_native_files = sorted(set(original_native_files) - set(new_native_files))
    if missing_native_files:
        raise RuntimeError("Native unpacked files missing after rebuild: " + ", ".join(missing_native_files))
    css_archive_path = str(css_path.relative_to(unpacked)).replace("\\", "/")
    patched_css = node_eval(
        node,
        new_asar,
        "const asar=require('@electron/asar'); console.log(asar.extractFile(__PACKAGE__,'"
        + css_archive_path.replace("'", "\\'")
        + "').toString('utf8').includes('"
        + marker.replace("'", "\\'")
        + "'))",
        work_root,
    )
    if patched_css != "true":
        raise RuntimeError("Theme marker not found in rebuilt package")

    if not args.dry_run:
        shutil.copy2(new_asar, app_asar)

    print(json.dumps({
        "app_asar": str(app_asar),
        "backup": str(backup) if not args.dry_run else None,
        "restore_script": str(restore),
        "original_sha256": original_hash,
        "new_sha256": sha256(new_asar),
        "native_node_files": len(new_native_files),
        "dry_run": args.dry_run,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
