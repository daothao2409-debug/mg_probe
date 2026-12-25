#!/usr/bin/env python3
"""mg_probe.py v3.4 — stage-isolated probe with faulthandler"""
import ctypes, errno, os, sys

_HAS_FH = False
_FH_PATH = ""
try:
    import faulthandler
    _FH_PATH = os.path.expanduser("~/Documents/faulthandler.log")
    try:
        _fh_file = open(_FH_PATH, "w")
        faulthandler.enable(file=_fh_file)
        _HAS_FH = True
    except Exception:
        try:
            faulthandler.enable()
            _HAS_FH = True
            _FH_PATH = "(stderr)"
        except Exception:
            pass
except ImportError:
    pass

LIB = "/private/var/mobile/Library"
CF  = "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/ConfigurationFiles"
CF2 = "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.configurationprofiles/Library/ConfigurationProfiles"

cm   = ctypes.CDLL('/usr/lib/system/libsystem_containermanager.dylib')
xpc  = ctypes.CDLL('/usr/lib/system/libxpc.dylib')
libc = ctypes.CDLL('libSystem.dylib')

libc.sandbox_extension_consume.restype  = ctypes.c_int64
libc.sandbox_extension_consume.argtypes = [ctypes.c_char_p]
libc.sandbox_extension_release.restype  = ctypes.c_int
libc.sandbox_extension_release.argtypes = [ctypes.c_int64]
libc.free.argtypes                      = [ctypes.c_void_p]

xpc.xpc_array_create.restype        = ctypes.c_void_p
xpc.xpc_array_create.argtypes       = [ctypes.c_void_p, ctypes.c_size_t]
xpc.xpc_string_create.restype       = ctypes.c_void_p
xpc.xpc_string_create.argtypes      = [ctypes.c_char_p]
xpc.xpc_array_append_value.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
xpc.xpc_release.argtypes            = [ctypes.c_void_p]

cm.container_query_create.restype                 = ctypes.c_void_p
cm.container_query_create.argtypes                = []
cm.container_query_set_class.argtypes             = [ctypes.c_void_p, ctypes.c_uint64]
cm.container_query_set_group_identifiers.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
cm.container_query_operation_set_part.argtypes    = [ctypes.c_void_p, ctypes.c_uint64]
cm.container_query_operation_set_flags.argtypes   = [ctypes.c_void_p, ctypes.c_uint64]
cm.container_query_get_single_result.restype      = ctypes.c_void_p
cm.container_query_get_single_result.argtypes     = [ctypes.c_void_p]
cm.container_query_free.argtypes                  = [ctypes.c_void_p]
cm.container_object_get_path.restype              = ctypes.c_char_p
cm.container_object_get_path.argtypes             = [ctypes.c_void_p]
cm.container_copy_sandbox_token.restype           = ctypes.c_void_p
cm.container_copy_sandbox_token.argtypes          = [ctypes.c_void_p]
cm.container_object_free.argtypes                 = [ctypes.c_void_p]


def q(klass, groups=None, part=None, flags=None):
    qq = cm.container_query_create()
    if not qq:
        return None, None, "qq=NULL"
    cm.container_query_set_class(qq, klass)
    if groups is not None:
        arr = xpc.xpc_array_create(None, 0)
        for g in groups:
            sv = xpc.xpc_string_create(g.encode())
            xpc.xpc_array_append_value(arr, sv)
            xpc.xpc_release(sv)
        cm.container_query_set_group_identifiers(qq, arr)
        xpc.xpc_release(arr)
    if part is not None:
        cm.container_query_operation_set_part(qq, part)
    if flags is not None:
        cm.container_query_operation_set_flags(qq, flags)
    obj = cm.container_query_get_single_result(qq)
    if not obj:
        cm.container_query_free(qq)
        return None, None, "NULL"
    p = cm.container_object_get_path(obj)
    t = cm.container_copy_sandbox_token(obj)
    if p is None:
        path = None
    elif isinstance(p, bytes):
        path = p.decode(errors="replace")
    else:
        path = ctypes.string_at(p).decode(errors="replace")
    tok = None
    if t:
        try:
            tok = ctypes.string_at(t).decode(errors="replace")
        finally:
            libc.free(t)
    cm.container_object_free(obj)
    cm.container_query_free(qq)
    return path, tok, None


def mark(s):
    print("[pid=%d] %s" % (os.getpid(), s), flush=True)


def s0_diag():
    mark("s0_diag")
    print("  python: %s" % ".".join(str(x) for x in sys.version_info[:3]), flush=True)
    print("  executable: %r" % sys.executable, flush=True)
    print("  cwd: %s" % os.getcwd(), flush=True)
    print("  uid: %d" % os.getuid(), flush=True)
    print("  faulthandler: %s" % (_FH_PATH if _HAS_FH else "OFF"), flush=True)


def s1_stat():
    mark("s1_stat: baseline")
    for p, lbl in [(LIB, "LIB"), (CF, "CF"), (CF2, "CF2")]:
        try:
            st = os.stat(p)
            print("  OK  %-6s size=%d dir=%s" % (lbl, st.st_size, os.path.isdir(p)), flush=True)
        except OSError as e:
            print("  ERR %-6s errno=%d (%s)" % (lbl, e.errno, errno.errorcode.get(e.errno, "?")), flush=True)


def s2_classes():
    mark("s2_classes: class 0-11 no group (v2 proven)")
    for k in range(0, 12):
        mark("  query class=%d" % k)
        p, t, e = q(k)
        print("  class=%2d tok=%d %s %s" % (k, len(t) if t else 0, p, e or ""), flush=True)


def s3_part0_f1():
    mark("s3_part0_f1: class=7 part=0 flags=0x900000001 (v1 proven)")
    p, t, e = q(7, groups=["group.libterm"], part=0, flags=0x900000001)
    print("  path=%s tok=%d err=%s" % (p, len(t) if t else 0, e or ""), flush=True)


def s4_part3_f2():
    mark("s4_part3_f2: class=7 part=3 flags=0x8100000000 (v1 proven)")
    p, t, e = q(7, groups=["group.libterm"], part=3, flags=0x8100000000)
    print("  path=%s tok=%d err=%s" % (p, len(t) if t else 0, e or ""), flush=True)


def s5_part0_f2():
    mark("s5_part0_f2: class=7 part=0 flags=0x8100000000 (NEW)")
    p, t, e = q(7, groups=["group.libterm"], part=0, flags=0x8100000000)
    print("  path=%s tok=%d err=%s" % (p, len(t) if t else 0, e or ""), flush=True)


def s6_part3_f1():
    mark("s6_part3_f1: class=7 part=3 flags=0x900000001 (NEW)")
    p, t, e = q(7, groups=["group.libterm"], part=3, flags=0x900000001)
    print("  path=%s tok=%d err=%s" % (p, len(t) if t else 0, e or ""), flush=True)


def s7_part1():
    mark("s7_part1: class=7 part=1 flags=0x900000001 (NEW)")
    p, t, e = q(7, groups=["group.libterm"], part=1, flags=0x900000001)
    print("  path=%s tok=%d err=%s" % (p, len(t) if t else 0, e or ""), flush=True)


def s8_part2():
    mark("s8_part2: class=7 part=2 flags=0x900000001 (NEW)")
    p, t, e = q(7, groups=["group.libterm"], part=2, flags=0x900000001)
    print("  path=%s tok=%d err=%s" % (p, len(t) if t else 0, e or ""), flush=True)


def s9_part4():
    mark("s9_part4: class=7 part=4 flags=0x900000001 (NEW)")
    p, t, e = q(7, groups=["group.libterm"], part=4, flags=0x900000001)
    print("  path=%s tok=%d err=%s" % (p, len(t) if t else 0, e or ""), flush=True)


def s10_part0_f3():
    mark("s10_part0_f3: class=7 part=0 flags=0x900000000 (NEW)")
    p, t, e = q(7, groups=["group.libterm"], part=0, flags=0x900000000)
    print("  path=%s tok=%d err=%s" % (p, len(t) if t else 0, e or ""), flush=True)


STAGES = {
    "0": s0_diag, "1": s1_stat, "2": s2_classes,
    "3": s3_part0_f1, "4": s4_part3_f2, "5": s5_part0_f2,
    "6": s6_part3_f1, "7": s7_part1, "8": s8_part2,
    "9": s9_part4, "10": s10_part0_f3,
}

if __name__ == "__main__":
    if "--stage" in sys.argv:
        idx = sys.argv.index("--stage")
        which = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else "all"
        if which == "all":
            for n in ["0", "1", "2", "3", "4"]:
                STAGES[n]()
        elif which in STAGES:
            STAGES[which]()
        else:
            print("unknown stage: %s (valid: %s)" % (which, ",".join(sorted(STAGES))), flush=True)
            sys.exit(2)
    else:
        print("=" * 60, flush=True)
        print("v3.4 — stage-isolated probe", flush=True)
        print("=" * 60, flush=True)
        for n in ["0", "1", "2", "3", "4"]:
            STAGES[n]()
    print("\n=== DONE ===", flush=True)