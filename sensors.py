import platform
import psutil

IS_WIN = platform.system() == "Windows"

_wmi = None
if IS_WIN:
    try:
        import wmi
        for ns in ("root\\LibreHardwareMonitor", "root\\OpenHardwareMonitor"):
            try:
                _wmi = wmi.WMI(namespace=ns)
                break
            except Exception:
                _wmi = None
    except Exception:
        _wmi = None


def _wmi_cpu_temp():
    if not _wmi:
        return None
    try:
        temps = []
        for s in _wmi.Sensor():
            if s.SensorType != "Temperature":
                continue
            name = (s.Name or "").lower()
            if any(k in name for k in ("cpu", "package", "core", "tctl", "tdie")):
                if s.Value is not None:
                    temps.append(float(s.Value))
        if temps:
            return round(max(temps), 1)
    except Exception:
        pass
    return None


def _wmi_gpu_temp():
    if not _wmi:
        return None
    try:
        temps = []
        for s in _wmi.Sensor():
            if s.SensorType != "Temperature":
                continue
            if "gpu" in (s.Name or "").lower() or "gpu" in (s.Identifier or "").lower():
                if s.Value is not None:
                    temps.append(float(s.Value))
        if temps:
            return round(max(temps), 1)
    except Exception:
        pass
    return None


def _wmi_gpu_util():
    if not _wmi:
        return None
    try:
        vals = []
        for s in _wmi.Sensor():
            if s.SensorType == "Load":
                ident = (s.Identifier or "").lower()
                if "gpu" in ident and "core" in (s.Name or "").lower():
                    if s.Value is not None:
                        vals.append(float(s.Value))
        if vals:
            return round(max(vals), 1)
    except Exception:
        pass
    return None


def _wmi_gpu_vram():
    if not _wmi:
        return None, None
    used = total = None
    try:
        for s in _wmi.Sensor():
            if s.SensorType == "SmallData" and "gpu" in (s.Identifier or "").lower():
                name = (s.Name or "").lower()
                data = getattr(s, "Data", None) or getattr(s, "Value", None)
                if "dedicated memory used" in name and data is not None:
                    used = float(data)
                if "dedicated memory total" in name and data is not None:
                    total = float(data)
    except Exception:
        pass
    if used is not None and total is not None:
        return int(used), int(total)
    return None, None


_nvml_ok = False
_nvml_handle = None
try:
    import pynvml
    pynvml.nvmlInit()
    _nvml_handle = pynvml.nvmlDeviceGetHandleByIndex(0)
    _nvml_ok = True
except Exception:
    _nvml_ok = False


def gpu_stats():
    if _nvml_ok:
        try:
            util = pynvml.nvmlDeviceGetUtilizationRates(_nvml_handle).gpu
            temp = pynvml.nvmlDeviceGetTemperature(_nvml_handle, pynvml.NVML_TEMPERATURE_GPU)
            mem = pynvml.nvmlDeviceGetMemoryInfo(_nvml_handle)
            name = pynvml.nvmlDeviceGetName(_nvml_handle)
            if isinstance(name, bytes):
                name = name.decode(errors="ignore")
            try:
                fan = pynvml.nvmlDeviceGetFanSpeed(_nvml_handle)
            except Exception:
                fan = None
            return {
                "util": int(util),
                "temp": int(temp),
                "vram_used_mb": mem.used // 1024**2,
                "vram_total_mb": mem.total // 1024**2,
                "fan": fan,
                "name": name,
                "source": "NVML",
            }
        except Exception:
            pass
    gt = _wmi_gpu_temp()
    gu = _wmi_gpu_util()
    vu, vt = _wmi_gpu_vram()
    if any(x is not None for x in (gt, gu, vu, vt)):
        return {
            "util": int(gu) if gu is not None else None,
            "temp": int(gt) if gt is not None else None,
            "vram_used_mb": vu,
            "vram_total_mb": vt,
            "fan": None,
            "name": "GPU (WMI/LHM)",
            "source": "WMI",
        }
    return {
        "util": None,
        "temp": None,
        "vram_used_mb": None,
        "vram_total_mb": None,
        "fan": None,
        "name": "GPU недоступен",
        "source": "none",
    }


def cpu_temperature():
    t = _wmi_cpu_temp()
    if t is not None:
        return t
    try:
        ps = getattr(psutil, "sensors_temperatures", lambda: {})()
        for k in ("coretemp", "k10temp", "cpu_thermal", "acpitz", "zenpower"):
            if k in ps and ps[k]:
                return round(ps[k][0].current, 1)
    except Exception:
        pass
    return None


def cpu_frequency():
    try:
        f = psutil.cpu_freq()
        if f and f.current:
            return round(f.current)
    except Exception:
        pass
    return None


def cpu_name():
    if IS_WIN:
        try:
            import wmi
            for p in wmi.WMI().Win32_Processor():
                if p.Name:
                    return p.Name.strip()
        except Exception:
            pass
    return platform.processor() or "CPU"


def cpu_cores():
    return psutil.cpu_count(logical=False) or psutil.cpu_count(logical=True), psutil.cpu_count(logical=True)