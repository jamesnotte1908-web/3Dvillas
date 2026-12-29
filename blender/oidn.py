"""Calls the Open Image Denoise library that ships with Blender. denoise(colour, albedo, normal) on float arrays, HDR."""
import ctypes as C, numpy as np, glob, os, shutil
B = os.path.dirname(os.path.realpath(shutil.which('blender'))) + '/lib/'; _l = None


def lib():
    global _l
    if _l: return _l
    for n in ('libtbb.so.12', 'libOpenImageDenoise_core.so.*', 'libOpenImageDenoise.so.2'): C.CDLL(sorted(glob.glob(B + n))[0], mode=C.RTLD_GLOBAL)
    _l = C.CDLL(B + 'libOpenImageDenoise.so.2'); v, z, s = C.c_void_p, C.c_size_t, C.c_char_p
    for n, res, args in (('oidnNewDevice', v, [C.c_int]), ('oidnCommitDevice', None, [v]), ('oidnNewFilter', v, [v, s]), ('oidnSetSharedFilterImage', None, [v, s, v, C.c_int, z, z, z, z, z]), ('oidnSetFilterBool', None, [v, s, C.c_bool]), ('oidnSetFilterInt', None, [v, s, C.c_int]), ('oidnCommitFilter', None, [v]), ('oidnExecuteFilter', None, [v]), ('oidnGetDeviceError', C.c_int, [v, C.POINTER(s)]), ('oidnReleaseFilter', None, [v]), ('oidnReleaseDevice', None, [v])): f = getattr(_l, n); f.restype = res; f.argtypes = args
    return _l


def denoise(col, alb=None, nor=None, hdr=True):
    L = lib(); d = L.oidnNewDevice(1); L.oidnCommitDevice(d); f = L.oidnNewFilter(d, b'RT'); out = np.empty(col.shape[:2] + (3,), 'f4', order='C'); keep = []
    for n, a in ((b'color', col), (b'albedo', alb), (b'normal', nor), (b'output', out)):
        if a is None: continue
        if a is not out: a = np.ascontiguousarray(a[..., :3], 'f4')
        keep.append(a); L.oidnSetSharedFilterImage(f, n, a.ctypes.data_as(C.c_void_p), 3, a.shape[1], a.shape[0], 0, 0, 0)
    L.oidnSetFilterBool(f, b'hdr', hdr); L.oidnSetFilterBool(f, b'cleanAux', alb is not None); L.oidnCommitFilter(f); L.oidnExecuteFilter(f); e = C.c_char_p(); c = L.oidnGetDeviceError(d, C.byref(e)); L.oidnReleaseFilter(f); L.oidnReleaseDevice(d)
    if c: raise RuntimeError(e.value.decode())
    return out
