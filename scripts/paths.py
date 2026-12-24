"""Every file of the site is called from its root (24/12/2026): /assets/... and not assets/...
The site used to have one address only, and a name without the bar worked. The MANDY FILES now has its own (/mandyfiles and
/mandyfiles/001): there "assets/x" would be looked for in /mandyfiles/assets/x. apply() goes last in build_site.py; the packages
that carry names of files (mf, mf8, fm) go through pack() before their hash."""
import re


def apply(s):
    s = re.sub(r'(?<=["\'`(])assets/', '/assets/', s)
    s = re.sub(r'(?<=, )assets/(?=[^"]*\dw)', '/assets/', s)      # srcset
    left = re.findall(r'(?:src|href|srcset)="assets/|url\(["\']?assets/|"assets/| assets/\S+ \d+w', s)
    if left:
        raise SystemExit(f'paths: {len(left)} arquivos ainda chamados sem a barra: {left[:3]}')
    return s


def pack(raw):
    return raw.replace(b'"assets/', b'"/assets/')
