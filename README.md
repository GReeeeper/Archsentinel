# ArchSentinel

**ArchSentinel** is a Proof-of-Concept (PoC) Endpoint Detection and Response (EDR) system designed for Arch Linux. It demonstrates the capability to intercept kernel-level process execution events using eBPF, analyze them for suspicious patterns, and visualiz telemetry in real-time.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Status](https://img.shields.io/badge/status-Proof%20of%20Concept-orange.svg)

## 🚀 Features

*   **Kernel-Level Visibility**: Uses **eBPF (Extended Berkeley Packet Filter)** via BCC to hook the `execve` syscall, capturing process execution at the source.
*   **Real-time Telemetry**: Captures PID, UID, and Command Name for every new process spawned on the host.
*   **Threat Detection**: Backend logic identifies suspicious tools (e.g., `netcat`, `nmap`) and flags them instantly.
*   **Modern Web Dashboard**: A React-based UI (Vite + TailwindCSS) provides a live view of process activity with visual alerts for potential threats.

## 🛠️ Tech Stack

*   **Agent**: Python 3, BCC (BPF Compiler Collection), C (eBPF)
*   **Backend**: .NET 8 Web API, ASP.NET Core
*   **Database**: MongoDB
*   **Frontend**: React, Vite, TailwindCSS

## 📂 Project Structure

```
ArchSentinel/
├── Agent/          # Python script with embedded eBPF C code
├── Backend/        # ASP.NET Core Web API
└── Frontend/       # React + Vite Dashboard
```

## ⚡ Quick Start

For detailed setup instructions, please refer to [INSTRUCTIONS.md](INSTRUCTIONS.md).

### Prerequisites
*   Arch Linux (Kernel with eBPF support)
*   Python 3 + BCC
*   .NET 8 SDK
*   Node.js & npm
*   MongoDB

### Running the System
1.  **Database**: Start MongoDB.
2.  **Backend**: `cd Backend && dotnet run`
3.  **Frontend**: `cd Frontend && npm install && npm run dev`
4.  **Agent**: `cd Agent && sudo python3 agent.py`

## 🛡️ Detection Logic

The current PoC flags any command containing the following keywords as **SUSPICIOUS**:
*   `nc` (Netcat)
*   `nmap`
*   `bash` (often used for reverse shells)

## ⚠️ Disclaimer

This tool is for **educational and research purposes only**. It acts as a starting point for understanding EDR architectures and Linux kernel tracing. Do not use this in production environments without significant hardening and security review.

## 📄 License

This project is licensed under the MIT License.
