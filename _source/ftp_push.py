"""Objavljuje folder produkcija/ na Beotel FTP (/httpdocs).

Šalje samo ono što se promenilo između dva git commit-a:
    python _source/ftp_push.py <stari_commit> <novi_commit>   # razlika
    python _source/ftp_push.py --all                          # ceo folder
Dodaj --dry-run da samo ispiše šta bi uradio, bez povezivanja.

Fajl obrisan iz produkcija/ briše se i sa servera; sve ostalo na serveru
(fajlovi kojih nema u git-u, npr. Plesk-ovi) ostaje netaknuto.

Pristupni podaci: promenljive FTP_SERVER, FTP_USERNAME, FTP_PASSWORD
(GitHub Secrets u pipeline-u) ili, lokalno, ~/.beotel-ftp.netrc.
"""
import ftplib, netrc, os, subprocess, sys

LOCAL = "produkcija"
REMOTE = os.environ.get("FTP_REMOTE_DIR", "/httpdocs")
NETRC = os.environ.get("BEOTEL_NETRC", os.path.join(os.path.expanduser("~"), ".beotel-ftp.netrc"))


def credentials():
    if os.environ.get("FTP_SERVER"):
        return os.environ["FTP_SERVER"], os.environ["FTP_USERNAME"], os.environ["FTP_PASSWORD"]
    n = netrc.netrc(NETRC)
    host, (login, _a, password) = next(iter(n.hosts.items()))
    return host, login, password


def connect():
    host, login, password = credentials()
    ftp = ftplib.FTP_TLS(host, timeout=60)  # samo šifrovano; lozinka ne ide otvoreno
    ftp.login(login, password)
    ftp.prot_p()
    try:
        ftp.sendcmd("OPTS UTF8 ON")  # imena sa č/ć i razmacima
    except ftplib.all_errors:
        pass
    ftp.encoding = "utf-8"
    print("Povezano (FTPS):", host)
    return ftp


def changes(old, new):
    """(za slanje, za brisanje) — putanje relativne u odnosu na produkcija/."""
    if old.strip("0") == "" or subprocess.run(["git", "cat-file", "-e", old + "^{commit}"]).returncode:
        print("Nema prethodnog commit-a (%s) — šaljem ceo folder." % old[:7])
        return all_files(), []
    out = subprocess.run(["git", "diff", "--name-status", "-z", "--no-renames", old, new, "--", LOCAL],
                         check=True, capture_output=True).stdout.decode("utf-8")
    parts = [p for p in out.split("\0") if p]
    up, rm = [], []
    for status, path in zip(parts[::2], parts[1::2]):
        rel = path[len(LOCAL) + 1:]
        (rm if status == "D" else up).append(rel)
    return up, rm


def all_files():
    out = []
    for root, _d, files in os.walk(LOCAL):
        for f in files:
            out.append(os.path.relpath(os.path.join(root, f), LOCAL).replace(os.sep, "/"))
    return sorted(out)


def store(ftp, path, f):
    """Kao ftp.storbinary, ali bez čekanja TLS zatvaranja kanala za podatke:
    IIS FTP ga ne šalje, pa storbinary posle uspešnog prenosa visi u timeout."""
    ftp.voidcmd("TYPE I")
    conn = ftp.transfercmd("STOR " + path)
    try:
        while True:
            block = f.read(65536)
            if not block:
                break
            conn.sendall(block)
    finally:
        conn.close()
    ftp.voidresp()  # 226 = server potvrdio prenos


def ensure_dirs(ftp, rel, made):
    parts = rel.split("/")[:-1]
    for i in range(1, len(parts) + 1):
        d = REMOTE + "/" + "/".join(parts[:i])
        if d in made:
            continue
        try:
            ftp.mkd(d)
        except ftplib.error_perm:
            pass  # već postoji
        made.add(d)


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv
    if args == ["--all"]:
        up, rm = all_files(), []
    elif len(args) == 2:
        up, rm = changes(*args)
    else:
        sys.exit(__doc__)
    print("Za slanje: %d, za brisanje: %d" % (len(up), len(rm)))
    for r in up:
        print("  +", r)
    for r in rm:
        print("  -", r)
    if dry or not (up or rm):
        return
    ftp = connect()
    made = set()
    for rel in up:
        ensure_dirs(ftp, rel, made)
        with open(os.path.join(LOCAL, rel), "rb") as f:
            store(ftp, REMOTE + "/" + rel, f)
        print("  poslato:", rel)
    for rel in rm:
        try:
            ftp.delete(REMOTE + "/" + rel)
        except ftplib.error_perm as e:
            print("  (nije obrisano %s: %s)" % (rel, e))
    ftp.quit()
    print("Gotovo.")


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    main()
