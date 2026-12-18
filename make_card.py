#!/usr/bin/env python3
"""전자명함 생성기: client.json -> index.html (+ QR 이미지 선택)

사용법:
  python3 make_card.py client.json [출력폴더]
  python3 make_card.py client.json out --qr https://example.com/card/

QR 이미지는 segno가 설치돼 있으면 생성됩니다: pip install segno
"""
import json, sys, html
from pathlib import Path

THEMES = {
    "deep-green": dict(BG="#0d3b2e", CARD="#f7f3e8", INK="#17352b",
                       ACCENT="#b8860b", GOLD="#c9a227", MUTED="#6b7a72"),
    "navy": dict(BG="#14213d", CARD="#ffffff", INK="#14213d",
                 ACCENT="#b8860b", GOLD="#c9a227", MUTED="#6c757d"),
    "warm-cafe": dict(BG="#4a3226", CARD="#fbf5ec", INK="#3d2b1f",
                      ACCENT="#a96b3f", GOLD="#c98f4e", MUTED="#8a7a6d"),
    "mono": dict(BG="#1a1a1a", CARD="#ffffff", INK="#1a1a1a",
                 ACCENT="#555555", GOLD="#999999", MUTED="#777777"),
}

def esc(s): return html.escape(str(s), quote=True)

def contact_rows(c):
    rows = []
    def row(label, value, href=None):
        if not value: return
        inner = (f'<span class="label">{esc(label)}</span>'
                 f'<span class="value">{esc(value)}</span>')
        if href:
            rows.append(f'<a class="row" href="{esc(href)}">{inner}'
                        f'<span class="arrow">›</span></a>')
        else:
            rows.append(f'<div class="row">{inner}</div>')
    phone = c.get("phone", "")
    row("휴대전화", phone, "tel:" + phone.replace("-", "").replace(".", ""))
    row("대표전화", c.get("office", ""),
        "tel:" + c.get("office", "").replace("-", "").replace(".", ""))
    row("이메일", c.get("email", ""), "mailto:" + c.get("email", ""))
    row("웹사이트", c.get("website_label", ""), c.get("website", ""))
    for link in c.get("links", []):
        row(link["label"], link.get("display", link["url"]), link["url"])
    row("팩스", c.get("fax", ""))
    return "\n    ".join(rows)

def vcard(c):
    lines = ["BEGIN:VCARD", "VERSION:3.0",
             f"FN:{c['name']}", f"ORG:{c['company']}",
             f"TITLE:{c['title']}"]
    if c.get("phone"): lines.append(f"TEL;TYPE=CELL:{c['phone']}")
    if c.get("office"): lines.append(f"TEL;TYPE=WORK:{c['office']}")
    if c.get("email"): lines.append(f"EMAIL:{c['email']}")
    if c.get("website"): lines.append(f"URL:{c['website']}")
    if c.get("address"): lines.append(f"ADR;TYPE=WORK:;;{c['address']};;;;")
    lines.append("END:VCARD")
    return "\\n".join(lines)

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    qr_url = None
    if "--qr" in sys.argv:
        qr_url = sys.argv[sys.argv.index("--qr") + 1]
    if not args:
        print(__doc__); return 1
    c = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    out = Path(args[1]) if len(args) > 1 else Path("out-" + c["name"])
    out.mkdir(parents=True, exist_ok=True)

    tpl = (Path(__file__).parent / "template.html.txt").read_text(encoding="utf-8")
    theme = THEMES.get(c.get("theme", "deep-green"), THEMES["deep-green"])
    addr = (f'<div class="addr"><span class="label">주소</span>{esc(c["address"])}</div>'
            if c.get("address") else "")
    values = dict(theme,
        NAME=esc(c["name"]), TITLE=esc(c["title"]),
        TITLE_EN=esc(c.get("title_en", "")), COMPANY=esc(c["company"]),
        COMPANY_EN=esc(c.get("company_en", "")),
        SLOGAN=esc(c.get("slogan", "")), SUB=esc(c.get("sub", "")),
        BUSINESS=esc(c.get("business", "")),
        PHONE_RAW=c.get("phone", "").replace("-", "").replace(".", ""),
        CONTACT_ROWS=contact_rows(c), ADDRESS_BLOCK=addr, VCARD=vcard(c))
    page = tpl
    for k, v in values.items():
        page = page.replace("{{" + k + "}}", str(v))
    (out / "index.html").write_text(page, encoding="utf-8")
    print("생성:", out / "index.html")

    if qr_url:
        try:
            import segno
            segno.make(qr_url, error="m").save(
                str(out / "qr.png"), scale=12, dark=theme["BG"], light="white")
            print("QR 생성:", out / "qr.png")
        except ImportError:
            print("QR 건너뜀: pip install segno 후 다시 실행하세요.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
