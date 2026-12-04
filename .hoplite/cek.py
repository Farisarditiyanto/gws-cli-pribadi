"""Cek repo untuk sandbox Hoplite (`scripts.check`): HTML utuh, tautan dalam situs ada, berkas verifikasi Google tetap."""
import sys
from html.parser import HTMLParser
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
HALAMAN = ("index.html", "privacy.html")
# Google Search Console menagih nama dan isi berkas ini persis; berubah = verifikasi situs lepas.
VERIFIKASI = "google8403d483d358f130.html"
KOSONG = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track",
          "wbr"}
LUAR = ("http://", "https://", "mailto:", "#")


class Pembaca(HTMLParser):
    def __init__(self):
        super().__init__()
        self.terbuka, self.tautan, self.galat, self.judul = [], [], [], False

    def handle_starttag(self, tag, attrs):
        self.judul = self.judul or tag == "title"
        if tag not in KOSONG:
            self.terbuka.append(tag)
        self.tautan += [nilai for kunci, nilai in attrs if kunci == "href" and nilai]

    def handle_endtag(self, tag):
        if tag in KOSONG:
            return
        if not self.terbuka or self.terbuka[-1] != tag:
            self.galat.append("tag </%s> tidak cocok (terbuka: %s)" % (tag, self.terbuka))
            return
        self.terbuka.pop()


def periksa(nama: str) -> list:
    teks = (AKAR / nama).read_text(encoding="utf-8")
    pembaca = Pembaca()
    pembaca.feed(teks)
    pembaca.close()
    galat = list(pembaca.galat)
    if "<!doctype html>" not in teks.lower():
        galat.append("doctype hilang")
    if not pembaca.judul:
        galat.append("<title> hilang")
    if pembaca.terbuka and not pembaca.galat:
        galat.append("tag belum ditutup %s" % pembaca.terbuka)
    for href in pembaca.tautan:
        if not href.startswith(LUAR) and not (AKAR / href.split("#", 1)[0].split("?", 1)[0]).is_file():
            galat.append("tautan dalam situs hilang -> %s" % href)
    return ["%s: %s" % (nama, baris) for baris in galat]


def main() -> int:
    galat = [baris for nama in HALAMAN for baris in periksa(nama)]
    if (AKAR / VERIFIKASI).read_text(encoding="utf-8").strip() != "google-site-verification: " + VERIFIKASI:
        galat.append("%s: isi berubah" % VERIFIKASI)
    for baris in galat:
        print("GAGAL:", baris)
    if not galat:
        print("OK: %s dan %s" % (", ".join(HALAMAN), VERIFIKASI))
    return 1 if galat else 0


if __name__ == "__main__":
    sys.exit(main())
