# -*- coding: utf-8 -*-
import errno
import os
import signal
import time


def get_mem_info():
    """Retorna (usada_mb, total_mb, pct_ram, swap_usada_mb, swap_total_mb)."""
    mem = {}
    try:
        with open("/proc/meminfo", "r") as f:
            for line in f:
                parts = line.split(":")
                if len(parts) == 2:
                    key = parts[0].strip()
                    val = parts[1].strip().split()[0]
                    mem[key] = int(val)
    except Exception:
        return 0.0, 1.0, 0.0, 0.0, 0.0

    total_kb = mem.get("MemTotal", 0)
    if total_kb <= 0:
        return 0.0, 1.0, 0.0, 0.0, 0.0

    if "MemAvailable" in mem:
        avail_kb = mem["MemAvailable"]
    else:
        free_kb = mem.get("MemFree", 0)
        buffers_kb = mem.get("Buffers", 0)
        cached_kb = mem.get("Cached", 0)
        avail_kb = free_kb + buffers_kb + cached_kb

    used_kb = max(0, total_kb - avail_kb)
    used_mb = used_kb / 1024.0
    total_mb = total_kb / 1024.0
    pct = (float(used_kb) / float(total_kb)) * 100.0

    swap_total_kb = mem.get("SwapTotal", 0)
    swap_free_kb = mem.get("SwapFree", 0)
    swap_used_mb = max(0, swap_total_kb - swap_free_kb) / 1024.0
    swap_total_mb = swap_total_kb / 1024.0

    return used_mb, total_mb, pct, swap_used_mb, swap_total_mb


def get_cpu_temp_c():
    """Retorna temperatura da CPU em Celsius (float) ou None."""
    thermal_base = "/sys/class/thermal"
    try:
        if not os.path.isdir(thermal_base):
            return None
        for entry in sorted(os.listdir(thermal_base)):
            if not entry.startswith("thermal_zone"):
                continue
            zone_dir = os.path.join(thermal_base, entry)
            temp_file = os.path.join(zone_dir, "temp")
            if not os.path.isfile(temp_file):
                continue
            with open(temp_file, "r") as f:
                raw = f.read().strip()
            val = float(raw)
            if val > 1000.0:
                val = val / 1000.0
            if 0.0 < val < 130.0:
                return val
    except Exception:
        pass
    return None


def get_cpu_freq_mhz():
    """Retorna frequencia atual da CPU em MHz (int) ou None."""
    paths = [
        "/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq",
        "/sys/devices/system/cpu/cpu0/cpufreq/policy0/scaling_cur_freq",
    ]
    for p in paths:
        try:
            if os.path.isfile(p):
                with open(p, "r") as f:
                    khz = float(f.read().strip())
                if khz > 0:
                    return int(khz / 1000.0)
        except Exception:
            continue
    return None


def get_disk_info():
    """Retorna (usado_gb_ou_mb_str, total_str, pct) do SD/disco principal."""
    candidates = [
        "/mnt/SDCARD",
        "/media/sdcard",
        "/tmp/mnt/SDCARD",
        "/",
    ]
    for path in candidates:
        try:
            if not os.path.exists(path):
                continue
            st = os.statvfs(path)
            total_bytes = st.f_blocks * st.f_frsize
            avail_bytes = st.f_bavail * st.f_frsize
            if total_bytes <= 0:
                continue
            used_bytes = max(0, total_bytes - avail_bytes)
            pct = (float(used_bytes) / float(total_bytes)) * 100.0

            def fmt_size(b):
                if b >= 1024 ** 3:
                    return "%.1fG" % (b / float(1024 ** 3))
                return "%dM" % int(b / float(1024 ** 2))

            return fmt_size(used_bytes), fmt_size(total_bytes), pct
        except Exception:
            continue
    return "0M", "0M", 0.0


def format_speed(bytes_per_sec):
    """Formata bytes/s de forma compacta para tela 640x480."""
    bps = max(0.0, float(bytes_per_sec))
    if bps >= 1024.0 * 1024.0:
        return "%.1fMB/s" % (bps / (1024.0 * 1024.0))
    if bps >= 1024.0:
        return "%.0fKB/s" % (bps / 1024.0)
    return "%dB/s" % int(bps)


class NetMonitor(object):
    """Mede download, upload e velocidade geral (soma) via /sys/class/net."""

    def __init__(self):
        self.prev_rx, self.prev_tx = self._read_total_bytes()
        self.prev_time = time.time()
        self.dl_bps = 0.0
        self.ul_bps = 0.0
        self.total_bps = 0.0

    def _read_total_bytes(self):
        rx_sum = 0
        tx_sum = 0
        net_dir = "/sys/class/net"
        try:
            if not os.path.isdir(net_dir):
                return 0, 0
            for iface in os.listdir(net_dir):
                if iface == "lo":
                    continue
                rx_path = os.path.join(net_dir, iface, "statistics", "rx_bytes")
                tx_path = os.path.join(net_dir, iface, "statistics", "tx_bytes")
                if os.path.isfile(rx_path) and os.path.isfile(tx_path):
                    try:
                        with open(rx_path, "r") as f:
                            rx_sum += int(f.read().strip())
                        with open(tx_path, "r") as f:
                            tx_sum += int(f.read().strip())
                    except Exception:
                        continue
        except Exception:
            return 0, 0
        return rx_sum, tx_sum

    def update(self):
        now = time.time()
        dt = now - self.prev_time
        if dt < 0.8:
            return self.total_bps, self.dl_bps, self.ul_bps

        curr_rx, curr_tx = self._read_total_bytes()
        if dt > 0:
            diff_rx = max(0, curr_rx - self.prev_rx)
            diff_tx = max(0, curr_tx - self.prev_tx)
            self.dl_bps = float(diff_rx) / dt
            self.ul_bps = float(diff_tx) / dt
            self.total_bps = self.dl_bps + self.ul_bps

        self.prev_rx = curr_rx
        self.prev_tx = curr_tx
        self.prev_time = now
        return self.total_bps, self.dl_bps, self.ul_bps


def get_load_avg():
    """Retorna string curta do load average (ex: 0.42 0.31 0.18)."""
    try:
        with open("/proc/loadavg", "r") as f:
            parts = f.read().strip().split()
        if len(parts) >= 3:
            return "%s %s %s" % (parts[0], parts[1], parts[2])
    except Exception:
        pass
    return ""


def get_uptime_str():
    """Retorna uptime curto (ex: 1h 24m)."""
    try:
        with open("/proc/uptime", "r") as f:
            secs = float(f.read().strip().split()[0])
        total_mins = int(secs // 60)
        hours = total_mins // 60
        mins = total_mins % 60
        if hours > 0:
            return "%dh %02dm" % (hours, mins)
        return "%dm" % mins
    except Exception:
        return ""


def _read_sysfs_int(path):
    try:
        if os.path.isfile(path):
            with open(path, "r") as f:
                return float(f.read().strip())
    except Exception:
        pass
    return None


def _read_sysfs_str(path):
    try:
        if os.path.isfile(path):
            with open(path, "r") as f:
                return f.read().strip()
    except Exception:
        pass
    return ""


def _is_charging_tmp():
    """Verifica indicios de carregamento em /tmp (ex.: .axp_result ou arquivos de carga)."""
    charging_markers = [
        "/tmp/charging",
        "/tmp/is_charging",
    ]
    for m in charging_markers:
        if os.path.exists(m):
            return True

    try:
        if os.path.isfile("/tmp/.axp_result"):
            with open("/tmp/.axp_result", "r") as f:
                txt = f.read().strip().lower()
            if "charg" in txt and "discharg" not in txt:
                return True
            for token in txt.replace(",", " ").replace(";", " ").split():
                if token.startswith("charging="):
                    v = token.split("=", 1)[1].strip()
                    if v in ("1", "true", "yes", "charging"):
                        return True
    except Exception:
        pass

    return False


def get_battery_info():
    """Retorna (percentual_int_ou_None, status_str) lendo /tmp/percBat primeiro."""
    try:
        if os.path.isfile("/tmp/percBat"):
            with open("/tmp/percBat", "r") as f:
                raw = f.read().strip()
            if raw:
                pct = max(0, min(100, int(float(raw))))
                if _is_charging_tmp():
                    status = " carregando"
                elif pct >= 100:
                    status = "FULL"
                else:
                    status = ""
                return pct, status
    except Exception:
        pass

    base_dir = "/sys/class/power_supply"
    entries = []

    try:
        if os.path.isdir(base_dir):
            for entry in sorted(os.listdir(base_dir)):
                entries.append(os.path.join(base_dir, entry))
    except Exception:
        pass

    extra_paths = [
        "/sys/class/power_supply/battery",
        "/sys/class/power_supply/BAT0",
        "/sys/class/power_supply/BAT1",
        "/sys/class/power_supply/axp20x-battery",
        "/sys/devices/platform/soc/soc:battery/power_supply/battery",
    ]
    for p in extra_paths:
        if p not in entries:
            entries.append(p)

    for path in entries:
        cap_file = os.path.join(path, "capacity")
        if os.path.isfile(cap_file):
            try:
                with open(cap_file, "r") as f:
                    raw = f.read().strip()
                pct = max(0, min(100, int(float(raw))))

                status = ""
                status_file = os.path.join(path, "status")
                if os.path.isfile(status_file):
                    with open(status_file, "r") as sf:
                        st = sf.read().strip().lower()
                    if "charg" in st and "discharg" not in st:
                        status = " carregando"
                    elif "full" in st:
                        status = "FULL"
                return pct, status
            except Exception:
                continue

    return None, ""


def read_cpu_times():
    """Le os tempos totais e ociosos de CPU em /proc/stat."""
    try:
        with open("/proc/stat", "r") as f:
            first_line = f.readline().strip()
        parts = first_line.split()
        if parts and parts[0] == "cpu":
            vals = [int(x) for x in parts[1:]]
            total = sum(vals)
            idle = vals[3] if len(vals) > 3 else 0
            if len(vals) > 4:
                idle += vals[4]
            return total, idle
    except Exception:
        pass
    return 0, 0


class CpuMonitor(object):
    def __init__(self):
        self.prev_total, self.prev_idle = read_cpu_times()
        self.usage_pct = 0.0
        self.last_total_diff = 0
        self.last_update = 0.0

    def update(self):
        now = time.time()
        if now - self.last_update < 0.6:
            return self.usage_pct

        curr_total, curr_idle = read_cpu_times()
        diff_total = curr_total - self.prev_total
        diff_idle = curr_idle - self.prev_idle

        if diff_total > 0:
            used = max(0, diff_total - diff_idle)
            self.usage_pct = (float(used) / float(diff_total)) * 100.0
            self.last_total_diff = diff_total
        else:
            self.last_total_diff = 0

        self.prev_total = curr_total
        self.prev_idle = curr_idle
        self.last_update = now
        return self.usage_pct


class ProcessCollector(object):
    """Coleta processos com %CPU, RSS (MB), estado, PPID, UID, threads e nice."""

    def __init__(self):
        self.prev_proc_ticks = {}

    def collect(self, total_cpu_ticks_diff, hide_kthreads=False):
        procs = []
        new_ticks = {}
        my_pid = os.getpid()
        state_counts = {"R": 0, "S": 0, "D": 0, "Z": 0, "T": 0}
        total_found = 0

        try:
            entries = os.listdir("/proc")
        except Exception:
            return procs, state_counts, 0

        for entry in entries:
            if not entry.isdigit():
                continue
            pid = int(entry)
            if pid == my_pid:
                continue

            proc_dir = os.path.join("/proc", entry)
            name = ""
            state = "?"
            ppid = 0
            nice_val = 0
            proc_ticks = 0
            rss_mb = 0.0
            uid_val = -1
            threads_val = 1
            cmd = ""

            try:
                with open(os.path.join(proc_dir, "stat"), "r") as f:
                    stat_raw = f.read().strip()
                lpar = stat_raw.find("(")
                rpar = stat_raw.rfind(")")
                if lpar != -1 and rpar != -1 and rpar > lpar:
                    name = stat_raw[lpar + 1 : rpar]
                    after = stat_raw[rpar + 2 :].split()
                    if len(after) > 12:
                        state = after[0]
                        ppid = int(after[1])
                        utime = int(after[11])
                        stime = int(after[12])
                        proc_ticks = utime + stime
                        if len(after) > 16:
                            nice_val = int(after[16])
            except Exception:
                continue

            if not name:
                continue

            total_found += 1
            if state in state_counts:
                state_counts[state] += 1

            try:
                with open(os.path.join(proc_dir, "status"), "r") as f:
                    for line in f:
                        if line.startswith("VmRSS:"):
                            parts = line.split()
                            if len(parts) >= 2:
                                rss_mb = float(parts[1]) / 1024.0
                        elif line.startswith("Uid:"):
                            parts = line.split()
                            if len(parts) >= 2:
                                uid_val = int(parts[1])
                        elif line.startswith("Threads:"):
                            parts = line.split()
                            if len(parts) >= 2:
                                threads_val = int(parts[1])
            except Exception:
                rss_mb = 0.0

            try:
                with open(os.path.join(proc_dir, "cmdline"), "rb") as f:
                    raw_cmd = f.read().replace("\x00", " ").strip()
                    cmd = raw_cmd.decode("utf-8", errors="ignore")
            except Exception:
                cmd = ""

            is_kthread = not bool(cmd)
            if hide_kthreads and is_kthread:
                new_ticks[pid] = proc_ticks
                continue

            cpu_pct = 0.0
            if pid in self.prev_proc_ticks and total_cpu_ticks_diff > 0:
                delta_ticks = max(0, proc_ticks - self.prev_proc_ticks[pid])
                cpu_pct = (float(delta_ticks) / float(total_cpu_ticks_diff)) * 100.0
                if cpu_pct > 100.0:
                    cpu_pct = 100.0

            new_ticks[pid] = proc_ticks
            display_cmd = cmd if cmd else ("[" + name + "]")

            procs.append(
                {
                    "pid": pid,
                    "ppid": ppid,
                    "uid": uid_val,
                    "threads": threads_val,
                    "nice": nice_val,
                    "name": name,
                    "state": state,
                    "cpu": cpu_pct,
                    "mem_mb": rss_mb,
                    "cmd": display_cmd,
                }
            )

        self.prev_proc_ticks = new_ticks
        return procs, state_counts, total_found


def _pid_still_exists(pid):
    return os.path.isdir("/proc/%d" % int(pid))


def close_process(pid, force=False):
    """Tenta fechar um processo (SIGTERM ou SIGKILL) e confirma se encerrou."""
    if pid <= 1:
        return False, "PID protegido"
    try:
        sig = signal.SIGKILL if force else signal.SIGTERM
        os.kill(pid, sig)
    except OSError as e:
        if e.errno == errno.ESRCH:
            return False, "Processo ja encerrou"
        if e.errno == errno.EPERM:
            return False, "Sem permissao para fechar PID %d" % pid
        return False, "Erro: %s" % str(e)
    except Exception as e:
        return False, "Erro: %s" % str(e)

    time.sleep(0.25)
    if not _pid_still_exists(pid):
        if force:
            return True, "PID %d encerrado (SIGKILL)" % pid
        return True, "PID %d encerrado (SIGTERM)" % pid

    if not force:
        return False, "PID %d ativo apos SIGTERM; use [X] p/ SIGKILL" % pid
    return False, "PID %d ainda ativo apos SIGKILL" % pid
