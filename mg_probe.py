#!/usr/bin/env python3
"""mg_probe.py v4.2 — systemgroup configprofiles + mobile/Library/Accounts"""
import errno, os, plistlib

CFG_ROOT = "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.configurationprofiles/Library"
ACC_ROOT = "/private/var/mobile/Library/Accounts"

# Directories to probe with listdir
DIRS = [
    CFG_ROOT,
    CFG_ROOT + "/ConfigurationProfiles",
    CFG_ROOT + "/ConfigurationProfiles/PublicInfo",
    CFG_ROOT + "/ConfigurationProfiles/PrivateInfo",
    CFG_ROOT + "/Caches",
    CFG_ROOT + "/Preferences",
    CFG_ROOT + "/ConfigurationProfiles/PublicInfo/PublicInfo",
    ACC_ROOT,
    "/private/var/mobile/Library/Accounts/Database",
    "/private/var/mobile/Library/Accounts/Accounts3.sqlite",
]

# File name guesses in systemgroup configprofiles
CFG_FILES = [
    CFG_ROOT + "/ConfigurationProfiles/CloudConfigurations.plist",
    CFG_ROOT + "/ConfigurationProfiles/ProfileMetadata.plist",
    CFG_ROOT + "/ConfigurationProfiles/PublicInfo.plist",
    CFG_ROOT + "/ConfigurationProfiles/Trust.plist",
    CFG_ROOT + "/ConfigurationProfiles/Truth.plist",
    CFG_ROOT + "/ConfigurationProfiles/MCMeta.plist",
    CFG_ROOT + "/ConfigurationProfiles/InstalledProfiles.plist",
    CFG_ROOT + "/ConfigurationProfiles/ProfileList.plist",
    CFG_ROOT + "/ConfigurationProfiles/ConfigurationProfiles.plist",
    CFG_ROOT + "/ConfigurationProfiles/PayloadManifest.plist",
    CFG_ROOT + "/ConfigurationProfiles/PublicPayloads.plist",
    CFG_ROOT + "/ConfigurationProfiles/PublicCertificates.plist",
    CFG_ROOT + "/ConfigurationProfiles/PublicRootCerts.plist",
    CFG_ROOT + "/ConfigurationProfiles/Restrictions.plist",
    CFG_ROOT + "/ConfigurationProfiles/ManagedRestrictions.plist",
    CFG_ROOT + "/ConfigurationProfiles/PublicInfo/PublicEffectiveUserSettings.plist",
    CFG_ROOT + "/ConfigurationProfiles/PublicInfo/NamespacedUserSettings.plist",
    CFG_ROOT + "/ConfigurationProfiles/PublicInfo/Truth.plist",
    CFG_ROOT + "/ConfigurationProfiles/PublicInfo/MCMeta.plist",
    CFG_ROOT + "/ConfigurationProfiles/PublicInfo/PublicInfo.plist",
    CFG_ROOT + "/ConfigurationProfiles/PublicInfo/PublicRestrictions.plist",
    CFG_ROOT + "/ConfigurationProfiles/PublicInfo/EffectiveUserSettings.plist",
    CFG_ROOT + "/Preferences/com.apple.configurationprofiles.plist",
    CFG_ROOT + "/Preferences/com.apple.MCProfile.plist",
    CFG_ROOT + "/Preferences/com.apple.ManagedConfiguration.plist",
    CFG_ROOT + "/Preferences/com.apple.mobileconfig.plist",
    CFG_ROOT + "/Preferences/com.apple.managedconfiguration.plist",
    CFG_ROOT + "/Caches/CloudConfigurations.plist",
    CFG_ROOT + "/Caches/ProfileMetadata.plist",
    CFG_ROOT + "/Caches/Trust.plist",
    CFG_ROOT + "/Caches/MCMeta.plist",
    CFG_ROOT + "/Caches/Truth.plist",
    CFG_ROOT + "/CloudConfigurations.plist",
    CFG_ROOT + "/Trust.plist",
    CFG_ROOT + "/Truth.plist",
    CFG_ROOT + "/ProfileMetadata.plist",
    CFG_ROOT + "/MCMeta.plist",
]

# Accounts directory file guesses
ACC_FILES = [
    ACC_ROOT + "/Accounts3.sqlite",
    ACC_ROOT + "/Accounts3.sqlite-wal",
    ACC_ROOT + "/Accounts3.sqlite-shm",
    ACC_ROOT + "/Accounts2.sqlite",
    ACC_ROOT + "/Accounts.db",
    ACC_ROOT + "/Accounts.sqlite",
    ACC_ROOT + "/AccountsDatabase.sqlite",
    ACC_ROOT + "/Accounts.plist",
    ACC_ROOT + "/Accounts.persisted",
    ACC_ROOT + "/Accounts.bin",
    ACC_ROOT + "/com.apple.accountsd.plist",
    ACC_ROOT + "/com.apple.accounts.plist",
    ACC_ROOT + "/com.apple.Accounts.plist",
    ACC_ROOT + "/com.apple.accountsd.sqlite",
    ACC_ROOT + "/Database/Accounts3.sqlite",
    ACC_ROOT + "/Database/Accounts.sqlite",
]


def probe(path):
    try:
        st = os.stat(path)
        size = st.st_size
        is_dir = os.path.isdir(path)
    except OSError as e:
        return (False, -1, False, False, e.errno)
    if is_dir:
        try:
            entries = sorted(os.listdir(path))
            return (True, size, True, True, entries)
        except OSError as e:
            return (True, size, True, False, e.errno)
    try:
        with open(path, "rb") as f:
            data = f.read(64)
        return (True, size, False, True, data)
    except OSError as e:
        return (True, size, False, False, e.errno)


print("=" * 72, flush=True)
print("v4.2 — systemgroup configprofiles + mobile/Library/Accounts", flush=True)
print("=" * 72, flush=True)

print("\n[A] Directory probing", flush=True)
for d in DIRS:
    ok, sz, is_dir, rok, info = probe(d)
    if not ok:
        print("  STAT-ERR %3d  %s" % (info, d), flush=True)
    elif is_dir and rok:
        print("  ★LIST-OK  %s  (%d entries)" % (d, len(info)), flush=True)
        for e in info[:50]:
            print("      - %s" % e, flush=True)
        if len(info) > 50:
            print("      ... (%d more)" % (len(info) - 50), flush=True)
    elif is_dir and not rok:
        print("  STAT-OK  LIST-ERR %d  %s  (size=%d)" % (info, d, sz), flush=True)
    else:
        print("  %s  FILE size=%-8d %s" % ("READ-OK" if rok else "READ-ERR %d" % info, sz, d), flush=True)

print("\n[B] SystemGroup configprofiles file guesses", flush=True)
hit_count = 0
for p in CFG_FILES:
    ok, sz, is_dir, rok, info = probe(p)
    if not ok:
        continue  # skip ENOENT silently
    hit_count += 1
    rel = p.replace(CFG_ROOT, "...")
    if is_dir:
        print("  DIR  %s  LIST-%s" % (rel, "OK" if rok else "ERR %d" % info), flush=True)
    elif rok:
        print("  ★READ-OK  size=%-8d %s" % (sz, rel), flush=True)
        print("      head: %r" % info[:32], flush=True)
        # Try parse
        try:
            with open(p, "rb") as f:
                full = f.read()
            pl = plistlib.loads(full)
            print("      plist parse OK, top: %s" % type(pl).__name__, flush=True)
            if isinstance(pl, dict):
                print("      keys: %s" % sorted(pl.keys())[:20], flush=True)
        except Exception as e:
            print("      parse: %r" % (e,), flush=True)
    else:
        print("  STAT-OK  READ-ERR %d  size=%-8d %s" % (info, sz, rel), flush=True)
print("  (%d hits in configprofiles)" % hit_count, flush=True)

print("\n[C] mobile/Library/Accounts file guesses", flush=True)
acc_hits = 0
for p in ACC_FILES:
    ok, sz, is_dir, rok, info = probe(p)
    if not ok:
        # Only print if errno != ENOENT (interesting misses)
        if info != 2:
            print("  STAT-ERR %3d  %s" % (info, os.path.basename(p)), flush=True)
        continue
    acc_hits += 1
    if is_dir:
        print("  DIR  %s  LIST-%s" % (os.path.basename(p), "OK" if rok else "ERR %d" % info), flush=True)
    elif rok:
        print("  ★READ-OK  size=%-8d %s" % (sz, os.path.basename(p)), flush=True)
        print("      head: %r" % info[:32], flush=True)
    else:
        print("  STAT-OK  READ-ERR %d  size=%-8d %s" % (info, sz, os.path.basename(p)), flush=True)
print("  (%d hits in Accounts)" % acc_hits, flush=True)

print("\n[D] Try file write into configprofiles (test sandbox write)", flush=True)
# Test creating a temp file — if write OK, sandbox allows it
test_path = CFG_ROOT + "/.probe_write_test"
try:
    fd = os.open(test_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.close(fd)
    os.unlink(test_path)
    print("  ★WRITE-OK  configprofiles Library writable", flush=True)
except OSError as e:
    print("  WRITE-ERR %d (%s) — configprofiles Library not writable" % (e.errno, errno.errorcode.get(e.errno, "?")), flush=True)

print("\n=== DONE ===", flush=True)
