<div align="center">

<img src="assets/banner.svg" alt="AILASH ULTRON CORE" width="100%">

# AILASH // ULTRON CORE

### Phone Camera → PC Hand Control

A browser-based hand-tracking interface that uses a phone camera as the video source and a PC browser for the ULTRON 3D interface and hand-tracking experience.

[Features](#features) · [How It Works](#how-it-works) · [Installation](#installation) · [Run](#run-the-project) · [Troubleshooting](#troubleshooting)

</div>

---

## Overview

**AILASH // ULTRON CORE** is a local-network project designed to connect a phone camera to a PC browser. The phone opens a camera sender page, while the PC opens the ULTRON core page. The project uses HTTPS for browser camera permissions, WebRTC for media transport, a Python server for hosting/signalling, MediaPipe assets for hand tracking, and Three.js for 3D rendering.

> This README is based on the supplied project file list and `README-ULTRON.txt`. Confirm the exact behaviour against the source code before describing additional features.

## Features

- **Phone as camera source** — open the phone-camera page on a phone connected to the same LAN as the PC.
- **PC-based hand tracking** — the supplied setup describes hand tracking running in the PC browser.
- **3D interface** — the ULTRON core page uses Three.js assets.
- **WebRTC connection** — the Python server provides a signalling relay for the phone/PC connection.
- **HTTPS camera access** — required by modern browsers for camera access outside trusted localhost contexts.
- **Local asset hosting** — the project contains local MediaPipe and Three.js assets under `lib/`.
- **LAN pairing** — the documented default signalling room is `ailash-ultron`.

## Project Screens / Diagrams

These are project illustrations and architecture diagrams, **not screenshots of a running application**.

### Project banner
![AILASH ULTRON CORE banner](assets/banner.svg)

### System architecture
![ULTRON architecture](assets/architecture.svg)

### PC interface concept
![PC interface concept](assets/pc-interface.svg)

### Phone camera connection concept
![Phone camera concept](assets/phone-camera.svg)

## Project Structure

```text
ULTRON/
├── ailash-ultron-core.html   # PC 3D core and hand-tracking interface
├── phone-camera.html         # Phone camera sender page
├── server.py                 # HTTPS server and WebRTC signalling relay
├── cert.pem                  # TLS certificate (generated/used locally; do not commit)
├── key.pem                   # TLS private key (never commit)
├── cert.ip                   # Local certificate/IP helper file; inspect before publishing
├── lib/
│   ├── mp/
│   │   ├── hand_landmarker.task
│   │   ├── vision_bundle.mjs
│   │   └── wasm/
│   └── three/
│       ├── build/three.min.js
│       └── examples/js/
└── README.md
```

## How It Works

![System architecture](assets/architecture.svg)

1. Start `server.py` on the PC.
2. The server hosts the web pages over HTTPS and provides the WebRTC signalling relay.
3. Open the **PC ULTRON CORE** URL printed by the server on the PC.
4. Open the **PHONE CAMERA** URL on a phone connected to the same Wi-Fi/LAN.
5. Initialize hand control on the PC and activate the phone camera.
6. Allow camera access on the phone.
7. The phone sends camera media through the WebRTC connection. The PC page processes the received camera stream for hand tracking and displays the 3D interface.

The project notes that WebRTC may use STUN for connectivity. Both devices must be able to reach the PC on TCP port **8443**.

## Requirements

### PC
- Python 3
- A modern browser with WebRTC and WebAssembly support
- Network connection shared with the phone
- TCP port `8443` reachable from the phone
- Internet access for first-time asset downloads, if the server performs those downloads

### Phone
- Modern browser with camera support
- Camera permission enabled
- Same Wi-Fi/LAN as the PC
- Access to the PC's HTTPS URL

## Installation

### Linux / Kali Linux

```bash
sudo apt update
sudo apt install -y python3
git clone https://github.com/ailashailash/AILASH-ULTRON.git
cd AILASH-ULTRON
python3 server.py
```

If the repository name or URL differs, replace the clone URL with your actual GitHub repository URL.

### Windows (PowerShell)

Install Python 3 and Git first, then run:

```powershell
git clone https://github.com/ailashailash/AILASH-ULTRON.git
Set-Location AILASH-ULTRON
py --version
py server.py
```

If `py` is unavailable, try:

```powershell
python server.py
```

### Android Termux

Install Termux from a trusted source, then:

```bash
pkg update && pkg upgrade
pkg install python git
git clone https://github.com/ailashailash/AILASH-ULTRON.git
cd AILASH-ULTRON
python server.py
```

**Termux note:** The documented design uses a PC as the hand-tracking host and a phone as the camera sender. Running the server inside Termux is a separate use case and may require network, certificate, browser, and performance adjustments. It is not confirmed as a fully supported deployment by the supplied project notes.

### Other platforms

macOS and other Linux distributions may be able to run the Python server if the required Python dependencies and browser features are available. These platforms have not been verified from the supplied project notes.

## Run the Project

From the project directory:

```bash
python3 server.py
```

On Windows:

```powershell
py server.py
```

Then follow the URLs printed by the server:

1. Open **PC ULTRON CORE** on the PC.
2. Open **PHONE CAMERA** on the phone.
3. On the PC, press **INITIALIZE HAND CONTROL** or **CONNECT PHONE CAMERA**.
4. On the phone, press **ACTIVATE PHONE CAMERA** and grant camera permission.
5. Keep both browser tabs open while using the connection.

Stop the server with `Ctrl+C` in the terminal.

## Network and HTTPS Notes

- Phone camera access requires HTTPS; do not use an HTTP-only mode for the phone connection.
- Both devices should be on the same Wi-Fi/LAN.
- Allow inbound TCP `8443` on the PC firewall for the private network only.
- A self-signed certificate warning may appear. Proceed only when you have verified that the URL belongs to your own PC on your trusted local network.
- The first launch may need internet access to download assets.
- After local assets are present, the pages can serve those assets locally. WebRTC connectivity may still use STUN.
- The default signalling room is `ailash-ultron`. If using a custom room, use the same `?room=NAME` value on both URLs.

## Security

**Never publish private keys or private network details.**

Before pushing this project to GitHub:

- Do not commit `key.pem`.
- Do not commit generated private certificates unless you intentionally create a public test certificate.
- Inspect `cert.ip`; remove private IP addresses, hostnames, or other personal/network details.
- Do not expose the server to the public internet without reviewing authentication, access control, TLS, and network security.
- Use this project on a trusted network.

A suggested `.gitignore`:

```gitignore
__pycache__/
*.py[cod]
.venv/
venv/
.env
key.pem
cert.pem
cert.ip
```

If certificate files are required by the app, document how users generate their own locally rather than distributing your private key.

## Troubleshooting

| Problem | What to check |
|---|---|
| Phone camera permission unavailable | Use the HTTPS URL printed by the server; check browser permissions. |
| Phone cannot open the URL | Confirm same Wi-Fi/LAN, PC IP, and firewall access to TCP `8443`. |
| WebRTC does not connect | Keep both pages open; verify the same room name and network connectivity. |
| Certificate warning | Expected with a self-signed certificate; proceed only on your own trusted LAN URL. |
| Missing MediaPipe / Three.js files | Check internet access on first launch and confirm the `lib/` assets exist. |
| Port already in use | Stop the other service using `8443` or configure a different port if the application supports it. |

## Technology

- Python — local HTTPS server and signalling relay
- WebRTC — peer-to-peer media connection
- MediaPipe — hand landmark / hand tracking assets
- Three.js — browser-based 3D rendering
- HTML, JavaScript and WebAssembly — browser interface and processing

## Roadmap

Potential improvements (not claims about currently implemented functionality):

- [ ] Automated dependency installation
- [ ] Cross-platform launch scripts
- [ ] Certificate-generation helper
- [ ] Connection status and diagnostics panel
- [ ] Documented configuration options
- [ ] Tested Windows and Termux deployment guides
- [ ] Verified application screenshots and demo video

## License

No license is specified in the supplied project files. Add a `LICENSE` file before describing the project as open source. Choose a license that matches how you want others to use, modify, and distribute your work.

## Author

**AILASH**  
Project: **AILASH // ULTRON CORE**

---

<p align="center">Built for local-network experimentation with browser-based computer vision and 3D interfaces.</p>
