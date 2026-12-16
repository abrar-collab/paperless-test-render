# Idempotent demo provisioning for the Paperless-ngx test instance.
# Run with: python3 manage.py shell < provision.py
# Never prints passwords.
import hashlib
import os
from pathlib import Path

from django.contrib.auth.models import Group, Permission, User
from guardian.shortcuts import assign_perm

from documents.models import Correspondent, Document, DocumentType, StoragePath, Tag

DATA = Path(os.environ.get("PAPERLESS_DATA_DIR", "/usr/src/paperless/data"))
STATE = DATA / ".deepware-provision"
STATE.mkdir(parents=True, exist_ok=True)
LOG = "[provision]"


def log(msg):
    print(f"{LOG} {msg}", flush=True)


# ---------- groups (Mandanten) ----------
groups = {}
for key, gname in (("A", "Unternehmen A (Demo)"), ("B", "Unternehmen B (Demo)")):
    groups[key], created = Group.objects.get_or_create(name=gname)
    if created:
        log(f"created group {gname}")

# ---------- storage paths ----------
storage = {}
for key in ("A", "B"):
    sp, _ = StoragePath.objects.get_or_create(
        name=f"Unternehmen {key}",
        defaults={"path": f"Unternehmen-{key}/{{{{ created_year }}}}/{{{{ document_type }}}}/{{{{ title }}}}"},
    )
    sp.path = f"Unternehmen-{key}/{{{{ created_year }}}}/{{{{ document_type }}}}/{{{{ title }}}}"
    sp.matching_algorithm = StoragePath.MATCH_NONE
    sp.save()
    storage[key] = sp

# ---------- document types ----------
types = {}
for name in ("Eingangsrechnung", "Ausgangsrechnung", "E-Rechnung (XRechnung/ZUGFeRD)", "Gutschrift", "Lieferschein"):
    dt, _ = DocumentType.objects.get_or_create(name=name)
    if dt.matching_algorithm != DocumentType.MATCH_NONE:
        dt.matching_algorithm = DocumentType.MATCH_NONE
        dt.save()
    types[name] = dt

# ---------- tags ----------
tags = {}
colors = {"Mandant A": "#1f77b4", "Mandant B": "#ff7f0e", "bezahlt": "#2ca02c", "offen": "#d62728",
          "GoBD-archiviert": "#7f7f7f", "E-Rechnung": "#9467bd"}
for name, color in colors.items():
    t, created = Tag.objects.get_or_create(name=name)
    if created:
        t.color = color
        t.matching_algorithm = Tag.MATCH_NONE
        t.is_inbox_tag = False
        t.save()
    tags[name] = t

# ---------- correspondents (all fictitious) ----------
correspondents = {}
for name in ("Musterpapier GmbH", "Wellpappe Beispiel AG", "Fiktiv-Pack Test GmbH",
             "Beispielkunde Shop GmbH", "Musterhandel Beispiel e.K.",
             "Karton Demo Handel GmbH (Unternehmen A)", "Karton Demo Logistik GmbH (Unternehmen B)",
             "Lieferant GmbH (ZUGFeRD-Beispiel)"):
    c, _ = Correspondent.objects.get_or_create(name=name)
    if c.matching_algorithm != Correspondent.MATCH_NONE:
        c.matching_algorithm = Correspondent.MATCH_NONE
        c.save()
    correspondents[name] = c


# ---------- users ----------
def sync_password(user, env_name, created):
    pw = os.environ.get(env_name)
    if not pw:
        log(f"{env_name} not set; password for {user.username} unchanged")
        return
    marker = STATE / f"{user.username}.pwhash"
    digest = hashlib.sha256(pw.encode()).hexdigest()
    old = marker.read_text().strip() if marker.exists() else None
    if created or old != digest:
        user.set_password(pw)
        user.save()
        marker.write_text(digest)
        os.chmod(marker, 0o600)
        log(f"password set for {user.username}")


def perms(codenames):
    out = []
    for cn in codenames:
        p = Permission.objects.filter(codename=cn).first()
        if p is None:
            log(f"WARNING permission {cn} not found")
        else:
            out.append(p)
    return out


klaus, created = User.objects.get_or_create(username="klaus-demo")
klaus.is_staff = False
klaus.is_superuser = False
klaus.is_active = True
klaus.save()
sync_password(klaus, "KLAUS_DEMO_PASSWORD", created)
klaus.groups.set([groups["A"], groups["B"]])
klaus.user_permissions.set(perms([
    "view_document", "add_document",
    "view_tag", "view_documenttype", "view_correspondent", "view_storagepath", "view_savedview",
]))
log(f"user klaus-demo ready (created={created})")

bot_pw = os.environ.get("DEEPWARE_BOT_PASSWORD")
if bot_pw:
    bot, bcreated = User.objects.get_or_create(username="deepware-bot")
    bot.is_staff = True
    bot.is_superuser = True
    bot.is_active = True
    bot.save()
    sync_password(bot, "DEEPWARE_BOT_PASSWORD", bcreated)
    log(f"user deepware-bot ready (created={bcreated})")
else:
    log("DEEPWARE_BOT_PASSWORD not set; deepware-bot not provisioned")

# ---------- sample document metadata ----------
SAMPLES = {
    "A_Eingangsrechnung_Musterpapier_2026-0117.pdf": ("A", "Eingangsrechnung", "Musterpapier GmbH", ["bezahlt", "GoBD-archiviert"]),
    "A_Eingangsrechnung_Wellpappe_WB-44821.pdf": ("A", "Eingangsrechnung", "Wellpappe Beispiel AG", ["offen", "GoBD-archiviert"]),
    "B_Eingangsrechnung_Wellpappe_WB-45002.pdf": ("B", "Eingangsrechnung", "Wellpappe Beispiel AG", ["bezahlt", "GoBD-archiviert"]),
    "B_Eingangsrechnung_FiktivPack_FP-2026-339.pdf": ("B", "Eingangsrechnung", "Fiktiv-Pack Test GmbH", ["offen", "GoBD-archiviert"]),
    "A_Ausgangsrechnung_BeispielkundeShop_RE-A-2026-0042.pdf": ("A", "Ausgangsrechnung", "Beispielkunde Shop GmbH", ["bezahlt", "GoBD-archiviert"]),
    "A_Ausgangsrechnung_Musterhandel_RE-A-2026-0051.pdf": ("A", "Ausgangsrechnung", "Musterhandel Beispiel e.K.", ["offen", "GoBD-archiviert"]),
    "B_Ausgangsrechnung_BeispielkundeShop_RE-B-2026-0018.pdf": ("B", "Ausgangsrechnung", "Beispielkunde Shop GmbH", ["bezahlt", "GoBD-archiviert"]),
    "B_Ausgangsrechnung_Musterhandel_RE-B-2026-0023.pdf": ("B", "Ausgangsrechnung", "Musterhandel Beispiel e.K.", ["offen", "GoBD-archiviert"]),
    "A_Gutschrift_BeispielkundeShop_GS-A-2026-0007.pdf": ("A", "Gutschrift", "Beispielkunde Shop GmbH", ["GoBD-archiviert"]),
    "B_Lieferschein_Musterhandel_LS-B-2026-0112.pdf": ("B", "Lieferschein", "Musterhandel Beispiel e.K.", []),
    "A_E-Rechnung_ZUGFeRD_EN16931_Einfach.pdf": ("A", "E-Rechnung (XRechnung/ZUGFeRD)", "Lieferant GmbH (ZUGFeRD-Beispiel)", ["E-Rechnung", "offen", "GoBD-archiviert"]),
}

admin = User.objects.filter(username=os.environ.get("PAPERLESS_ADMIN_USER", "deepware")).first()


def assign_samples():
    done = 0
    for fname, (key, tname, cname, tagnames) in SAMPLES.items():
        for doc in Document.objects.filter(original_filename=fname):
            changed = False
            if doc.document_type_id != types[tname].id:
                doc.document_type = types[tname]; changed = True
            if doc.correspondent_id != correspondents[cname].id:
                doc.correspondent = correspondents[cname]; changed = True
            if doc.storage_path_id != storage[key].id:
                doc.storage_path = storage[key]; changed = True
            if admin is not None and doc.owner_id != admin.id:
                doc.owner = admin; changed = True
            if changed:
                doc.save()
            want = {tags[f"Mandant {key}"].id} | {tags[t].id for t in tagnames}
            if set(doc.tags.values_list("id", flat=True)) != want:
                doc.tags.set(list(want))
            assign_perm("view_document", groups[key], doc)
            # Make sure the file is stored under the rendered storage path
            # (saving triggers Paperless's rename/move handler).
            doc.refresh_from_db()
            if not doc.filename or "{" in doc.filename:
                try:
                    doc.save()
                    doc.refresh_from_db()
                    log(f"moved document {doc.pk} to {doc.filename}")
                except Exception as e:  # noqa: BLE001
                    log(f"WARNING could not move document {doc.pk}: {e!r}")
            done += 1
    return done


n = assign_samples()
log(f"structure ready; sample documents assigned: {n}/{len(SAMPLES)}")
