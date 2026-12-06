"""Samples resident memory and CPU time of the Masader processes every 5 s while a load or burst test runs.
A process belongs to the group of its nearest ancestor (or itself) that is uvicorn, Celery or Locust, so
Uvicorn's and Celery's child processes are counted with their parent. Resident memory is summed per group;
pages shared between processes are counted once per process, so the sum overstates the real use.
Usage: python perf/sample_resources.py OUT.csv STOP_FILE       sample until STOP_FILE exists
       python perf/sample_resources.py --summary OUT.csv        print the peaks as JSON"""
import os
import sys
import time

TICK = os.sysconf("SC_CLK_TCK")
PAGE = os.sysconf("SC_PAGE_SIZE")


def snapshot():
    procs = {}
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                cmd = f.read().replace(b"\0", b" ").decode(errors="replace")
            with open(f"/proc/{pid}/stat") as f:
                rest = f.read().rsplit(")", 1)[1].split()
        except OSError:
            continue
        procs[int(pid)] = {"cmd": cmd, "ppid": int(rest[1]), "cpu_s": (int(rest[11]) + int(rest[12])) / TICK,
                           "rss_mib": int(rest[21]) * PAGE / 1048576}
    return procs


def own_group(cmd):
    if "sample_resources" in cmd:
        return None
    if "uvicorn" in cmd:
        return "api"
    if "celery" in cmd and " beat" in cmd:
        return "scheduler"
    if "celery" in cmd:
        return "workers"
    if "locust" in cmd:
        return "load_generator"
    if "postgres" in cmd:
        return "postgresql"
    if "redis-server" in cmd:
        return "redis"
    return None


def group_of(pid, procs):
    seen = 0
    while pid in procs and seen < 20:
        g = own_group(procs[pid]["cmd"])
        if g:
            return g
        pid, seen = procs[pid]["ppid"], seen + 1
    return None


def main(out, stop):
    prev, prev_t = {}, time.time()
    with open(out, "w") as f:
        f.write("utc,group,processes,rss_mib,cpu_cores_used\n")
        while not os.path.exists(stop):
            time.sleep(5)
            procs, now = snapshot(), time.time()
            groups = {}
            for pid, p in procs.items():
                g = group_of(pid, procs)
                if not g:
                    continue
                d = groups.setdefault(g, [0, 0.0, 0.0])
                d[0] += 1
                d[1] += p["rss_mib"]
                if pid in prev:
                    d[2] += max(0.0, p["cpu_s"] - prev[pid])
            ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))
            for g, (n, rss, cpu) in sorted(groups.items()):
                f.write(f"{ts},{g},{n},{rss:.1f},{cpu / (now - prev_t):.2f}\n")
            f.flush()
            prev, prev_t = {pid: p["cpu_s"] for pid, p in procs.items()}, now


def summary(path, since=None, until=None):
    """Peak resident memory and CPU per group, and the largest total seen in one sample, between two UTC times."""
    by_time, peaks = {}, {}
    with open(path) as f:
        next(f)
        for line in f:
            ts, g, n, rss, cpu = line.rstrip().split(",")
            if (since and ts < since) or (until and ts > until) or g == "load_generator":
                continue
            by_time[ts] = by_time.get(ts, 0.0) + float(rss)
            p = peaks.setdefault(g, {"processes": 0, "peak_rss_mib": 0.0, "peak_cpu_cores": 0.0})
            p["processes"] = max(p["processes"], int(n))
            p["peak_rss_mib"] = max(p["peak_rss_mib"], float(rss))
            p["peak_cpu_cores"] = max(p["peak_cpu_cores"], float(cpu))
    return {"what": "peak resident memory (MiB, summed over processes, shared pages counted once per process) and CPU cores "
                    "used, sampled every 5 s; load generator excluded",
            "from": min(by_time), "to": max(by_time), "samples": len(by_time), "groups": peaks,
            "peak_total_rss_mib": round(max(by_time.values()), 1)}


if __name__ == "__main__":
    if sys.argv[1] == "--summary":
        import json
        print(json.dumps(summary(*sys.argv[2:5]), indent=1))
    else:
        main(sys.argv[1], sys.argv[2])
