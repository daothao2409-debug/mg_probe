#!/usr/bin/env python3
"""mg_probe.py v4.1 — read all PublicInfo files + deep parse + MDM paths"""
import errno, os, plistlib

PUBLICINFO = "/private/var/mobile/Library/UserConfigurationProfiles/PublicInfo"


def full_read(path):
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            data = f.read()
        return data, size, 0
    except OSError as e:
        return None, 0, e.errno


def dump_nested(obj, indent=0, max_depth=4, max_items=80, label=""):
    pad = "  " * indent
    if indent > max_depth:
        print("%s... (depth limit)" % pad, flush=True)
        return
    if isinstance(obj, dict):
        print("%s{%s}: %d keys" % (pad, label, len(obj)), flush=True)
        keys = sorted(obj.keys(), key=lambda x: str(x))
        for k in keys[:max_items]:
            v = obj[k]
            if isinstance(v, (dict, list)):
                print("%s  [%s]:" % (pad, k), flush=True)
                dump_nested(v, indent + 2, max_depth, max_items)
            else:
                s = repr(v)
                if len(s) > 120:
                    s = s[:120] + "..."
                print("%s  %s = %s" % (pad, k, s), flush=True)
        if len(keys) > max_items:
            print("%s  ... (%d more keys)" % (pad, len(keys) - max_items), flush=True)
    elif isinstance(obj, list):
        print("%s[%s]: %d items" % (pad, label, len(obj)), flush=True)
        for i, v in enumerate(obj[:max_items]):
            if isinstance(v, (dict, list)):
                print("%s  [%d]:" % (pad, i), flush=True)
                dump_nested(v, indent + 2, max_depth, max_items)
            else:
                s = repr(v)
                if len(s) > 120:
                    s = s[:120] + "..."
                print("%s  [%d] = %s" % (pad, i, s), flush=True)
        if len(obj) > max_items:
            print("%s  ... (%d more items)" % (pad, len(obj) - max_items), flush=True)
    else:
        print("%s%r" % (pad, obj), flush=True)


print("=" * 72, flush=True)
print("v4.1 — PublicInfo files + deep parse + ManagedPreferences", flush=True)
print("=" * 72, flush=True)

print("\n[A] Read ALL 4 PublicInfo files", flush=True)
try:
    entries = sorted(os.listdir(PUBLICINFO))
except OSError as e:
    print("  listdir ERR %d — using hardcoded names" % e.errno, flush=True)
    entries = ["MCMeta.plist", "NamespacedUserSettings.plist",
               "PublicEffectiveUserSettings.plist", "Truth.plist"]

for name in entries:
    path = os.path.join(PUBLICINFO, name)
    data, size, err = full_read(path)
    print("\n" + "=" * 60, flush=True)
    print("FILE: %s  (size=%d, err=%d)" % (name, size, err), flush=True)
    print("=" * 60, flush=True)
    if err:
        print("  READ-ERR %d" % err, flush=True)
        continue
    print("  head: %r" % data[:24], flush=True)

    try:
        pl = plistlib.loads(data)
    except Exception as e:
        print("  parse fail: %r" % (e,), flush=True)
        continue

    if isinstance(pl, dict):
        print("  top-level: dict, %d keys" % len(pl), flush=True)
    elif isinstance(pl, list):
        print("  top-level: list, %d items" % len(pl), flush=True)
    else:
        print("  top-level: %r" % (pl,), flush=True)
        continue

    dump_nested(pl, indent=1, max_depth=5, max_items=100, label=name)

print("\n" + "=" * 60, flush=True)
print("[B] ManagedPreferences — MDM route", flush=True)
print("=" * 60, flush=True)

MDM_PATHS = [
    "/private/var/mobile/Library/ManagedPreferences",
    "/private/var/mobile/Library/ManagedPreferences/mobile",
    "/private/var/mobile/Library/ManagedPreferences/mobile/.GlobalPreferences.plist",
    "/private/var/mobile/Library/ManagedPreferences/mobile/com.apple.springboard.plist",
    "/private/var/mobile/Library/ManagedPreferences/mobile/com.apple.Preferences.plist",
    "/private/var/mobile/Library/ManagedPreferences/mobile/com.apple.MobileSMS.plist",
    "/private/var/mobile/Library/ManagedPreferences/mobile/com.apple.wifi.plist",
    "/private/var/mobile/Library/ManagedPreferences/mobile/com.apple.MobileMail.plist",
    "/private/var/mobile/Library/ManagedPreferences/mobile/com.apple.Safari.plist",
    "/private/var/mobile/Library/ManagedPreferences/mobile/com.apple.restrictions.plist",
    "/private/var/mobile/Library/ManagedPreferences/.GlobalPreferences.plist",
    "/private/var/mobile/Library/ManagedPreferences/com.apple.restrictions.plist",
    "/private/var/mobile/Library/UserConfigurationProfiles/ProfileMetadata",
    "/private/var/mobile/Library/UserConfigurationProfiles/EffectiveUserSettings",
    "/private/var/mobile/Library/UserConfigurationProfiles/PublicInfo2",
    "/private/var/mobile/Library/UserConfigurationProfiles/Public",
    "/private/var/mobile/Library/ConfigurationProfiles",
    "/private/var/mobile/Library/ConfigurationProfiles/PublicInfo",
    "/private/var/mobile/Library/ConfigurationProfiles/PublicInfo/PublicEffectiveUserSettings.plist",
]

for p in MDM_PATHS:
    try:
        st = os.stat(p)
        if os.path.isdir(p):
            try:
                es = sorted(os.listdir(p))
                print("  LIST-OK  DIR   %s  (%d)" % (p, len(es)), flush=True)
                for e in es[:30]:
                    print("      - %s" % e, flush=True)
            except OSError as e:
                print("  LIST-ERR %d  DIR  %s" % (e.errno, p), flush=True)
        else:
            try:
                with open(p, "rb") as f:
                    h = f.read(32)
                print("  READ-OK  FILE size=%-8d %s  head=%r" % (st.st_size, p, h[:16]), flush=True)
            except OSError as e:
                print("  READ-ERR %d  FILE size=%-8d %s" % (e.errno, st.st_size, p), flush=True)
    except OSError:
        pass

print("\n" + "=" * 60, flush=True)
print("[C] Deep parse .GlobalPreferences", flush=True)
print("=" * 60, flush=True)
data, size, err = full_read("/private/var/mobile/Library/Preferences/.GlobalPreferences.plist")
if data:
    try:
        pl = plistlib.loads(data)
        for k in sorted(pl.keys()):
            v = pl[k]
            s = repr(v)
            if len(s) > 150:
                s = s[:150] + "..."
            print("  %-52s = %s" % (k, s), flush=True)
    except Exception as e:
        print("  parse fail: %r" % (e,), flush=True)

print("\n=== DONE ===", flush=True)
