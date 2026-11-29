"""Fill a family's specimen template: inline fonts as base64 and substitute __PLACEHOLDERS__.

The parts every family's specimen shares are snippets in data/specimen/, filled
wherever a template has their placeholder: __RV_HEAD_SCRIPT__ (saved theme and
embedded mode, before first paint), __RV_TOGGLE_SCRIPT__ (light/dark toggle that
follows the q78717.github.io wrapper when embedded), __RV_DARK_PALETTE__ (the
site palette's dark tokens) and __RV_TOGGLE_CSS__ (the toggle button).
"""
import base64
import json
import os
import plistlib
from importlib import resources

SHELL = {
    "__RV_HEAD_SCRIPT__": "head.js",
    "__RV_TOGGLE_SCRIPT__": "toggle.js",
    "__RV_DARK_PALETTE__": "dark.css",
    "__RV_TOGGLE_CSS__": "toggle.css",
}


def shell_snippet(name):
    return resources.files("font_tools").joinpath("data/specimen", name).read_text(encoding="utf-8")


def b64(path):
    with open(path, "rb") as fh:
        return base64.b64encode(fh.read()).decode()


def kern_pairs(ufo_path):
    """Number of kerning pairs (first, second) in a UFO's kerning.plist; 0 when it has none."""
    kplist = os.path.join(ufo_path, "kerning.plist")
    if not os.path.exists(kplist):
        return 0
    with open(kplist, "rb") as fh:
        return sum(len(v) for v in plistlib.load(fh).values())


def to_json(data, ensure_ascii=True):
    return json.dumps(data, separators=(",", ":"), ensure_ascii=ensure_ascii)


def fill(template, out, fonts=None, values=None):
    """Write `template` to `out` with placeholders replaced.

    fonts   {placeholder: font file} — each file is inlined as base64
    values  {placeholder: text}
    Placeholders are replaced in the order given, fonts first. Raises if a
    placeholder is missing from the template, so a renamed key fails the build.
    """
    with open(template, encoding="utf-8") as fh:
        t = fh.read()
    for key, name in SHELL.items():         # shared shell first; optional per template
        if key in t:
            t = t.replace(key, shell_snippet(name))
    subs = [(k, b64(v)) for k, v in (fonts or {}).items()] + [(k, str(v)) for k, v in (values or {}).items()]
    for key, val in subs:
        if key not in t:
            raise KeyError(f"placeholder {key} not found in {template}")
        t = t.replace(key, val)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(t)
    return len(t)
