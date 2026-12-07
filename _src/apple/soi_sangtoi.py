"""Chụp cả trang ở giao diện SÁNG và TỐI; đo tỉ lệ nền tối (sáng) / nền sáng (tối) theo màu nền thật của từng phần tử.

Đo bằng màu nền tính được (getComputedStyle, đi ngược lên cha khi trong suốt) tại lưới điểm — không tính ảnh.
In: trang, % diện tích nền tối khi SÁNG, % nền sáng khi TỐI. Ảnh thu nhỏ 2 bản cạnh nhau → %TEMP%/otl_anh_sangtoi/<trang>.png
"""
import functools
import http.server
import sys
import threading
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

GOC = Path(r"F:\Project\otl-web-demo-claude")
import tempfile
RA = Path(tempfile.gettempdir()) / "otl_anh_sangtoi"     # ảnh soi để ngoài repo
RA.mkdir(exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(GOC))
http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
sv = http.server.ThreadingHTTPServer(("127.0.0.1", 8799), H)
threading.Thread(target=sv.serve_forever, daemon=True).start()
trang = sys.argv[1:] or sorted(p.stem for p in (GOC / "apple").glob("*.html") if p.stem not in ("404",))

DO = r"""() => {
  const W = innerWidth, Hh = document.documentElement.scrollHeight, out = {toi: 0, sang: 0, n: 0, vung: []};
  const nen = el => { for (; el && el !== document.documentElement; el = el.parentElement) {
      const c = getComputedStyle(el).backgroundColor, m = c.match(/[\d.]+/g);
      if (m && (m.length < 4 || +m[3] > 0.5)) return [+m[0], +m[1], +m[2]]; }
    const m = getComputedStyle(document.body).backgroundColor.match(/[\d.]+/g); return [+m[0], +m[1], +m[2]]; };
  for (let y = 40; y < Hh; y += 60) {
    scrollTo(0, Math.max(0, y - innerHeight / 2));
    const yy = y - scrollY;
    for (let x = 20; x < W; x += 80) {
      const el = document.elementFromPoint(x, yy);
      if (!el || el.closest('img,picture,canvas,video,svg,.x3d-vp,iframe')) continue;
      const [r, g, b] = nen(el), L = 0.2126 * r + 0.7152 * g + 0.0722 * b;
      out.n++; if (L < 70) { out.toi++; out.vung.push(y); } if (L > 200) out.sang++;
    }
  }
  scrollTo(0, 0);
  return out;
}"""

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for t in trang:
        anh = []
        kq = {}
        for th in ("light", "dark"):
            pg = b.new_page(viewport={"width": 1440, "height": 900})
            pg.add_init_script(f"try{{localStorage.setItem('otl-theme','{th}')}}catch(e){{}}")
            pg.goto(f"http://127.0.0.1:8799/apple/{t}.html", wait_until="load")
            pg.add_style_tag(content="*{animation:none!important;transition:none!important}.rv,.m-split,[class*=m-]{opacity:1!important;transform:none!important}")
            pg.wait_for_timeout(600)
            kq[th] = pg.evaluate(DO)
            f = RA / f"_{th}.png"
            pg.screenshot(path=str(f), full_page=True)
            im = Image.open(f); im = im.resize((360, max(1, int(im.height * 360 / im.width))))
            anh.append(im)
            pg.close()
        hmax = max(a.height for a in anh)
        o = Image.new("RGB", (740, hmax), "red")
        o.paste(anh[0], (0, 0)); o.paste(anh[1], (380, 0))
        o.save(RA / f"{t}.png")
        s, d = kq["light"], kq["dark"]
        print(f"{t:<40} SANG: nen toi {100 * s['toi'] / max(1, s['n']):5.1f}%   TOI: nen sang {100 * d['sang'] / max(1, d['n']):5.1f}%", flush=True)
    b.close()
sv.shutdown()
