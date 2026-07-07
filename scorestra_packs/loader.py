#!/usr/bin/env python3
"""Pack loader + registry + assess dispatcher.

Discovers scoring packs under scorestra_packs/, validates their MANIFEST (weights + bands
+ item_schema + source_project), dedups by behaviour fingerprint (weights + bands), and
runs the kernel's assess() over a batch. A pack contributes a domain score formula only;
the score -> classify -> aggregate machine lives once in scorestra_core.
"""

import hashlib
import importlib
import json
import os
import pkgutil

from scorestra_core.assess import assess

_RESERVED = {"loader", "_base"}
_REQUIRED_MANIFEST = ("name", "version", "weights", "bands", "item_schema", "source_project")
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _fingerprint(manifest):
    body = json.dumps({"weights": manifest["weights"], "bands": manifest["bands"]},
                      sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]


def discover_module_names(package="scorestra_packs"):
    pkg = importlib.import_module(package)
    names = []
    for _finder, name, _ispkg in pkgutil.iter_modules(pkg.__path__):
        short = name.split(".")[-1]
        if short in _RESERVED or short.startswith("__"):
            continue
        names.append(name)
    return sorted(names)


def _validate(mod, name):
    m = getattr(mod, "MANIFEST", None)
    if not isinstance(m, dict):
        return None, f"{name}: no MANIFEST dict"
    miss = [k for k in _REQUIRED_MANIFEST if not m.get(k)]
    if miss:
        return None, f"{name}: manifest missing {miss}"
    if not isinstance(m["weights"], dict) or not m["weights"]:
        return None, f"{name}: weights must be a non-empty dict"
    if not isinstance(m["bands"], list) or not m["bands"]:
        return None, f"{name}: bands must be a non-empty list"
    return m, ""


def load_packs(package="scorestra_packs"):
    """Load, validate, dedup packs. Returns {packs, dropped, errors}."""
    registry = {"packs": {}, "dropped": [], "errors": []}
    seen = {}
    for mod_name in discover_module_names(package):
        try:
            mod = importlib.import_module(f"{package}.{mod_name}")
        except Exception as exc:  # noqa: BLE001 — surfaced as an error entry
            registry["errors"].append(f"{mod_name}: import failed: {exc}")
            continue
        manifest, err = _validate(mod, mod_name)
        if err:
            registry["errors"].append(err)
            continue
        fp = _fingerprint(manifest)
        if fp in seen:
            registry["dropped"].append({"name": manifest["name"], "reason": f"duplicate_of:{seen[fp]}"})
            continue
        if not os.path.exists(os.path.join(_REPO_ROOT, manifest["item_schema"])):
            registry["errors"].append(f"{manifest['name']}: declared item_schema not found: {manifest['item_schema']}")
            continue
        seen[fp] = manifest["name"]
        registry["packs"][manifest["name"]] = {
            **manifest, "fingerprint": fp, "module": mod,
            "samples": getattr(mod, "SAMPLES", {}),
        }
    return registry


def run_assess(pack, inputs, now=""):
    """Run the kernel assess() with a pack's weights + bands over a batch of items."""
    items = inputs.get("items", [])
    return assess(items, pack["weights"], pack["bands"], now=now)
