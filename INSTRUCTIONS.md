# ArchSentinel - Proof of Concept EDR Demo

This document provides instructions on how to set up and run the ArchSentinel EDR system.

## Prerequisites
Ensure you have the following installed on your Arch Linux machine:
1.  **Python 3** and **BCC** (BPF Compiler Collection)
    *   `sudo pacman -S python-bcc python-requests`
2.  **.NET 8 SDK**
    *   `sudo pacman -S dotnet-sdk`
3.  **Node.js & npm**
    *   `sudo pacman -S nodejs npm`
4.  **MongoDB**
    *   `sudo pacman -S mongodb-bin` (UR) or via Docker: `docker run -d -p 27017:27017 --name mongo mongodb/mongodb-community-server:latest`

---

## 1. Start the Database (MongoDB)
Ensure MongoDB is running locally on port 27017.
```bash
# If installed locally:
sudo systemctl start mongodb

# If using Docker:
docker start mongo
```

## 2. Start the Backend (API)
The backend receives telemetry from the agent.

1.  Open a terminal.
2.  Navigate to the Backend directory:
    ```bash
    cd ArchSentinel/Backend
    ```
3.  Run the application:
    ```bash
    dotnet run --runtime linux-x64 --self-contained
    ```
    *   The API will start (usually on `http://localhost:5000` or `http://localhost:5xxx`).
    *   Check the output for the listening URL. If it's not port 5000, updates might be needed in `agent.py` and `Dashboard.jsx`.

## 3. Start the Frontend (Dashboard)
The dashboard visualizes the process logs.

1.  Open a **new** terminal.
2.  Navigate to the Frontend directory:
    ```bash
    cd ArchSentinel/Frontend
    ```
3.  Install dependencies (first time only):
    ```bash
    npm install
    ```
4.  Start the development server:
    ```bash
    npm run dev
    ```
5.  Open your browser and navigate to the URL shown (usually `http://localhost:5173`).

## 4. Start the Agent (Root Required)
The agent taps into the kernel to watch for process executions.

1.  Open a **third** terminal.
2.  Navigate to the Agent directory:
    ```bash
    cd ArchSentinel/Agent
    ```
3.  Run with sudo (required for eBPF):
    ```bash
    sudo python3 agent.py
    ```
    *   You should see `[+] ArchSentinel Agent Running...`.

---

## 5. Test the System
Now that everything is running, generate some traffic.

1.  Open any terminal or simply type commands in the Agent's terminal (or another one).
2.  Run normal commands:
    ```bash
    ls -la
    whoami
    ```
    *   Check the Dashboard. These should appear with a green **NORMAL** badge.

3.  Run "Suspicious" commands (simulated):
    ```bash
    nc -h
    nmap --version
    bash -c "echo attack"
    ```
    *   Check the Dashboard. These should appear with a red **SUSPICIOUS** badge because they match the keyword list (`nc`, `nmap`, `bash`).

## Troubleshooting
*   **eBPF Errors**: Ensure your kernel headers match your running kernel (`uname -r`).
*   **Connection Refused**: Verify the Backend URL in `agent.py` (`http://localhost:5000/api/telemetry`) matches where `dotnet run` is actually listening.
*   **CORS Errors**: If the browser blocks requests, ensure the Backend `Program.cs` has the correct CORS policy allowing `http://localhost:5173`.
