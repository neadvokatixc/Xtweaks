from collections import deque
import psutil, time
import sensors


class Monitor:
    def __init__(self, history=60):
        self.history = history
        self.cpu_hist  = deque([0.0] * history, maxlen=history)
        self.ram_hist  = deque([0.0] * history, maxlen=history)
        self.gpu_hist  = deque([0.0] * history, maxlen=history)
        self.disk_hist = deque([0.0] * history, maxlen=history)
        self.cpu_name  = sensors.cpu_name()
        self.cores_phys, self.cores_log = sensors.cpu_cores()
        self.boot = psutil.boot_time()

    def sample(self):
        cpu  = psutil.cpu_percent()
        mem  = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        gpu  = sensors.gpu_stats()

        self.cpu_hist.append(cpu)
        self.ram_hist.append(mem.percent)
        self.disk_hist.append(disk.percent)
        self.gpu_hist.append(gpu["util"] if gpu["util"] is not None else 0.0)

        return {
            "cpu": cpu,
            "cpu_temp": sensors.cpu_temperature(),
            "cpu_freq": sensors.cpu_frequency(),
            "ram_percent": mem.percent,
            "ram_used_mb": mem.used // 1024**2,
            "ram_total_mb": mem.total // 1024**2,
            "disk_percent": disk.percent,
            "gpu": gpu,
            "uptime": int(time.time() - self.boot),
        }

    def processes(self, limit=80):
        procs = []
        for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
            try:
                info = p.info
                info["cpu_percent"] = info.get("cpu_percent") or 0.0
                info["memory_percent"] = info.get("memory_percent") or 0.0
                procs.append(info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        procs.sort(key=lambda x: x["cpu_percent"], reverse=True)
        return procs[:limit]