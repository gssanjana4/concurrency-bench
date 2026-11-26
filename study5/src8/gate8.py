"""Study 5 spend gate: no paid call before the OSF registration is confirmed archived, except the registered pilot.

If the OSF registration is embargoed, its API record is readable only when signed in (an embargo's approval window
can hold pending_embargo_approval true for up to 48 h; plan the filing before the Anthropic credit deadline). After filing, the OSF API record
of the registration (``GET https://api.osf.io/v2/registrations/<id>/``, read in the author's signed-in browser) is saved
byte for byte as ``.study5_osf_api.json`` in the study5 folder, and ``.study5_registered`` is written with:

    osf: https://osf.io/<id>
    archiving: complete
    api_sha256: <sha256 of .study5_osf_api.json>
    checked_utc: <time of the API read>

:func:`check` refuses unless both files exist, the hash matches, and the saved record shows the registration with
``archiving`` false, not withdrawn, no pending approval, a ``date_registered``, a title naming Study 5, and an id that
is not one of the Study 1 to 3 registrations (the title rule also keeps the Study 4 registration out). This is
Study 4's gate (src7/gate7.py) with the Study 5 names.

The pilot (PREREGISTRATION_STUDY5.md, "Pilot") runs before filing, so it cannot pass this gate. :func:`pilot_problems`
admits a paid call without the registration only for exactly the registered pilot cells: the three Part B models,
``locks_s2text`` only, n = 3, the pilot instances (40 and 41), an output directory under ``results8/pilot``, the
pilot caps or lower (Anthropic $3, OpenRouter $4, total $7), and only while ``.study5_registered`` does not
exist (the pilot comes before the filing, never after). A main-phase call must never use a pilot instance.

``run_conc_study5.sh``, ``run_conc_s5pilot.sh``, ``run8.py``, the batch driver and the preflight call it before any
paid call (never in ``--dry-run``)::

    python3 src8/gate8.py            # prints OK or the reason, exit 0 or 3
    python3 src8/gate8.py --pilot    # OK if the pilot may still run (no registration marker yet)
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from typing import Iterable, List, Mapping, Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MARKER_NAME, API_NAME = ".study5_registered", ".study5_osf_api.json"
MARKER = os.path.join(ROOT, MARKER_NAME)
API_FILE = os.path.join(ROOT, API_NAME)
PRIOR_IDS = ("a5vec", "zj3an", "3pa4k")  # Studies 1, 2 and 3 (Study 4's title names Study 4, which the title rule refuses)
TITLE_TOKEN = "Study 5"


def check(root: str = ROOT) -> List[str]:
    """Reasons to refuse (empty: the registration is confirmed archived)."""
    marker, api_file = os.path.join(root, MARKER_NAME), os.path.join(root, API_NAME)
    if not os.path.isfile(marker):
        return [f"{MARKER_NAME} is missing: Study 5 is not registered yet"]
    if not os.path.isfile(api_file):
        return [f"{API_NAME} (the saved OSF API record) is missing"]
    lines = dict(ln.split(":", 1) for ln in open(marker).read().splitlines() if ":" in ln)
    lines = {k.strip(): v.strip() for k, v in lines.items()}
    bad: List[str] = []
    m = re.fullmatch(r"https://osf\.io/([a-z0-9]{5})/?", lines.get("osf", ""))
    if not m:
        return ["the marker has no 'osf: https://osf.io/<id>' line"]
    rid = m.group(1)
    if rid in PRIOR_IDS:
        bad.append(f"osf.io/{rid} is an earlier study's registration")
    if lines.get("archiving") != "complete":
        bad.append("the marker lacks 'archiving: complete'")
    raw = open(api_file, "rb").read()
    if lines.get("api_sha256") != hashlib.sha256(raw).hexdigest():
        bad.append(f"api_sha256 in the marker does not match {API_NAME}")
    try:
        data = json.loads(raw)["data"]
        attr = data["attributes"]
    except Exception as e:  # noqa: BLE001
        return bad + [f"{API_NAME} is not an OSF registration record ({type(e).__name__})"]
    if data.get("id") != rid or data.get("type") != "registrations":
        bad.append(f"the saved record is {data.get('type')}/{data.get('id')}, not registrations/{rid}")
    if attr.get("archiving") is not False:
        bad.append(f"archiving is {attr.get('archiving')!r}, not false")
    for k in ("withdrawn", "pending_registration_approval", "pending_embargo_approval", "pending_withdrawal"):
        if attr.get(k):
            bad.append(f"{k} is true")
    if not attr.get("date_registered"):
        bad.append("no date_registered")
    if TITLE_TOKEN not in str(attr.get("title", "")):
        bad.append(f"the registration title does not name {TITLE_TOKEN}")
    return bad


def _caps(specs: Optional[Iterable[str]]) -> dict:
    out = {}
    for s in specs or ():
        k, _, v = str(s).partition("=")
        if k:
            out[k] = float(v)
    return out


def pilot_problems(models: Sequence[str], configs: Sequence[str], agents: int, instances: Sequence[int], out: str,
                   family_caps: Optional[Iterable[str]], total_cap: Optional[float], root: str = ROOT) -> List[str]:
    """Reasons a paid pilot call is not one of the registered pilot cells (empty: allowed)."""
    import plan8 as P  # noqa: PLC0415 - the registered pilot constants
    bad: List[str] = []
    if os.path.isfile(os.path.join(root, MARKER_NAME)):
        bad.append(f"{MARKER_NAME} exists: the pilot runs before the filing, never after it")
    extra = [m for m in models if m not in P.PART_B_MODELS]
    if extra:
        bad.append(f"pilot models are {list(P.PART_B_MODELS)} only, not {extra}")
    if list(configs) != list(P.PILOT_CONFIGS):
        bad.append(f"the pilot runs {list(P.PILOT_CONFIGS)} only, not {list(configs)}")
    if agents != P.N_B:
        bad.append(f"the pilot runs n = {P.N_B}, not n = {agents}")
    if not instances or not set(instances) <= set(P.PILOT_INSTANCES):
        bad.append(f"pilot instances are {list(P.PILOT_INSTANCES)}, not {list(instances)}")
    parts = os.path.normpath(os.path.abspath(out)).split(os.sep)
    if not any(parts[i:i + 2] == ["results8", "pilot"] for i in range(len(parts) - 1)):
        bad.append(f"pilot output must be under results8/pilot, not {out}")
    caps = _caps(family_caps)
    for fam, cap in P.PILOT_CAPS.items():
        if caps.get(fam, float("inf")) > cap + 1e-9:
            bad.append(f"pilot cap for {fam} must be set and at most ${cap:.2f} (got {caps.get(fam)})")
    if total_cap is None or total_cap > P.PILOT_TOTAL_CAP + 1e-9:
        bad.append(f"pilot total cap must be set and at most ${P.PILOT_TOTAL_CAP:.2f} (got {total_cap})")
    return bad


def main_problems(instances: Sequence[int], family_caps: Optional[Iterable[str]], total_cap: Optional[float]) -> List[str]:
    import plan8 as P  # noqa: PLC0415
    bad: List[str] = []
    if set(instances) & set(P.PILOT_INSTANCES):
        bad.append(f"pilot instances {sorted(set(instances) & set(P.PILOT_INSTANCES))} are never main-phase data")
    if set(instances) & set(P.STUDY4_INSTANCES):
        bad.append("instances 0 to 15 were used by Study 4")
    caps = _caps(family_caps)
    for fam, cap in caps.items():
        if fam in P.CAPS and cap > P.CAPS[fam] + 1e-9:
            bad.append(f"cap for {fam} ${cap:.2f} above the registered ${P.CAPS[fam]:.2f}")
    if total_cap is not None and total_cap > P.TOTAL_CAP + 1e-9:
        bad.append(f"total cap ${total_cap:.2f} above the registered ${P.TOTAL_CAP:.2f}")
    return bad


def preflight_problems(dry_run: bool, phase: str, models: Sequence[str], root: str = ROOT) -> List[str]:
    """The preflight's gate: the registration (main phase), or, before the pilot, no marker and Part B models only."""
    import plan8 as P  # noqa: PLC0415
    if dry_run:
        return []
    if phase == "pilot":
        bad = [f"{MARKER_NAME} exists: the pilot runs before the filing"] if os.path.isfile(os.path.join(root, MARKER_NAME)) else []
        extra = [m for m in models if m not in P.PART_B_MODELS]
        return bad + ([f"pilot preflight is for {list(P.PART_B_MODELS)} only, not {extra}"] if extra else [])
    return check(root)


def require(dry_run: bool, phase: str = "main", models: Sequence[str] = (), configs: Sequence[str] = (), agents: int = 2,
            instances: Sequence[int] = (), out: str = "", family_caps: Optional[Iterable[str]] = None,
            total_cap: Optional[float] = None, root: str = ROOT) -> List[str]:
    """For the runners: nothing to check in a dry run; the pilot rules in the pilot phase; else the registration."""
    if dry_run:
        return []
    if phase == "pilot":
        return pilot_problems(models, configs, agents, instances, out, family_caps, total_cap, root)
    return check(root) + main_problems(instances, family_caps, total_cap)


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--pilot" in argv:
        if os.path.isfile(MARKER):
            print(f"REFUSING the pilot: {MARKER_NAME} exists (the pilot runs before the filing)")
            return 3
        print("OK: no Study 5 registration marker yet; the pilot may run (registered pilot cells only)")
        return 0
    bad = check()
    if bad:
        print("REFUSING (no paid call): " + "; ".join(bad))
        return 3
    print("OK: the Study 5 registration is confirmed archived")
    return 0


if __name__ == "__main__":
    sys.exit(main())
