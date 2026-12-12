"""페이지에 보이는 사진(<img src>)을 가벼운 WebP로 바꾼다.

- JPG 원본은 그대로 둔다: 공유 섬네일(og:image), 구조화 데이터, 사이트맵 이미지는 계속 JPG를 쓴다.
- 이미 만든 WebP는 JPG 내용 해시로 .webp-cache 에 보관해 다음 빌드에서 다시 쓰지 않는다.
- WebP가 JPG보다 크면 바꾸지 않는다.
"""
import hashlib
import os
import re
import shutil
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".webp-cache")
SRC_RE = re.compile(r'(<(?:img|source)\b[^>]*?\bsrc=")([^"]+?\.jpe?g)(")', re.I)
QUALITY = 76


def _convert(job):
    jpg, webp = job
    key = hashlib.sha1(open(jpg, "rb").read()).hexdigest()
    cached = os.path.join(CACHE, key + ".webp")
    if not os.path.exists(cached):
        im = Image.open(jpg)
        im = im.convert("RGB") if im.mode not in ("RGB", "L") else im
        tmp = cached + f".{os.getpid()}.tmp"
        im.save(tmp, "WEBP", quality=QUALITY, method=4)
        os.replace(tmp, cached)
    if os.path.getsize(cached) >= os.path.getsize(jpg):
        return jpg, False
    shutil.copyfile(cached, webp)
    return jpg, True


def run(dist):
    os.makedirs(CACHE, exist_ok=True)
    pages = []
    for base, _, files in os.walk(dist):
        pages += [os.path.join(base, f) for f in files if f.endswith(".html")]
    refs = {}  # html 파일 → [(원래 src, 실제 jpg 경로)]
    jobs = {}
    for p in pages:
        html = open(p, encoding="utf-8").read()
        for _, src, _ in SRC_RE.findall(html):
            if src.startswith(("http:", "https:", "//", "data:")):
                continue
            path = os.path.normpath(os.path.join(os.path.dirname(p), src.split("?")[0]))
            if os.path.exists(path):
                refs.setdefault(p, []).append((src, path))
                jobs[path] = os.path.splitext(path)[0] + ".webp"
    with ProcessPoolExecutor() as ex:
        ok = {jpg for jpg, done in ex.map(_convert, jobs.items(), chunksize=16) if done}
    for p, items in refs.items():
        good = {src for src, path in items if path in ok}
        if not good:
            continue
        html = open(p, encoding="utf-8").read()
        html = SRC_RE.sub(lambda m: m.group(1) + (re.sub(r"\.jpe?g$", ".webp", m.group(2), flags=re.I) if m.group(2) in good else m.group(2)) + m.group(3), html)
        open(p, "w", encoding="utf-8").write(html)
    jb = sum(os.path.getsize(j) for j in ok)
    wb = sum(os.path.getsize(jobs[j]) for j in ok)
    print(f"webp: 사진 {len(ok)}/{len(jobs)}장 변환, {jb // 2**20}MB → {wb // 2**20}MB")
