# API Vuln CTF (Hosted on port 5000)

**API Vuln CTF** — purposely vulnerable API Capture-The-Flag environment for learning OWASP API Security. This repository corresponds to the instance you run and host on **port 5000** (e.g. `http://localhost:5000`).

---

## 🔥 Quick summary

* Lightweight API CTF with **8 vulnerable labs** (flags per lab).
* Focus areas: BOLA/IDOR, Broken Authentication, JWT issues, Mass Assignment, Rate-limit bypass, SQLi, Open Redirects, Sensitive Data Exposure.
* This README matches the instance you host on **port 5000**.

---

## 🚀 Quick start (Docker — host on port 5000)

If the container's app listens on port **5000** (common for Flask apps):

```bash
# build locally (optional)
docker build -t hacksudo/apivulnctf:latest .

# run mapping container port 5000 -> host 5000
docker run -d -p 5000:5000 --name apivulnctf hacksudo/apivulnctf:latest

# open the UI/API
http://localhost:5000
```

If the container listens on port 80 but you want to expose it as host port 5000:

```bash
docker run -d -p 5000:80 --name apivulnctf hacksudo/apivulnctf:latest
# open http://localhost:5000
```

> ⚠️ **Security:** Do **not** expose this to the public internet. Run only on isolated/lab networks.

## 📌 Example endpoints

```
GET  /api/labs
GET  /api/labs/<id>
POST /api/labs/<id>/action
POST /api/auth/login
```

Use `http://localhost:5000` as the base URL for requests.

---

## 🧪 Docker Compose (example)

```yaml
version: '3.8'
services:
  apivulnctf:
    image: hacksudo/apivulnctf:latest
    ports:
      - "5000:5000" # or "5000:80" depending on container
    restart: unless-stopped
```

---

## 🔧 Development & local build


Build & run locally:

```bash
docker build -t hacksudo/apivulnctf:dev .
docker run -d -p 5000:5000 --name apivulnctf_dev hacksudo/apivulnctf:dev
```

---

## ✅ Recommended tools

* Burp Suite, Postman/Insomnia, jwt_tool, ffuf, sqlmap (for SQLi testing)

---

## ⚖️ License & Disclaimer

For educational use only. Do **not** target systems you do not own or have explicit permission to test.

License: MIT

---

If you want, I can now:

* Add a short `docker-compose.yml` file into the repo
* Generate a concise `README-short.md` for GitHub profile display
* Produce a Postman Collection for all labs (JSON)

Which one should I add? (docker-compose / readme-short / postman)
