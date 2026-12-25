#!/usr/bin/env python3
"""mg_probe.py v3.9 — ConfigurationFiles + mobile/Library direct file reads"""
import errno, os

CF_CANDIDATES = [
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.configurationprofiles/Library/ConfigurationProfiles",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.configurationprofiles/Library/ConfigurationProfiles/ConfigurationFiles",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.configurationprofiles/Library/Caches",
    "/private/var/mobile/Library/ConfigurationProfiles",
    "/private/var/mobile/Library/ConfigurationProfiles/ConfigurationFiles",
    "/private/var/db/ConfigurationProfiles",
    "/private/var/db/ConfigurationProfiles/Store",
    "/private/var/db/ConfigurationProfiles/Settings",
    "/private/var/db/ConfigurationProfiles/Store/ConfigurationProfiles",
]

MG_FILES = [
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/com.apple.MobileGestalt.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/com.apple.MobileGestalt.cache.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/com.apple.MobileGestaltOverrides.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles/com.apple.MobileGestalt.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles/MobileGestalt.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles/com.apple.MobileGestaltOverrides.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles/overrides.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles/default.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles/config.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles/state.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles/Configuration.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles/Capabilities.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles/MobileGestaltCapabilities.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles/.com.apple.mobilegestalt.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Preferences/com.apple.MobileGestalt.plist",
    "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Preferences/com.apple.mobilegestaltcache.plist",
]

LIBRARY_FILES = [
    "/private/var/mobile/Library/Preferences/.GlobalPreferences.plist",
    "/private/var/mobile/Library/Preferences/com.apple.Preferences.plist",
    "/private/var/mobile/Library/Preferences/com.apple.springboard.plist",
    "/private/var/mobile/Library/Preferences/com.apple.mobilegestalt.plist",
    "/private/var/mobile/Library/Preferences/com.apple.wifi.plist",
    "/private/var/mobile/Library/Preferences/com.apple.MobileSMS.plist",
    "/private/var/mobile/Library/Preferences/com.apple.Safari.plist",
    "/private/var/mobile/Library/Preferences/com.apple.AppStore.plist",
    "/private/var/mobile/Library/Preferences/com.apple.Accounts.plist",
    "/private/var/mobile/Library/Preferences/com.apple.commcenter.plist",
    "/private/var/mobile/Library/Preferences/com.apple.imagent.plist",
    "/private/var/mobile/Library/Preferences/com.apple.identityservicesd.plist",
    "/private/var/mobile/Library/Caches/com.apple.SpringBoard/Cache.db",
    "/private/var/mobile/Library/Caches/com.apple.mobilegestaltcache.plist",
    "/private/var/mobile/Library/Caches/com.apple.Preferences/com.apple.Preferences.plist",
    "/private/var/mobile/Library/Caches/com.apple.spotlight/Index.plist",
    "/private/var/mobile/Library/Caches/lsd/com.apple.lsd.mapdb",
    "/private/var/mobile/Library/SpringBoard/IconState.plist",
    "/private/var/mobile/Library/SpringBoard/applicationstate.db",
    "/private/var/mobile/Library/SMS/sms.db",
    "/private/var/mobile/Library/AddressBook/AddressBook.sqlitedb",
    "/private/var/mobile/Library/Calendar/Calendar.sqlitedb",
    "/private/var/mobile/Library/Notes/notes.sqlite",
    "/private/var/mobile/Library/Cookies/Cookies.binarycookies",
    "/private/var/mobile/Library/Accounts/Accounts3.sqlite",
    "/private/var/mobile/Library/Accounts/Accounts3.sqlite-shm",
    "/private/var/mobile/Library/UserConfigurationProfiles/PublicInfo/PublicEffectiveUserSettings.plist",
    "/private/var/mobile/Library/UserConfigurationProfiles/EffectiveUserSettings.plist",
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
print("v3.9 — ConfigurationFiles + mobile/Library enumeration", flush=True)
print("=" * 72, flush=True)

print("\n[1] ConfigurationFiles candidates", flush=True)
for p in CF_CANDIDATES:
    ok, sz, is_dir, rok, info = probe(p)
    if not ok:
        print("  STAT-ERR %3d  %s" % (info, p), flush=True)
    elif is_dir and not rok:
        print("  STAT-OK  DIR  size=%-7d LIST-ERR %d  %s" % (sz, info, p), flush=True)
    elif is_dir and rok:
        print("  LIST-OK  DIR  size=%-7d entries=%d  %s" % (sz, len(info), p), flush=True)
        for e in info[:30]:
            print("      - %s" % e, flush=True)
    else:
        if rok:
            print("  READ-OK  FILE size=%-7d %s" % (sz, p), flush=True)
            print("      first 64: %r" % info, flush=True)
        else:
            print("  STAT-OK  FILE size=%-7d READ-ERR %d  %s" % (sz, info, p), flush=True)

print("\n[2] MG cache files", flush=True)
for p in MG_FILES:
    ok, sz, is_dir, rok, info = probe(p)
    base = os.path.basename(p)
    parent = os.path.basename(os.path.dirname(p))
    tag = "%s/%s" % (parent, base)
    if not ok:
        print("  STAT-ERR %3d  %s" % (info, tag), flush=True)
    elif is_dir:
        print("  DIR   LIST-%s  %s" % ("OK" if rok else "ERR %d" % info, tag), flush=True)
    else:
        if rok:
            print("  READ-OK  size=%-7d %s" % (sz, tag), flush=True)
            print("      bytes: %r" % info[:32], flush=True)
        else:
            print("  READ-ERR %3d  size=%-7d %s" % (info, sz, tag), flush=True)

print("\n[3] mobile/Library direct file reads", flush=True)
for p in LIBRARY_FILES:
    ok, sz, is_dir, rok, info = probe(p)
    if not ok:
        print("  STAT-ERR %3d  %s" % (info, p), flush=True)
    elif is_dir:
        print("  DIR   LIST-%s  size=%-7d %s" % ("OK" if rok else "ERR %d" % info, sz, p), flush=True)
    else:
        if rok:
            print("  READ-OK  size=%-7d %s" % (sz, p), flush=True)
            print("      bytes: %r" % info[:32], flush=True)
        else:
            print("  READ-ERR %3d  size=%-7d %s" % (info, sz, p), flush=True)

print("\n=== DONE ===", flush=True)
