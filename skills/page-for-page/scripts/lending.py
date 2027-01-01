"""Lends one finished page to a tablet, or any other device in the same network, for a few hours.

The Files app of an iPhone or iPad shows the text of a saved page but does not run it, so nothing lights up. From an address it works.
Only this one page is given out, only under an address nobody can guess, and only until the time is up.
"""
import email.utils
import html
import http.client
import http.server
import ipaddress
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser

import bind
import language
import sources

HOURS = 3
SAY = {                                            # what stands on the page with the code, in the language of the reader
    "en": ("Read on another device", "Point its camera at this code. Both devices must be on the same Wi-Fi.", "Works until {}, as long as this computer stays awake.", "Stop now", "Stopped."),
    "ja": ("ほかの端末で読む", "カメラをこのコードに向けてください。どちらの端末も同じWi-Fiにつないでください。", "{}まで開けます。パソコンはスリープさせないでください。", "いま終える", "終わりました。"),
    "zh": ("在其他设备上阅读", "用相机扫描此二维码。两台设备需连接同一个 Wi-Fi。", "{} 之前可以打开，请不要让这台电脑休眠。", "立即停止", "已停止。"),
    "zh-hant": ("在其他裝置上閱讀", "用相機掃描此 QR 碼。兩台裝置需連接同一個 Wi-Fi。", "{} 前可以開啟，請勿讓這台電腦進入睡眠。", "立即停止", "已停止。"),
    "ko": ("다른 기기에서 읽기", "카메라로 이 코드를 비추세요. 두 기기가 같은 Wi-Fi에 연결되어 있어야 합니다.", "{}까지 열 수 있습니다. 이 컴퓨터가 잠자기 상태가 되지 않게 해 주세요.", "지금 끝내기", "끝났습니다."),
    "de": ("Auf einem anderen Gerät lesen", "Richte die Kamera auf diesen Code. Beide Geräte müssen im selben WLAN sein.", "Erreichbar bis {}, solange dieser Computer wach bleibt.", "Jetzt beenden", "Beendet."),
    "fr": ("Lire sur un autre appareil", "Visez ce code avec l’appareil photo. Les deux appareils doivent être sur le même Wi-Fi.", "Accessible jusqu’à {}, tant que cet ordinateur n’est pas en veille.", "Arrêter", "Arrêté."),
    "es": ("Leer en otro dispositivo", "Apunta con la cámara a este código. Los dos dispositivos deben estar en la misma red Wi-Fi.", "Disponible hasta las {}, mientras este ordenador no entre en reposo.", "Detener", "Detenido."),
    "it": ("Leggere su un altro dispositivo", "Inquadra questo codice con la fotocamera. I due dispositivi devono essere sulla stessa rete Wi-Fi.", "Disponibile fino alle {}, purché questo computer non vada in standby.", "Interrompi", "Interrotto."),
    "pt": ("Ler em outro aparelho", "Aponte a câmera para este código. Os dois aparelhos precisam estar na mesma rede Wi-Fi.", "Disponível até as {}, desde que este computador não entre em repouso.", "Encerrar", "Encerrado."),
    "nl": ("Lezen op een ander apparaat", "Richt de camera op deze code. Beide apparaten moeten op dezelfde wifi zitten.", "Bereikbaar tot {}, zolang deze computer niet in de slaapstand gaat.", "Nu stoppen", "Gestopt."),
    "ru": ("Читать на другом устройстве", "Наведите камеру на этот код. Оба устройства должны быть в одной сети Wi-Fi.", "Доступно до {}, пока этот компьютер не спит.", "Остановить", "Остановлено."),
}


def words_of(lang):
    lang = lang.lower().replace("_", "-")
    if re.match(r"zh-(hant|tw|hk|mo)\b", lang):
        return SAY["zh-hant"]
    return SAY.get(language.base(lang)) or SAY["en"]


# ---------- the code for the camera: bytes, error correction L, up to 106 of them ----------

SIZES = {1: (19, 7), 2: (34, 10), 3: (55, 15), 4: (80, 20), 5: (108, 26)}    # version: data and correction bytes, all in one block
EXP = [1]
while len(EXP) < 255:
    EXP.append(EXP[-1] * 2 ^ (0x11D if EXP[-1] > 127 else 0))
LOG = {v: k for k, v in enumerate(EXP)}


def correction(data, count):
    """Reed and Solomon: what lets a camera read a smudged code."""
    times = lambda a, b: EXP[(LOG[a] + LOG[b]) % 255] if a and b else 0
    by = [1]
    for i in range(count):
        by = [a ^ times(b, EXP[i]) for a, b in zip(by + [0], [0] + by)]
    rest = list(data) + [0] * count
    for i in range(len(data)):
        first = rest[i]
        for k, factor in enumerate(by):
            rest[i + k] ^= times(factor, first)
    return rest[len(data):]


MASKS = (lambda r, c: (r + c) % 2, lambda r, c: r % 2, lambda r, c: c % 3, lambda r, c: (r + c) % 3, lambda r, c: (r // 2 + c // 3) % 2,
         lambda r, c: r * c % 2 + r * c % 3, lambda r, c: (r * c % 2 + r * c % 3) % 2, lambda r, c: ((r + c) % 2 + r * c % 3) % 2)


def unrest(rows):
    """How hard a pattern is to read: long runs, blocks, shapes that look like a corner mark, too much of one colour."""
    size, points = len(rows), 0
    for lines in (rows, list(zip(*rows))):
        for line in lines:
            text = "".join("1" if v else "0" for v in line)
            points += sum(len(m.group()) - 2 for m in re.finditer(r"0{5,}|1{5,}", text))
            points += 40 * (len(re.findall(r"(?=10111010000)", text)) + len(re.findall(r"(?=00001011101)", text)))
    points += 3 * sum(rows[r][c] == rows[r][c + 1] == rows[r + 1][c] == rows[r + 1][c + 1] for r in range(size - 1) for c in range(size - 1))
    return points + 10 * int(abs(sum(map(sum, rows)) * 20 / size ** 2 - 10))


def code(text):
    """-> rows of 0 and 1"""
    raw = text.encode()
    version = next((v for v, (room, _) in SIZES.items() if len(raw) + 2 <= room), None)
    if version is None:
        raise ValueError("too long for a code")
    room, count = SIZES[version]
    bits = "0100" + format(len(raw), "08b") + "".join(format(b, "08b") for b in raw) + "0000"
    data = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    data += [0xEC, 0x11] * room
    data = data[:room]
    stream = "".join(format(b, "08b") for b in data + correction(data, count))
    size = 17 + 4 * version
    fixed = [[None] * size for _ in range(size)]

    def square(top, left, pattern):
        for r, row in enumerate(pattern):
            for c, v in enumerate(row):
                if 0 <= top + r < size and 0 <= left + c < size:
                    fixed[top + r][left + c] = int(v)
    corner = ["000000000", "011111110", "010000010", "010111010", "010111010", "010111010", "010000010", "011111110", "000000000"]
    for top, left in ((-1, -1), (-1, size - 8), (size - 8, -1)):
        square(top, left, corner)
    if version > 1:
        square(size - 9, size - 9, ["11111", "10001", "10101", "10001", "11111"])
    for i in range(8, size - 8):
        fixed[6][i] = fixed[i][6] = (i + 1) % 2
    around = [(8, c) for c in (0, 1, 2, 3, 4, 5, 7, 8)] + [(r, 8) for r in (7, 5, 4, 3, 2, 1, 0)]
    again = [(size - 1 - i, 8) for i in range(7)] + [(8, size - 8 + i) for i in range(8)]
    for r, c in around + again:
        fixed[r][c] = 0
    fixed[size - 8][8] = 1
    free, up, c = [], True, size - 1
    while c > 0:
        c -= c == 6                                # the column of the dotted line is left out
        free += [(r, k) for r in (range(size - 1, -1, -1) if up else range(size)) for k in (c, c - 1) if fixed[r][k] is None]
        up, c = not up, c - 2
    best = None
    for n, mask in enumerate(MASKS):
        rows = [[v or 0 for v in row] for row in fixed]
        for i, (r, k) in enumerate(free):
            rows[r][k] = (int(stream[i]) if i < len(stream) else 0) ^ (mask(r, k) == 0)
        form = 0b01 << 3 | n                       # level L and the mask, with their own correction
        check = form << 10
        for i in range(14, 9, -1):
            check ^= (0b10100110111 << i - 10) if check >> i & 1 else 0
        form = (form << 10 | check) ^ 0b101010000010010
        for places in (around, again):
            for i, (r, k) in enumerate(places):
                rows[r][k] = form >> 14 - i & 1
        points = unrest(rows)
        if best is None or points < best[0]:
            best = points, rows
    return best[1]


# ---------- the page on loan ----------

SHEET = """<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{title}</title><style>
:root {{ color-scheme: light dark }} body {{ margin: 0; min-height: 100vh; display: grid; place-content: center; justify-items: center; gap: 14px; padding: 24px; box-sizing: border-box; text-align: center; font: 16px/1.6 system-ui, sans-serif }}
h1 {{ font-size: 22px; margin: 0 }} p {{ margin: 0; max-width: 30em }} svg {{ width: min(60vmin, 320px); background: #fff; border-radius: 12px }} a {{ color: inherit; overflow-wrap: anywhere }} small {{ opacity: .7 }}
button {{ font: inherit; padding: 6px 18px; border-radius: 8px; border: 1px solid; background: none; color: inherit; cursor: pointer }}</style></head><body>
<h1>{title}</h1><svg viewBox="-4 -4 {full} {full}" role="img" aria-label="{address}"><path d="{path}" fill="#000"/></svg><p>{how}</p><a href="{address}">{address}</a><small>{until}</small><button>{stop}</button>
<script>document.querySelector("button").onclick = () => fetch("stop", {{ method: "POST" }}).then(() => document.body.textContent = {stopped})</script></body></html>"""


class Lender(http.server.BaseHTTPRequestHandler):
    protocol_version, server_version, sys_version, timeout = "HTTP/1.1", "page-for-page", "", 30

    def answer(self, status, body=b"", kind="text/plain; charset=utf-8", **more):
        self.send_response(status)
        for key, value in {"Content-Type": kind, "Content-Length": str(len(body)), "Cache-Control": "no-store", **{k.replace("_", "-"): v for k, v in more.items()}}.items():
            self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def asked(self):
        """What comes after the secret part of the address, None if that part is wrong."""
        parts = urllib.parse.urlsplit(self.path).path.split("/")
        return "/".join(parts[2:]) if len(parts) > 1 and secrets.compare_digest(parts[1].encode(), self.server.secret.encode()) else None

    def at_home(self):
        return self.client_address[0] == self.server.server_address[0]              # this very computer

    def do_GET(self):
        what = self.asked()
        if what == "":
            return self.page()
        if what == "code" and self.at_home():
            return self.answer(200, self.server.sheet(), "text/html; charset=utf-8")
        self.answer(404, b"Not found")

    do_HEAD = do_GET

    def do_POST(self):
        self.close_connection = True
        if self.asked() == "stop" and self.at_home():
            self.answer(200, b"Stopped")
            threading.Thread(target=self.server.shutdown, daemon=True).start()
        else:
            self.answer(404, b"Not found")

    def page(self):
        try:
            f = open(self.server.file, "rb")
        except OSError:
            return self.answer(404, b"The page is no longer there")
        with f:
            state = os.fstat(f.fileno())
            changed = email.utils.formatdate(state.st_mtime, usegmt=True)
            fresh = {"Cache_Control": "private, max-age=604800", "Last_Modified": changed}
            if self.headers.get("If-Modified-Since") == changed:
                self.send_response(304)
                self.send_header("Last-Modified", changed)
                return self.end_headers()
            self.send_response(200)
            for key, value in {"Content-Type": "text/html; charset=utf-8", "Content-Length": str(state.st_size), "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
                               "X-Robots-Tag": "noindex", **{k.replace("_", "-"): v for k, v in fresh.items()}}.items():
                self.send_header(key, value)
            self.end_headers()
            if self.command != "HEAD":
                shutil.copyfileobj(f, self.wfile, 1 << 18)

    def log_message(self, *args):
        pass

    def handle(self):
        try:
            super().handle()
        except OSError:                            # a tablet that went away in the middle
            pass


class Loan(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, file, address, secret, until):
        self.file, self.secret, self.until = file, secret, until
        super().__init__((address, 0), Lender)

    @property
    def url(self):
        return "http://%s:%d/%s/" % (*self.server_address[:2], self.secret)

    def sheet(self):
        """The window on this computer, with the code for the camera."""
        with open(self.file, encoding="utf-8", errors="replace") as f:
            lang = (re.search(r'<html[^>]*\blang="([^"]*)"', f.read(4000)) or [None, "en"])[1]
        title, how, until, stop, stopped = words_of(lang)
        rows = code(self.url)
        path = "".join("M%d %dh1v1h-1z" % (c, r) for r, row in enumerate(rows) for c, v in enumerate(row) if v)
        safe = {k: html.escape(v) for k, v in dict(lang=lang, title=title, how=how, until=until.format(clock(self.until)), stop=stop, address=self.url).items()}
        return SHEET.format(**safe, path=path, full=len(rows) + 8, stopped=html.escape(repr(stopped), quote=False)).encode()


def clock(when):
    return time.strftime("%H:%M", time.localtime(when))


def serve(file, address, secret, until):
    """Runs in a process of its own. Says where it listens, then answers until the time is up."""
    with Loan(file, address, secret, float(until)) as loan:
        print(loan.server_address[1], flush=True)
        sys.stdout.close()

        def watch():
            while time.time() < loan.until:        # also right after the computer has slept
                time.sleep(min(20, max(0.05, loan.until - time.time())))
            loan.shutdown()
        threading.Thread(target=watch, daemon=True).start()
        loan.serve_forever(poll_interval=0.2)


# ---------- starting and stopping ----------

def addresses():
    """The addresses of this computer in private networks, the one in use first."""
    found = []
    for far in ("8.8.8.8", "192.168.0.1", "192.168.1.1", "10.0.0.1", "172.16.0.1"):  # nothing is sent, the system only tells which way it would go
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            try:
                s.connect((far, 9))
                found.append(s.getsockname()[0])
            except OSError:
                pass
    try:
        found += socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        pass
    home = [ipaddress.ip_network(n) for n in ("192.168.0.0/16", "10.0.0.0/8", "172.16.0.0/12")]
    return [a for a in dict.fromkeys(found) if any(ipaddress.ip_address(a) in n for n in home)]


def finished(target):
    """The page of a folder made by reader.py, or the page itself."""
    file = os.path.join(target, os.path.basename(os.path.abspath(target)) + ".html") if os.path.isdir(target) else target
    if not os.path.isfile(file) or not file.lower().endswith((".html", ".htm")):
        raise sources.Refuse("There is no finished page in %s yet. Build it first: reader.py build %s" % (target, target))
    return os.path.abspath(file)


def ask(url, method, extra=""):
    place = urllib.parse.urlsplit(url)
    line = http.client.HTTPConnection(place.hostname, place.port, timeout=5)
    try:
        line.request(method, place.path + extra, headers={"Content-Length": "0"} if method == "POST" else {})
        return line.getresponse().status
    except OSError:
        return None
    finally:
        line.close()


def stop(url):
    if not re.fullmatch(r"http://[0-9.]+:\d+/[a-z0-9]+/", url):
        raise sources.Refuse("Give the address exactly as it was printed, such as http://192.168.1.23:50123/k7m2pq9xwd/")
    print("Stopped. The address no longer works." if ask(url, "POST", "stop") == 200 else "Nothing answers at that address: it has ended already.")


def lend(target, hours=HOURS, address=None, window=True):
    file = finished(target)
    if not 0 < hours <= 24:
        raise sources.Refuse("Choose between a few minutes and 24 hours, for example --hours 3.")
    known = addresses()
    if not address and not known:
        raise sources.Refuse("This computer is in no local network. Connect it to the Wi-Fi the tablet uses, then try again.")
    address, until = address or known[0], time.time() + hours * 3600
    secret = "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(10))      # nothing that looks alike when typed by hand
    apart = dict(creationflags=0x00000008 | 0x00000200 | 0x08000000) if os.name == "nt" else dict(start_new_session=True)
    child = subprocess.Popen([sys.executable, "-B", os.path.abspath(__file__), file, address, secret, repr(until)],
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, close_fds=True, **apart)
    port = child.stdout.readline().strip().decode()
    child.stdout.close()
    url = "http://%s:%s/%s/" % (address, port, secret)
    if not port or ask(url, "HEAD") != 200:
        child.kill()
        raise sources.Refuse("No port could be opened at %s. In a sandbox, ask for permission to listen on the local network and run this again." % address)
    child.returncode = 0                           # it goes on by itself, nobody waits for it
    print("On the tablet, open: " + url)
    if window and webbrowser.open(url + "code"):
        print("A window with a QR code for its camera is open on this computer.")
    print("Both devices must be on the same Wi-Fi. It works until %s, as long as this computer stays awake." % clock(until))
    print("Everybody in this network who has the address can read the page. Use it at home, not in a public network.")
    print('To end it sooner: reader.py lend --stop "%s"' % url)
    others = [a for a in known if a != address]
    print("If the tablet cannot open it: allow incoming connections for Python if the firewall asks; guest networks often keep devices apart%s."
          % ("; or try --address " + " or ".join(others) if others else ""))


if __name__ == "__main__":
    serve(*sys.argv[1:5])
