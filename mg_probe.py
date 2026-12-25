#!/usr/bin/env python3
"""mg_probe.py v4.0 — parse readable plists + enumerate PublicInfo"""
import errno, os, plistlib

DIRS = [
    "/private/var/mobile/Library/UserConfigurationProfiles",
    "/private/var/mobile/Library/UserConfigurationProfiles/PublicInfo",
    "/private/var/mobile/Library/UserConfigurationProfiles/PrivateInfo",
    "/private/var/mobile/Library/Preferences",
    "/private/var/mobile/Library",
]

FILES_TO_DUMP = [
    "/private/var/mobile/Library/Preferences/.GlobalPreferences.plist",
    "/private/var/mobile/Library/UserConfigurationProfiles/PublicInfo/PublicEffectiveUserSettings.plist",
]

PUBLICINFO_GUESSES = [
    "PublicEffectiveUserSettings.plist",
    "PublicEffectiveUserSettings2.plist",
    "PublicEffectiveUserSettingsAlt.plist",
    "PublicInfo.plist",
    "PublicRestrictions.plist",
    "PublicPasscodePolicy.plist",
    "PublicWiFiSettings.plist",
    "PublicVPNSettings.plist",
    "PublicCalendarSettings.plist",
    "PublicEmailSettings.plist",
    "PublicExchangeSettings.plist",
    "PublicLDAPSettings.plist",
    "PublicCardDAVSettings.plist",
    "PublicCertificates.plist",
    "PublicCertPayload.plist",
    "PublicPayloadManifest.plist",
    "PublicPayloads.plist",
    "PublicSettings.plist",
    "PublicAccounts.plist",
    "PublicRestrictions.plist",
    "PublicTrust.plist",
    "PublicRootCerts.plist",
    "PublicWiFiNetworks.plist",
    "PublicEffectiveUserSettings.plist.bak",
    "PublicEffectiveUserSettings.cached.plist",
    "PublicEffectiveUserSettings.default.plist",
    ".PublicEffectiveUserSettings.plist",
    "effectiveUserSettings.plist",
    "EffectiveUserSettings.plist",
    "EffectiveUserSettingsPublic.plist",
]

OTHER_READABLE_GUESSES = [
    "/private/var/mobile/Library/Preferences/.GlobalPreferences.plist.bak",
    "/private/var/mobile/Library/Preferences/com.apple.Preferences.plist",
    "/private/var/mobile/Library/Preferences/com.apple.springboard.plist",
    "/private/var/mobile/Library/Preferences/com.apple.Accessibility.plist",
    "/private/var/mobile/Library/Preferences/com.apple.MobileGestalt.plist",
    "/private/var/mobile/Library/Preferences/com.apple.mobileactivationd.plist",
    "/private/var/mobile/Library/Preferences/com.apple.MobileDevice.plist",
    "/private/var/mobile/Library/Preferences/com.apple.MobileContainerManager.plist",
    "/private/var/mobile/Library/Preferences/ManagedPreferences.plist",
    "/private/var/mobile/Library/ManagedPreferences/mobile/.GlobalPreferences.plist",
    "/private/var/mobile/Library/ManagedPreferences/mobile/com.apple.springboard.plist",
    "/private/var/mobile/Library/ManagedPreferences/com.apple.springboard.plist",
    "/private/var/mobile/Library/ManagedPreferences/.GlobalPreferences.plist",
]


def dump_plist(path, max_show=120, max_bytes=200000):
    """Read and parse plist; print structure."""
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            data = f.read(max_bytes)
    except OSError as e:
        print("  ERR errno=%d  %s" % (e.errno, path), flush=True)
        return None
    print("  OK size=%d  %s" % (size, path), flush=True)
    if size > max_bytes:
        print("  (truncated to %d bytes — actual %d)" % (max_bytes, size), flush=True)

    try:
        pl = plistlib.loads(data)
    except Exception as e:
        print("  parse fail: %r" % (e,), flush=True)
        return None

    if not isinstance(pl, dict):
        print("  top-level: %s (%r)" % (type(pl).__name__, pl), flush=True)
        return pl

    print("  top keys: %d" % len(pl), flush=True)
    keys = sorted(pl.keys())
    for i, k in enumerate(keys[:max_show]):
        v = pl[k]
        s = repr(v)
        if len(s) > 100:
            s = s[:100] + "..."
        print("    %-50s = %s" % (k, s), flush=True)
    if len(keys) > max_show:
        print("    ... (%d more keys)" % (len(keys) - max_show), flush=True)
    return pl


print("=" * 72, flush=True)
print("v4.0 — parse readable plists + enumerate PublicInfo", flush=True)
print("=" * 72, flush=True)

print("\n[A] Directory listing attempts", flush=True)
for d in DIRS:
    try:
        st = os.stat(d)
        is_d = os.path.isdir(d)
        if not is_d:
            print("  NOT-DIR  %s" % d, flush=True)
            continue
        try:
            entries = sorted(os.listdir(d))
            print("  ★LIST-OK  %s  (%d entries)" % (d, len(entries)), flush=True)
            for e in entries[:50]:
                print("      - %s" % e, flush=True)
            if len(entries) > 50:
                print("      ... (%d more)" % (len(entries) - 50), flush=True)
        except OSError as e:
            print("  LIST-ERR %d  %s" % (e.errno, d), flush=True)
    except OSError as e:
        print("  STAT-ERR %d  %s" % (e.errno, d), flush=True)

print("\n[B] Dump readable plists (full parse)", flush=True)
print("\n>>> .GlobalPreferences.plist", flush=True)
dump_plist("/private/var/mobile/Library/Preferences/.GlobalPreferences.plist")

print("\n>>> PublicEffectiveUserSettings.plist", flush=True)
dump_plist("/private/var/mobile/Library/UserConfigurationProfiles/PublicInfo/PublicEffectiveUserSettings.plist")

print("\n[C] PublicInfo guesses", flush=True)
base = "/private/var/mobile/Library/UserConfigurationProfiles/PublicInfo"
for name in PUBLICINFO_GUESSES:
    p = os.path.join(base, name)
    try:
        st = os.stat(p)
        print("  HIT  size=%-8d %s" % (st.st_size, name), flush=True)
        try:
            with open(p, "rb") as f:
                head = f.read(32)
            print("      head: %r" % head, flush=True)
        except OSError as e:
            print("      READ-ERR %d" % e.errno, flush=True)
    except OSError:
        pass  # miss — silent

print("\n[D] Other readable path guesses", flush=True)
for p in OTHER_READABLE_GUESSES:
    try:
        st = os.stat(p)
        print("  HIT  size=%-8d %s" % (st.st_size, p), flush=True)
        try:
            with open(p, "rb") as f:
                head = f.read(16)
            print("      head: %r" % head, flush=True)
        except OSError as e:
            print("      READ-ERR %d" % e.errno, flush=True)
    except OSError:
        pass

print("\n=== DONE ===", flush=True)
