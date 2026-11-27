"""Fill a family's specimen template: inline fonts as base64 and substitute __PLACEHOLDERS__."""
import base64
import json
import os
import plistlib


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
    subs = [(k, b64(v)) for k, v in (fonts or {}).items()] + [(k, str(v)) for k, v in (values or {}).items()]
    for key, val in subs:
        if key not in t:
            raise KeyError(f"placeholder {key} not found in {template}")
        t = t.replace(key, val)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(t)
    return len(t)
