#!/usr/bin/python3
from bcc import BPF
import ctypes as ct
import requests
import socket
import os
import multiprocessing

# -----------------------------------------------------------------------------
# eBPF Program (C Code)
# -----------------------------------------------------------------------------
# We hook the tracepoint syscalls:sys_enter_execve. This is generally more 
# stable than kprobing sys_execve directly as kernel symbols can change.
# 
# We capture:
# - PID (Process ID)
# - UID (User ID)
# - COMM (Command name, truncated to 16 chars by kernel content usually, 
#   but we can try to get argv[0] if needed. For simplicity/stability in 
#   this PoC, we rely on bpf_get_current_comm)
# -----------------------------------------------------------------------------

bpf_text = r"""
#include <uapi/linux/ptrace.h>
#include <linux/sched.h>
#include <linux/fs.h>

struct data_t {
    u32 pid;
    u32 uid;
    char comm[TASK_COMM_LEN];
};

BPF_PERF_OUTPUT(events);

TRACEPOINT_PROBE(syscalls, sys_enter_execve) {
    struct data_t data = {};
    
    data.pid = bpf_get_current_pid_tgid() >> 32;
    data.uid = bpf_get_current_uid_gid();
    
    // Get the command name. 
    // Note: This is the name of the *current* process calling execve, 
    // which effectively becomes the new process name after exec assumes 
    // it executes successfully.
    bpf_get_current_comm(&data.comm, sizeof(data.comm));

    events.perf_submit(args, &data, sizeof(data));
    return 0;
}
"""

# -----------------------------------------------------------------------------
# Python User-Space Agent
# -----------------------------------------------------------------------------

BACKEND_URL = "http://localhost:5000/api/telemetry"

def send_telemetry(pid, uid, comm):
    """
    Sends the captured process event to the backend.
    """
    try:
        payload = {
            "Pid": pid,
            "Uid": uid,
            "Command": comm.decode('utf-8', 'replace'),
            "Timestamp": "TODO:ISO8601" # Server will likely stamp this, or we do here.
        }
        # simple heuristic for timestamp if server relies on payload
        import datetime
        payload["Timestamp"] = datetime.datetime.utcnow().isoformat() + "Z"

        # Using a short timeout to avoid blocking the event loop too long
        requests.post(BACKEND_URL, json=payload, timeout=2)
        print(f"[+] Sent: PID={pid} COMM={payload['Command']}")
    except Exception as e:
        print(f"[-] Failed to send: {e}")

def process_event(cpu, data, size):
    """
    Callback for perf buffer events.
    """
    event = b["events"].event(data)
    send_telemetry(event.pid, event.uid, event.comm)

if __name__ == "__main__":
    print("[-] Compiling eBPF...")
    try:
        b = BPF(text=bpf_text)
    except Exception as e:
        print(f"[!] eBPF Compilation Failed: {e}")
        exit(1)

    print(f"[+] Attaching to tracepoint: syscalls:sys_enter_execve")
    
    # Open perf buffer
    b["events"].open_perf_buffer(process_event)

    print(f"[+] ArchSentinel Agent Running... (Press Ctrl+C to stop)")
    print(f"[+] Target Backend: {BACKEND_URL}")

    try:
        while True:
            b.perf_buffer_poll()
    except KeyboardInterrupt:
        print("\n[+] Stopping...")
        exit(0)
