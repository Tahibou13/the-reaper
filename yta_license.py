#!/usr/bin/env python3
"""Contrôleur de licence YTA.

L'application peut appeler :
    from yta_license import require
    require()

Dépendance : python -m pip install cryptography
"""

import base64
import hashlib
import json
import os
import platform
import subprocess
import sys
import uuid
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization

# Clé publique uniquement : elle permet de vérifier, jamais de signer.
PUBLIC_KEY_PEM = b"""-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEA4xit8CAie/m2DDboWQx7LdFbrcNK1jC42lWgH/v6l/o=
-----END PUBLIC KEY-----
"""


class LicenseError(Exception):
    """A missing, unreadable, or invalid signed licence."""


ROOT = Path(__file__).resolve().parent
KEY_FILE = str(ROOT / "yta_license.key")
if not Path(KEY_FILE).is_file() and (ROOT / "yta_licence.key").is_file():
    KEY_FILE = str(ROOT / "yta_licence.key")
OWNER = "Papa Tahibou TALL"
# Membership is represented by an issued signed licence; no parallel member list.
OWNER_MEMBERS = frozenset()

# Local state only. No remote check-in endpoint is configured in this copy.
DEVICE_STATE = {"state": "local"}
DEVICES = {}
MACHINE_CACHE = {}


def verifier_licence(chemin=None):
    """Retourne (True, message) si la licence est authentique, sinon (False, message)."""
    if chemin is not None:
        fichier = Path(chemin)
    else:
        dossier = Path(__file__).resolve().parent
        # Accepte les deux orthographes pour faciliter la compatibilité.
        candidats = (dossier / "yta_license.key", dossier / "yta_licence.key")
        fichier = next((p for p in candidats if p.is_file()), candidats[0])

    try:
        document = json.loads(fichier.read_text(encoding="utf-8"))
        payload = document["payload"]
        signature = base64.b64decode(document["signature"], validate=True)
        message = json.dumps(
            payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")

        cle_publique = serialization.load_pem_public_key(PUBLIC_KEY_PEM)
        cle_publique.verify(signature, message)

        if payload.get("product") != "YTA":
            return False, "Cette licence ne correspond pas au logiciel YTA."
        proprietaire = payload.get("owner")
        if not isinstance(proprietaire, str) or not proprietaire.strip():
            return False, "Le propriétaire de la licence est invalide."

        return True, f"Licence valide. Propriétaire : {proprietaire}"

    except FileNotFoundError:
        return False, f"Fichier de licence introuvable : {fichier}"
    except InvalidSignature:
        return False, "Signature invalide : licence modifiée ou non authentique."
    except (KeyError, ValueError, TypeError, json.JSONDecodeError):
        return False, "Fichier de licence illisible ou mal formé."
    except Exception as exc:
        return False, f"Erreur lors du contrôle : {exc}"


def check(chemin=None):
    """Return the verified licence payload or raise LicenseError."""
    valide, message = verifier_licence(chemin)
    if not valide:
        raise LicenseError(message)
    fichier = Path(chemin) if chemin is not None else Path(KEY_FILE)
    try:
        document = json.loads(fichier.read_text(encoding="utf-8"))
        payload = document["payload"]
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise LicenseError("Fichier de licence illisible ou mal formé.") from exc
    return dict(payload)


def renew():
    """Re-read the local signed licence; renewal is issued by the owner, not online here."""
    return check()


def member_hash(payload):
    """Stable pseudonymous id for the recipient in a signed licence, or empty if absent."""
    if not isinstance(payload, dict):
        return ""
    member = str(payload.get("member") or payload.get("id") or "").strip()
    if not member:
        return ""
    return hashlib.sha256(("yta-member-v1|" + member).encode("utf-8")).hexdigest()


def _login():
    """Recipient identifier from the signed licence, when one was supplied."""
    try:
        return str(check().get("member") or "")
    except LicenseError:
        return ""


def device_code():
    """Return a stable, non-reversible local device identifier for support displays."""
    raw = f"yta-device-v1|{platform.node()}|{uuid.getnode():012x}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12].upper()


def device_check(payload=None, background=False, offline=False):
    """Validate locally. There is no configured remote revocation/device service."""
    current = check()
    DEVICE_STATE.update(state="local", checked=True, device=device_code())
    return current


def _checkin_later(*args, **kwargs):
    """Compatibility no-op: online check-in is unavailable until a real service is configured."""
    return None


def _pass_new(*args, **kwargs):
    """No job-pass token is required while the optional update gate is inactive."""
    return None


def update_stop(root=None):
    """No update can stop work when no official update source is configured."""
    return None


def update_warned(*args, **kwargs):
    """Compatibility no-op for the retired update warning timer."""
    return None


OFFICIAL_URL = ""


def update_gate(*args, **kwargs):
    """Compatibility result: automatic updates are unconfigured, so do not block work."""
    return {"state": "ok", "configured": False, "reason": "No official update repository is configured."}


def _ref_sha(root=None, ref="HEAD"):
    """Resolve a local Git ref, or return None when this copy has no Git metadata."""
    cwd = str(root or ROOT)
    try:
        r = subprocess.run(["git", "-C", cwd, "rev-parse", "--verify", str(ref)],
                           capture_output=True, text=True, timeout=8)
        value = r.stdout.strip()
        return value if r.returncode == 0 and len(value) in (40, 64) else None
    except (OSError, subprocess.SubprocessError):
        return None


def _roots():
    """No legacy account or repository roots are stored in the local signed licence."""
    return []


def _is_anc(root, ancestor, descendant):
    """Check local Git ancestry; None means this checkout cannot answer."""
    try:
        r = subprocess.run(["git", "-C", str(root or ROOT), "merge-base", "--is-ancestor",
                            str(ancestor), str(descendant)], capture_output=True, timeout=8)
        return r.returncode == 0 if r.returncode in (0, 1) else None
    except (OSError, subprocess.SubprocessError):
        return None


_LOCK_EXPORTS = {"LOCK", "YtLock", "Busy", "QUEUE", "GAP", "holder", "_tickets",
                 "_lock_stale", "downloads", "downloading", "DL_DIR"}

def __getattr__(name):
    """Expose the existing YouTube lock API for legacy callers without copying its implementation."""
    if name in _LOCK_EXPORTS:
        from studio import ytlock
        aliases = {"_lock_stale": "_lock_stale"}
        return getattr(ytlock, aliases.get(name, name))
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(set(globals()) | _LOCK_EXPORTS)


def require(chemin=None):
    """Exige une licence valide. Arrête le démarrage si elle est absente ou invalide.

    Retourne True lorsque la licence est valide ; sinon lève SystemExit(1).
    """
    valide, message = verifier_licence(chemin)
    if not valide:
        raise SystemExit(f"ERREUR DE LICENCE YTA : {message}")
    return True


if __name__ == "__main__":
    args = list(sys.argv[1:])
    if args and args[0] == "gate":
        result = update_gate()
        print(json.dumps(result, ensure_ascii=False) if "--json" in args else result["reason"])
        raise SystemExit(0)
    if args and args[0] in {"check", "renew"}:
        args.pop(0)
    licence_path = next((a for a in args if not a.startswith("-")), None)
    ok, message = verifier_licence(licence_path)
    print(message)
    raise SystemExit(0 if ok else 1)
