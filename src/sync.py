# -*- coding: utf-8 -*-
"""네이버 블로그와 인스타그램에서 최신 글·영상을 받아 data/ 에 저장한다.

build.py 가 실행될 때마다 먼저 호출된다. 네트워크가 막히거나 상대 사이트 구조가 바뀌어
실패하면 이전에 저장해 둔 data/ 파일을 그대로 쓰므로 홈페이지 빌드는 멈추지 않는다.
"""
import html
import io
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime

SRC = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(SRC, "data")
BLOG_ID = "dqaslope"  # 대표 블로그 (홈페이지 링크용). behalf1oj 는 2026-11-17 삭제 확인 후 제외
BLOG_IDS = ["dqaslope"]  # 홈페이지 ‘강산 일상’에 글을 가져올 블로그. 늘리려면 여기에 아이디를 추가
INSTA_USER = "gangsan_30"
BLOG_IMG_DIR = os.path.join(DATA, "blog_img")
INSTA_IMG_DIR = os.path.join(DATA, "insta_img")
UA_MOBILE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148"


def get(url, headers=None, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA_MOBILE, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def save_image(url, path, max_side=1000):
    if os.path.exists(path):
        return True
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(get(url, {"Referer": "https://m.blog.naver.com/"}))).convert("RGB")
        im.thumbnail((max_side, max_side), Image.LANCZOS)
        im.save(path, quality=82, optimize=True, progressive=True)
        return True
    except Exception as e:  # 이미지 하나 실패는 건너뛴다
        print("  image skip:", url[:80], e, file=sys.stderr)
        return False


def strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).replace("​", "").strip()


def parse_post(raw, log_no):
    """본문을 [{"t": "p"|"h"|"img"|"table", ...}] 블록 목록으로 바꾼다."""
    body = raw[raw.find("se-main-container"):]
    parts = re.split(r'<div class="se-component (se-[a-zA-Z]+)', body)
    blocks, n_img = [], 0
    for kind, chunk in zip(parts[1::2], parts[2::2]):
        if kind == "se-text":
            for p in re.findall(r'<p class="se-text-paragraph[^>]*>(.*?)</p>', chunk, re.S):
                t = strip(p)
                if t:
                    blocks.append({"t": "p", "text": t})
        elif kind == "se-quotation":
            t = " ".join(strip(p) for p in re.findall(r'<p class="se-text-paragraph[^>]*>(.*?)</p>', chunk, re.S)).strip()
            if t:
                blocks.append({"t": "h" if len(t) <= 40 else "quote", "text": t})
        elif kind in ("se-image", "se-imageGroup", "se-imageStrip"):
            for u in dict.fromkeys(re.findall(r'(?:data-lazy-src|src)="(https://(?:mblogthumb-phinf|postfiles)\.pstatic\.net/[^"?]+)', chunk)):
                n_img += 1
                name = f"{log_no}-{n_img}.jpg"
                if save_image(u + "?type=w966", os.path.join(BLOG_IMG_DIR, name)):
                    cap = re.search(r'se-image-caption.*?<p[^>]*>(.*?)</p>', chunk, re.S)
                    blocks.append({"t": "img", "src": name, "alt": strip(cap.group(1)) if cap else ""})
        elif kind == "se-table":
            rows = []
            for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", chunk, re.S):
                cells = [strip(td) for td in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
                if any(cells):
                    rows.append(cells)
            if rows:
                blocks.append({"t": "table", "rows": rows})
    return blocks


def fetch_blog(blog_id, old):
    """블로그 하나의 RSS에서 글 목록을 받아 본문까지 읽는다. 이미 받은 글은 저장본을 그대로 쓴다."""
    root = ET.fromstring(get(f"https://rss.blog.naver.com/{blog_id}.xml")).find("channel")
    posts = []
    for it in root.findall("item"):
        log_no = re.search(r"/(\d+)", it.findtext("link")).group(1)
        if log_no in old and old[log_no].get("blocks"):
            posts.append(old[log_no])
            continue
        date = datetime.strptime(it.findtext("pubDate"), "%a, %d %b %Y %H:%M:%S %z")
        post = {
            "id": log_no,
            "blog": blog_id,
            "title": strip(it.findtext("title")),
            "date": date.strftime("%Y-%m-%d"),
            "url": f"https://blog.naver.com/{blog_id}/{log_no}",
            "summary": strip(it.findtext("description"))[:180],
            "tags": [t.strip() for t in (it.findtext("tag") or "").split(",") if t.strip()],
            "blocks": [],
        }
        try:
            post["blocks"] = parse_post(get(f"https://m.blog.naver.com/{blog_id}/{log_no}").decode("utf-8", "replace"), log_no)
        except Exception as e:
            print("blog: 본문 실패", blog_id, log_no, e, file=sys.stderr)
        posts.append(post)
    return posts


def sync_blog():
    """BLOG_IDS 의 모든 블로그 글을 합쳐 최신순으로 저장한다. 한 블로그가 실패하면 그 블로그는 저장본을 쓴다."""
    os.makedirs(BLOG_IMG_DIR, exist_ok=True)
    path = os.path.join(DATA, "blog.json")
    old = {}
    if os.path.exists(path):
        old = {p["id"]: p for p in json.load(open(path, encoding="utf-8"))}
    posts = []
    for blog_id in BLOG_IDS:
        try:
            got = fetch_blog(blog_id, old)
            print(f"blog {blog_id}: {len(got)}개 글")
        except Exception as e:
            got = [p for p in old.values() if p.get("blog", BLOG_IDS[0]) == blog_id]
            print(f"blog {blog_id}: RSS 실패, 저장본 {len(got)}개 사용:", e, file=sys.stderr)
        posts += got
    # 블로그가 지워지거나 글이 내려가도 홈페이지 현장 기록은 남도록, 저장해 둔 글은 계속 보관한다 (2026-12-11)
    posts += list(old.values())
    seen, merged = set(), []
    for p in sorted(posts, key=lambda p: (p["date"], p["id"]), reverse=True):
        if p["id"] not in seen:
            seen.add(p["id"]); merged.append(p)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=1)
    print(f"blog: 전체 {len(merged)}개 글")


def fetch_instagram_official(token):
    """Instagram API(인스타그램 로그인 방식). GitHub 저장소 Secret IG_TOKEN 에 장기 토큰을 넣으면 사용된다."""
    try:  # 토큰 유효기간(60일)을 실행할 때마다 연장한다. 실패해도 기존 토큰으로 계속 진행
        get(f"https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token={token}")
    except Exception:
        pass
    fields = "id,caption,media_type,media_url,thumbnail_url,permalink,timestamp"
    data = json.loads(get(f"https://graph.instagram.com/me/media?fields={fields}&limit=24&access_token={token}"))["data"]
    items = []
    for m in data:
        code = m["permalink"].rstrip("/").split("/")[-1]
        thumb = m.get("thumbnail_url") or m.get("media_url")
        if not thumb or not save_image(thumb, os.path.join(INSTA_IMG_DIR, f"{code}.jpg"), 720):
            continue
        items.append({
            "code": code,
            "url": m["permalink"] if m["permalink"].endswith("/") else m["permalink"] + "/",
            "video": m["media_type"] == "VIDEO",
            "date": m["timestamp"][:10],
            "caption": (m.get("caption") or "").replace("\u200b", "").strip(),
        })
    return items


INSTA_LINKS = os.path.join(DATA, "instagram_links.txt")
SHORTCODE_ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def shortcode_date(code):
    """게시물 주소의 코드에는 올린 시각이 들어 있다 (인스타그램 ID 앞부분 = 2011-08-24 기준 밀리초)."""
    n = 0
    for c in code:
        n = n * 64 + SHORTCODE_ABC.index(c)
    ms = (n >> 23) + 1314220021721
    return datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d")


def fetch_instagram_embed(url):
    """게시물 하나를 인스타그램 공식 퍼가기(embed) 페이지로 읽는다: 대표 사진, 설명글, 영상 여부."""
    m = re.search(r"instagram\.com/(?:[\w.]+/)?(p|reel|reels|tv)/([\w-]+)", url)
    if not m:
        return None
    kind, code = ("reel" if m.group(1) in ("reel", "reels", "tv") else "p"), m.group(2)
    page = get(f"https://www.instagram.com/{kind}/{code}/embed/captioned/").decode("utf-8", "replace")
    img = re.search(r'class="EmbeddedMediaImage"[^>]*src="([^"]+)"', page)
    if not img or not save_image(html.unescape(img.group(1)), os.path.join(INSTA_IMG_DIR, f"{code}.jpg"), 720):
        return None
    cap = re.search(r'<div class="Caption">(.*?)<div class="CaptionComments">', page, re.S) or re.search(r'<div class="Caption">(.*?)</div>', page, re.S)
    text = ""
    if cap:
        body = re.sub(r'<a class="CaptionUsername".*?</a>', "", cap.group(1), count=1, flags=re.S)
        text = html.unescape(re.sub(r"<br\s*/?>", "\n", body))
        text = re.sub(r"<[^>]+>", "", text).replace("\u200b", "").strip()
    is_video = '"is_video":true' in page or kind == "reel"
    return {"code": code, "url": f"https://www.instagram.com/{kind}/{code}/", "video": is_video,
            "date": shortcode_date(code), "caption": text}


def add_instagram_links(items):
    """data/instagram_links.txt 에 적은 게시물 주소 중 아직 없는 것을 추가한다 (공식 연결 전 수동 추가용)."""
    if not os.path.exists(INSTA_LINKS):
        return items
    have = {v["code"] for v in items}
    for line in open(INSTA_LINKS, encoding="utf-8"):
        url = line.strip()
        if not url or url.startswith("#"):
            continue
        m = re.search(r"/(?:p|reel|reels|tv)/([\w-]+)", url)
        if not m or m.group(1) in have:
            continue
        try:
            v = fetch_instagram_embed(url)
        except Exception as e:
            print("  instagram 링크 실패:", url, e, file=sys.stderr)
            continue
        if v:
            items.append(v); have.add(v["code"])
            print("  instagram 링크 추가:", v["code"], v["date"])
    return sorted(items, key=lambda v: v["date"], reverse=True)


def sync_instagram():
    os.makedirs(INSTA_IMG_DIR, exist_ok=True)
    path = os.path.join(DATA, "instagram.json")
    saved = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
    token = os.environ.get("IG_TOKEN", "").strip()
    if token:
        try:
            items = add_instagram_links(fetch_instagram_official(token))
            with open(path, "w", encoding="utf-8") as f:
                json.dump(items, f, ensure_ascii=False, indent=1)
            print(f"instagram(공식 API): {len(items)}개 게시물")
            return
        except Exception as e:
            print("instagram 공식 API 실패, 공개 프로필로 시도:", str(e).split("access_token")[0], file=sys.stderr)
    try:
        raw = get(f"https://i.instagram.com/api/v1/users/web_profile_info/?username={INSTA_USER}",
                  {"x-ig-app-id": "936619743392459", "User-Agent": UA_MOBILE + " Instagram 300.0"})
        edges = json.loads(raw)["data"]["user"]["edge_owner_to_timeline_media"]["edges"]
    except Exception as e:
        print("instagram: 실패, 저장본 사용:", e, file=sys.stderr)
        items = add_instagram_links(list(saved))
        if len(items) != len(saved):
            with open(path, "w", encoding="utf-8") as f:
                json.dump(items, f, ensure_ascii=False, indent=1)
        return
    items = []
    for e in edges:
        n = e["node"]
        cap = (n["edge_media_to_caption"]["edges"] or [{"node": {"text": ""}}])[0]["node"]["text"]
        code = n["shortcode"]
        is_reel = n.get("product_type") == "clips"
        if not save_image(n["display_url"], os.path.join(INSTA_IMG_DIR, f"{code}.jpg"), 720):
            continue
        items.append({
            "code": code,
            "url": f"https://www.instagram.com/{'reel' if is_reel else 'p'}/{code}/",
            "video": bool(n.get("is_video")),
            "date": datetime.fromtimestamp(n["taken_at_timestamp"]).strftime("%Y-%m-%d"),
            "caption": cap.replace("​", "").strip(),
        })
    items = add_instagram_links(items)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    print(f"instagram: {len(items)}개 게시물")


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    sync_blog()
    sync_instagram()
