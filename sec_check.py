"""Read-only security check of the machine the app runs on (no changes, no sudo). Shown in Settings > Security check.
Each item: {"s": "OK"|"WARN"|"INFO", "t": title, "d": detail}"""
import glob, os, re, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))


def _sh(cmd, t=5):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=t).stdout
    except Exception:
        return ""


def run(https=False):
    out = []
    add = lambda s, t, d="": out.append({"s": s, "t": t, "d": d})
    add("OK" if https else "WARN", "HTTPS", "Is request HTTPS se aayi" if https else "Ye request bina HTTPS ke aayi: password seedha internet par jata hai. Domain + HTTPS lagao")
    add("WARN" if os.geteuid() == 0 else "OK", "App kis user se chal raha hai", "root se chal raha hai: hack hua to poori machine gayi. Alag user se chalao" if os.geteuid() == 0 else "normal user (root nahi)")
    # open ports
    ls = _sh(["ss", "-tln"])
    ports = {}
    for ln in ls.splitlines()[1:]:
        m = re.search(r"(\S+):(\d+)\s+\S+\s*$", ln)
        if m:
            ports.setdefault(m.group(2), set()).add(m.group(1))
    world = sorted(int(p) for p, a in ports.items() if any(x in ("0.0.0.0", "*", "[::]", "::") for x in a))
    if ls:
        add("INFO", "Duniya ke liye khule ports (server par)", ", ".join(map(str, world)) or "koi nahi")
        bad = [p for p in world if p in (3306, 5432, 6379, 27017, 9200, 11211, 2375)]
        add("WARN" if bad else "OK", "Database / risky ports", ("Khule hain: %s. Inhe band karo" % bad) if bad else "koi database port bahar khula nahi")
        add("WARN" if 8000 in world else "OK", "App ka port 8000", "Sab ke liye khula hai (AWS Security Group mein bhi band karo, HTTPS 443 ke peeche rakho)" if 8000 in world else "sirf local")
    else:
        add("INFO", "Ports", "ss command nahi mila")
    # ssh
    cfg = ""
    for f in ["/etc/ssh/sshd_config"] + sorted(glob.glob("/etc/ssh/sshd_config.d/*.conf")):
        try:
            cfg += open(f).read() + "\n"
        except OSError:
            pass
    if cfg:
        def val(k):
            m = re.findall(r"^\s*%s\s+(\S+)" % k, cfg, re.I | re.M)
            return m[-1].lower() if m else None
        pa, pr = val("PasswordAuthentication"), val("PermitRootLogin")
        add("WARN" if pa != "no" else "OK", "SSH password login", "chalu (ya default). Sirf key se login rakho: PasswordAuthentication no" if pa != "no" else "band, sirf key")
        add("WARN" if pr in ("yes",) else "OK", "SSH root login", "root se SSH allowed hai" if pr == "yes" else "root SSH nahi")
    else:
        add("INFO", "SSH config", "padh nahi paya")
    # secrets files
    risky = []
    for pat in ("*.db", ".env", "*.key", "*.pem", "secrets*", "*.json"):
        for f in glob.glob(os.path.join(HERE, pat)):
            try:
                if os.stat(f).st_mode & 0o004 and re.search(r"(\.db$|\.env$|key|pem|secret)", f, re.I):
                    risky.append(os.path.basename(f))
            except OSError:
                pass
    add("WARN" if risky else "OK", "Secrets / database files ki permission", ("Sab padh sakte hain: %s. chmod 600 karo" % ", ".join(risky[:6])) if risky else "koi bhi key/db file world-readable nahi")
    # password
    env = os.environ.get("ADMIN_PASSWORD", "")
    try:
        import store
        saved = bool(store.kv_get("pw_hash"))
    except Exception:
        saved = False
    if env and not saved:
        add("WARN" if len(env) < 14 else "OK", "Admin password", "chhota hai (%d akshar). 14+ rakho" % len(env) if len(env) < 14 else "lamba hai")
    else:
        add("OK", "Admin password", "app ke andar badla gaya (hash)" if saved else "-")
    # firewall, updates, logins
    ufw = _sh(["ufw", "status"])
    if ufw:
        add("OK" if "active" in ufw.lower() and "inactive" not in ufw.lower() else "WARN", "Server firewall (ufw)", ufw.splitlines()[0])
    else:
        add("INFO", "Server firewall", "check nahi hua (root chahiye). AWS Security Group zaroor dekho")
    add("WARN" if os.path.exists("/var/run/reboot-required") else "OK", "Security updates", "Reboot chahiye (updates laga hain)" if os.path.exists("/var/run/reboot-required") else "reboot pending nahi")
    n = None
    for f in ("/var/log/auth.log", "/var/log/secure"):
        try:
            n = len(re.findall(r"Failed password|Invalid user", open(f, errors="ignore").read()[-2_000_000:]))
            break
        except OSError:
            continue
    if n is not None:
        add("WARN" if n > 200 else "INFO", "SSH ke galat login (log ke aakhri hisse mein)", "%d. Zyada hai to koi guess kar raha hai: key-only login lagao" % n)
    du = shutil.disk_usage(HERE)
    add("WARN" if du.free / du.total < 0.1 else "OK", "Disk", "%.1f GB free (%.0f%%)" % (du.free / 1e9, du.free / du.total * 100))
    return out
