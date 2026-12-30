"""Preuzima trenutnu produkciju (Beotel FTP) u _prod_backup/<datum>/.

Pristupni podaci se NE nalaze u projektu: čitaju se iz netrc fajla
(podrazumevano C:\\Users\\<vi>\\.beotel-ftp.netrc, ili putanja iz BEOTEL_NETRC):

    machine ftp.server.rs
    login korisnik
    password lozinka

Pokretanje iz korena projekta:
    python _source/ftp_pull.py            # preuzima /httpdocs
    python _source/ftp_pull.py /          # ceo FTP nalog (samo pregled)
Skripta samo čita sa servera; ništa ne menja i ne briše.
"""
import ftplib, netrc, os, sys, datetime

NETRC = os.environ.get("BEOTEL_NETRC", os.path.join(os.path.expanduser("~"), ".beotel-ftp.netrc"))


def connect():
    n = netrc.netrc(NETRC)
    if len(n.hosts) != 1:
        sys.exit("U %s treba da postoji tačno jedan 'machine' red." % NETRC)
    host, (login, _acct, password) = next(iter(n.hosts.items()))
    if host.startswith("UPISITE") or not password or password.startswith("UPISITE"):
        sys.exit("Popunite %s (server, korisničko ime, lozinka)." % NETRC)
    try:  # prvo šifrovano (FTPS), pa obično FTP ako server ne podržava
        ftp = ftplib.FTP_TLS(host, timeout=30)
        ftp.login(login, password)
        ftp.prot_p()
        print("Povezano (FTPS):", host)
    except ftplib.all_errors as e:
        print("FTPS nije uspeo (%s), pokušavam obični FTP." % type(e).__name__)
        ftp = ftplib.FTP(host, timeout=30)
        ftp.login(login, password)
        print("Povezano (FTP, nešifrovano):", host)
    try:  # bez ovoga server šalje „č“ kao „?“
        ftp.sendcmd("OPTS UTF8 ON")
    except ftplib.all_errors:
        pass
    ftp.encoding = "utf-8"
    return ftp


def is_dir(ftp, name):
    here = ftp.pwd()
    try:
        ftp.cwd(name)
        ftp.cwd(here)
        return True
    except ftplib.error_perm:
        return False


def pull(ftp, remote, local, stats):
    os.makedirs(local, exist_ok=True)
    ftp.cwd(remote)
    for name in sorted(ftp.nlst()):
        name = name.rsplit("/", 1)[-1]
        if name in (".", ".."):
            continue
        rpath = remote.rstrip("/") + "/" + name
        lpath = os.path.join(local, "".join("_" if c in '<>:"\\|?*' else c for c in name))
        if is_dir(ftp, rpath):
            pull(ftp, rpath, lpath, stats)
            ftp.cwd(remote)
        else:
            with open(lpath, "wb") as f:
                ftp.retrbinary("RETR " + rpath, f.write)
            stats[0] += 1
            stats[1] += os.path.getsize(lpath)
            print("  ", rpath)


def main():
    remote = sys.argv[1] if len(sys.argv) > 1 else "/httpdocs"
    ftp = connect()
    if remote != "/" and not is_dir(ftp, remote):
        print("Folder %s ne postoji. Sadržaj korena naloga:" % remote, ftp.nlst("/"))
        return
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    local = os.path.join("_prod_backup", stamp)
    stats = [0, 0]
    pull(ftp, remote, local, stats)
    ftp.quit()
    print("Preuzeto %d fajlova (%.1f MB) u %s" % (stats[0], stats[1] / 1e6, local))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    main()
