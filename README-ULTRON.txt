AILASH // ULTRON CORE — PHONE CAMERA → PC HAND CONTROL

FILES
  server.py                 HTTPS server + WebRTC signalling relay
  ailash-ultron-core.html   PC 3D core + MediaPipe hand tracking
  phone-camera.html        Phone camera sender page
  lib/                     Downloaded locally on first launch
  cert.pem / key.pem       Generated HTTPS certificate (first launch)

SETUP (KALI LINUX)
1. Put all three files in the same folder.
2. Open a terminal in that folder and run:

     python3 server.py

3. First launch downloads Three.js and MediaPipe assets into ./lib.
   Wait until the URLs are printed.
4. On the PC, open the printed "PC ULTRON CORE" HTTPS URL.
5. On the phone (same Wi-Fi), open the printed "PHONE CAMERA" URL.
6. If Chrome shows a certificate warning, choose Advanced → Proceed.
7. On the PC, press INITIALIZE HAND CONTROL (or CONNECT PHONE CAMERA).
8. On the phone, press ACTIVATE PHONE CAMERA and allow camera permission.
9. Keep both browser tabs open. Hand tracking runs on the PC; camera capture runs
   on the phone. No PC webcam is required.

IMPORTANT
- Phone camera access requires HTTPS. Do not use --http for the phone connection.
- Both devices must be on the same Wi-Fi/LAN and able to reach the PC on TCP 8443.
- If Kali firewall is enabled, allow TCP 8443 on your private LAN.
- The first-time downloads need internet. After assets are downloaded, the app
  serves Three.js and MediaPipe locally; WebRTC may use STUN for connectivity.
- The self-signed certificate warning is expected. Only proceed for the URL
  printed by your own PC server on your private network.
- Default signalling room: ailash-ultron. If running multiple copies, use the
  same ?room=NAME on both URLs to pair the intended phone and PC.

STOP
  Press Ctrl+C in the server terminal.
