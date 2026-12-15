import platform
import struct

IS_WIN = platform.system() == "Windows"
_RTSS_MAGIC = 0x52545353
_rtss_buf = None
_rtss_ok = False

if IS_WIN:
    try:
        import win32file
        import mmap

        def _init():
            global _rtss_buf, _rtss_ok
            try:
                h = win32file.CreateFile(
                    r"\\.\RTSSSharedMemoryV2",
                    win32file.GENERIC_READ,
                    win32file.FILE_SHARE_READ | win32file.FILE_SHARE_WRITE,
                    None,
                    win32file.OPEN_EXISTING,
                    0,
                    None,
                )
                _rtss_buf = mmap.mmap(h.fileno(), 0x100000, access=mmap.ACCESS_READ)
                _rtss_ok = True
            except Exception:
                _rtss_ok = False

        _init()
    except Exception:
        _rtss_ok = False
else:
    def _init():
        pass


def available():
    return _rtss_ok


def read_fps(process_filter=None):
    if not _rtss_ok or _rtss_buf is None:
        return None
    try:
        buf = _rtss_buf
        magic, version, entry_size, arr_offset, arr_size = struct.unpack_from("<5I", buf, 0)
        if magic != _RTSS_MAGIC:
            return None
        best = None
        for i in range(min(arr_size, 256)):
            off = arr_offset + i * entry_size
            if off + 16 > len(buf):
                break
            name_raw = buf[off:off + 260].split(b"\x00", 1)[0]
            if not name_raw:
                continue
            name = name_raw.decode(errors="ignore")
            pid, flags, time0, time1, frames, frame_time = struct.unpack_from("<6I", buf, off + 260)
            fps = int(round(1_000_000 / frame_time)) if frame_time and frame_time > 0 else 0
            if fps <= 0:
                continue
            if process_filter and process_filter.lower() not in name.lower():
                continue
            cand = {"process": name, "fps": int(fps), "pid": int(pid)}
            if best is None or cand["fps"] > best["fps"]:
                best = cand
        return best
    except Exception:
        return None