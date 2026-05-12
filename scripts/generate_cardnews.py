#!/usr/bin/env python3
"""
@stoock_dm 카드뉴스 생성기
scripts.txt 를 파싱해 Instagram 1080×1080 슬라이드를 자동 생성한다.

Usage:
    python generate_cardnews.py \\
        --script  assets/iren/20260512_FY26Q3_Earning/scripts.txt \\
        --output  assets/iren/20260512_FY26Q3_Earning/ \\
       [--assets  assets/iren/20260512_FY26Q3_Earning/] \\
       [--font-dir ~/Library/Fonts]
"""
from __future__ import annotations
import argparse, os, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# ─── 디자인 상수 ───────────────────────────────────────────────────────────────
W, H    = 1080, 1080
ACCOUNT = "@stoock_dm"
PAD     = 48
MAX_W   = W - PAD * 2

BLACK       = (0,   0,   0)
WHITE       = (255, 255, 255)
ORANGE      = (255, 107,  53)
LIGHT_GRAY  = (200, 200, 200)
RED_ACCENT  = (220,  60,  60)
BLUE_ACCENT = ( 60, 140, 220)
DARK_BG     = (  8,   8,   8)

# ─── 폰트 자동 탐색 ────────────────────────────────────────────────────────────
_FONT_DIRS: list[Path] = [
    Path.home() / "Library/Fonts",           # macOS 사용자
    Path("/Library/Fonts"),                   # macOS 시스템
    Path("/System/Library/Fonts"),            # macOS 내장
    Path("/opt/homebrew/share/fonts"),        # Homebrew Apple Silicon
    Path("/usr/local/share/fonts"),           # Homebrew Intel
    Path("/usr/share/fonts/opentype/noto"),  # Ubuntu
    Path("/usr/share/fonts/noto-cjk"),
]
_FONT_FILES = {
    "regular": ["NotoSansCJK-Regular.ttc", "NotoSansCJKkr-Regular.otf",
                "MinSans-Regular.otf", "AppleGothic.ttf"],
    "bold":    ["NotoSansCJK-Bold.ttc",    "NotoSansCJKkr-Bold.otf",
                "MinSans-Bold.otf",    "AppleGothic.ttf"],
    "black":   ["NotoSansCJK-Black.ttc",   "NotoSansCJKkr-Black.otf",
                "MinSans-Black.otf",   "MinSans-ExtraBold.otf"],
}
_found: dict[str, str | None] = {}
_fcache: dict[tuple, ImageFont.FreeTypeFont] = {}
_img_size_cache: dict[str, tuple[int, int]] = {}


def add_font_dir(d: str) -> None:
    _FONT_DIRS.insert(0, Path(d))
    _found.clear(); _fcache.clear()


def _find_font(weight: str) -> str | None:
    if weight in _found:
        return _found[weight]
    for d in _FONT_DIRS:
        for name in _FONT_FILES.get(weight, []):
            p = d / name
            if p.exists():
                _found[weight] = str(p); return str(p)
    _found[weight] = None
    return None


def get_font(size: int, weight: str = "regular") -> ImageFont.FreeTypeFont:
    key = (size, weight)
    if key not in _fcache:
        path = _find_font(weight)
        if path:
            _fcache[key] = ImageFont.truetype(path, size)
        else:
            print(f"⚠️  Noto Sans CJK({weight}) 없음 — 한글 깨짐 가능. brew install --cask font-noto-sans-cjk 권장", file=sys.stderr)
            _fcache[key] = ImageFont.load_default()
    return _fcache[key]


# ─── 텍스트 측정 ───────────────────────────────────────────────────────────────
def text_w(draw: ImageDraw.ImageDraw, text: str, font) -> int:
    bb = draw.textbbox((0, 0), text, font=font); return bb[2] - bb[0]


def text_h(draw: ImageDraw.ImageDraw, text: str, font) -> int:
    bb = draw.textbbox((0, 0), text, font=font); return bb[3] - bb[1]


def fit_font(draw, text: str, max_w: int, base_sz: int, weight="bold", min_sz=18):
    sz = base_sz
    while sz >= min_sz:
        f = get_font(sz, weight)
        if text_w(draw, text, f) <= max_w:
            return f
        sz -= 2
    return get_font(min_sz, weight)


# ─── 그리기 유틸 ───────────────────────────────────────────────────────────────
def draw_highlighted_text(draw, text: str, x: int, y: int,
                          base_font, hl_font, max_w: int, gap=12) -> int:
    """단어별 줄바꿈 + 금융 숫자 ORANGE 강조."""
    lh = text_h(draw, "가Ag", base_font) + gap

    def _is_hl(word: str) -> bool:
        return bool(_FIN_RE.search(word.strip(".,!?~")))

    def _draw_line(words):
        cx = x
        for w in words:
            is_hl = _is_hl(w)
            f = hl_font if is_hl else base_font
            c = ORANGE if is_hl else WHITE
            draw.text((cx, y_), w, font=f, fill=c)
            cx += text_w(draw, w + " ", f)

    words = text.split()
    lines: list[list[str]] = []
    cur, cur_w = [], 0
    for word in words:
        f = hl_font if _is_hl(word) else base_font
        ww = text_w(draw, word + " ", f)
        if cur and cur_w + ww > max_w:
            lines.append(cur); cur, cur_w = [], 0
        cur.append(word); cur_w += ww
    if cur:
        lines.append(cur)

    y_ = y
    for line in lines:
        _draw_line(line); y_ += lh
    return y_


def draw_inline_parts(draw, parts, x: int, y: int) -> int:
    """parts: [(text, font, color), ...]  — 색상 혼합 한 줄 렌더."""
    margin = W - PAD
    cx, mlh = x, 0
    for text, font, color in parts:
        _tw = text_w(draw, text, font); _th = text_h(draw, text, font)
        if cx + _tw > margin and cx != x:
            y += mlh + 8; cx = x; mlh = 0
        draw.text((cx, y), text, font=font, fill=color)
        cx += _tw + 2; mlh = max(mlh, _th)
    return y + mlh


def load_bg(path: str, target_w=W, target_h=H, darken=0.45) -> Image.Image:
    img = Image.open(path).convert("RGB")
    iw, ih = img.size
    r = max(target_w / iw, target_h / ih)
    nw, nh = int(iw * r), int(ih * r)
    img = img.resize((nw, nh), Image.LANCZOS)
    l_, t_ = (nw - target_w) // 2, (nh - target_h) // 2
    img = img.crop((l_, t_, l_ + target_w, t_ + target_h))
    ov = Image.new("RGB", (target_w, target_h), (0, 0, 0))
    return Image.blend(img, ov, darken)


def add_bottom_gradient(img: Image.Image, height=520) -> Image.Image:
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for i in range(height):
        a = int(255 * (i / height) ** 0.7)
        gd.line([(0, H - height + i), (W, H - height + i)], fill=(0, 0, 0, a))
    return Image.alpha_composite(img.convert("RGBA"), g).convert("RGB")


def add_top_gradient(img: Image.Image, height=300) -> Image.Image:
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for i in range(height):
        a = int(200 * (1 - i / height) ** 0.8)
        gd.line([(0, i), (W, i)], fill=(0, 0, 0, a))
    return Image.alpha_composite(img.convert("RGBA"), g).convert("RGB")


def paste_top_image(bg: Image.Image, path: str, top_h=360, darken=0.3) -> Image.Image:
    top = load_bg(path, target_w=W, target_h=top_h, darken=darken)
    fade = Image.new("RGBA", (W, top_h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fade)
    fh = 130
    for i in range(fh):
        a = int(255 * (i / fh))
        fd.line([(0, top_h - fh + i), (W, top_h - fh + i)], fill=(0, 0, 0, a))
    top = Image.alpha_composite(top.convert("RGBA"), fade).convert("RGB")
    bg.paste(top, (0, 0)); return bg


def add_top_label(img: Image.Image, label: str, accent=BLUE_ACCENT) -> Image.Image:
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, 52], fill=(0, 0, 0))
    draw.rectangle([0, 0, 6, 52], fill=accent)
    font = fit_font(draw, label, W - 32, 28, "bold")
    draw.text((22, 12), label, font=font, fill=WHITE)
    return img


def add_logo_badge(img: Image.Image) -> Image.Image:
    draw = ImageDraw.Draw(img)
    font, pad = get_font(28, "bold"), 14
    _tw = text_w(draw, ACCOUNT, font); _th = text_h(draw, ACCOUNT, font)
    rx, ry = W - _tw - pad * 2 - 28, H - _th - pad * 2 - 28
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle([rx - 4, ry - 4, rx + _tw + pad * 2 + 4, ry + _th + pad * 2 + 4],
                          radius=10, fill=(0, 0, 0, 160))
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    ImageDraw.Draw(img).text((rx + pad, ry + pad), ACCOUNT, font=font, fill=ORANGE)
    return img


def draw_divider(draw, y: int, color=ORANGE) -> int:
    draw.rectangle([PAD, y, W - PAD, y + 3], fill=color); return y + 22


def draw_summary_box(draw, x1: int, y1: int, x2: int,
                     text_lines: list[tuple[str, tuple]], font,
                     bg_fill=(30, 30, 30), outline=ORANGE, radius=14,
                     px=20, py=14) -> int:
    lh = text_h(draw, "가Ag", font) + 10
    bh = py * 2 + lh * len(text_lines)
    draw.rounded_rectangle([x1, y1, x2, y1 + bh], radius=radius, fill=bg_fill)
    draw.rounded_rectangle([x1, y1, x2, y1 + bh], radius=radius, outline=outline, width=2)
    ty = y1 + py
    for t, c in text_lines:
        draw.text((x1 + px, ty), t, font=font, fill=c); ty += lh
    return y1 + bh


# ─── 금융 하이라이트 정규식 ────────────────────────────────────────────────────
_FIN_RE = re.compile(
    r'\$[\d,]+(?:\.\d+)?[BKMGT]?'      # $3.4B  $70
    r'|[\d,]+(?:\.\d+)?(?:GW|MW|KW)'   # 5GW  60MW
    r'|[\d,]+(?:\.\d+)?%'              # 20%
    r'|\b(?:ARR|GW|MW|ETF)\b'
)

_TEXT_NORMALIZE = {
    "파트너쉽": "파트너십",
    "첫번째": "첫 번째",
    "Mirantis을": "Mirantis를",
}

# ─── 배경 이미지 탐색 ─────────────────────────────────────────────────────────
_IMG_EXT = {'.jpg', '.jpeg', '.png', '.webp'}


_SLIDE_RE = re.compile(r'^slide\d', re.IGNORECASE)

def find_bg_img(assets_dir: Path | None, kws: list[str] = ()) -> Path | None:
    if not assets_dir or not assets_dir.is_dir():
        return None
    # slide*.jpg 는 생성된 출력 파일이므로 배경 후보에서 제외
    imgs = sorted(p for p in assets_dir.iterdir()
                  if p.suffix.lower() in _IMG_EXT
                  and not _SLIDE_RE.match(p.name))
    if not imgs:
        return None
    kws_l = [k.lower() for k in kws if len(k) > 2]
    for img in imgs:
        if any(k in img.stem.lower() for k in kws_l):
            return img
    return imgs[0]


def _safe(s: str) -> str:
    return re.sub(r'[^\w가-힣]+', '_', s).strip('_')


def _normalize_text(text: str) -> str:
    for src, dst in _TEXT_NORMALIZE.items():
        text = text.replace(src, dst)
    return re.sub(r'\s+', ' ', text).strip()


def _get_image_size(path: str | Path) -> tuple[int, int]:
    key = str(path)
    if key not in _img_size_cache:
        with Image.open(path) as img:
            _img_size_cache[key] = img.size
    return _img_size_cache[key]


# ─── 스크립트 파서 ─────────────────────────────────────────────────────────────
def parse_scripts(path: str | Path) -> dict:
    """
    scripts.txt 파싱.
    반환: {'title': str, 'ticker': str, 'sections': [{'type', 'label', 'bullets'}]}
    """
    text = Path(path).read_text(encoding='utf-8')
    lines = [l.rstrip() for l in text.split('\n')]
    title, sections, cur = '', [], None

    for line in lines:
        s = line.strip()
        if not title and s:
            title = _normalize_text(s); continue
        if s.startswith('🔵') or s.startswith('🔴'):
            if cur: sections.append(cur)
            cur = {
                'type': 'blue' if s.startswith('🔵') else 'red',
                'label': _normalize_text(re.sub(r'^[🔵🔴]\s*', '', s)),
                'bullets': [],
            }
        elif s.startswith('-') and cur is not None:
            b = s[1:].strip()
            if b: cur['bullets'].append(_normalize_text(b))
    if cur:
        sections.append(cur)

    m = re.match(r'^([A-Z]{2,6})\b', title)
    return {'title': title, 'ticker': m.group(1) if m else '', 'sections': sections}


# ═══════════════════════════════════════════════════════════════════════════════
# 슬라이드 렌더러
# ═══════════════════════════════════════════════════════════════════════════════

def _pick_hook_bullet(bullets: list[str]) -> str | None:
    """숫자/금액 포함 불릿을 hook 서브헤드로 선정. 없으면 None."""
    for b in bullets:
        if _FIN_RE.search(b):
            return b
    return bullets[0] if bullets else None


def _compact_cover_hook(hook: str | None, ticker: str) -> str | None:
    """커버 hook을 더 짧고 강하게 압축한다."""
    if not hook:
        return None

    nums = _FIN_RE.findall(hook)
    if "워런트" in hook or "주식 매입 권리" in hook:
        amount = nums[0] if nums else None
        strike = next((n for n in nums[1:] if n.startswith("$")), None)
        if amount and strike:
            subject = ticker or "NVIDIA"
            return f"{subject} 워런트 {amount} · 행사가 {strike}"

    if "ARR" in hook and nums:
        return f"연간 {nums[0]} ARR 확보"

    if "가이던스" in hook and nums:
        return f"가이던스 대비 AI 클라우드 매출 {nums[-1]}"

    short = re.sub(r'^[A-Z][A-Z0-9& ]+,?\s*', '', hook)
    short = short.replace("주식 매입 권리", "워런트")
    short = short.replace("체결 —", "·")
    short = short.replace("체결 -", "·")
    short = re.sub(r'\s+', ' ', short).strip(" .")
    return short


def render_cover(data: dict, assets_dir: Path | None, output_dir: Path) -> None:
    # 티커 키워드로 종목 전용 이미지 우선 탐색 (예: iren_sweetwater.jpg)
    ticker_kws = [data['ticker']] if data['ticker'] else []
    bg_path = find_bg_img(assets_dir, ticker_kws)
    if bg_path:
        bg = load_bg(str(bg_path), darken=0.38)
        bg = add_bottom_gradient(bg, height=660)
        bg = add_top_gradient(bg, height=220)
    else:
        bg = Image.new("RGB", (W, H), (8, 8, 12))
        d0 = ImageDraw.Draw(bg)
        for i in range(0, W, 60): d0.line([(i, 0), (i, H)], fill=(22, 22, 28), width=1)
        for j in range(0, H, 60): d0.line([(0, j), (W, j)], fill=(22, 22, 28), width=1)

    draw = ImageDraw.Draw(bg)
    ticker, title, secs = data['ticker'], data['title'], data['sections']

    # ── 그리드 썸네일 기준: 작은 보조 텍스트는 줄이고 핵심 3요소만 남긴다 ──
    tf = fit_font(draw, ticker, MAX_W, 110, "black") if ticker else None
    label = secs[0]['label'] if secs else ""
    lf = fit_font(draw, label, MAX_W, 68, "bold") if label else None
    hook = _compact_cover_hook(
        _pick_hook_bullet(secs[0]['bullets']) if secs and secs[0]['bullets'] else None,
        ticker,
    )
    hf = fit_font(draw, hook, MAX_W - 8, 44, "bold") if hook else None

    block_h = 0
    if tf:    block_h += text_h(draw, ticker, tf) + 28
    if lf:    block_h += text_h(draw, label,  lf) + 22
    if hf and hook: block_h += 14 + text_h(draw, hook, hf) + 10

    # 배치 시작 y: 하단 영역에서 더 크게 보이도록 압축 배치
    area_top, area_bot = 580, 930
    y = max(area_top, (area_top + area_bot - block_h) // 2)

    if ticker and tf:
        draw.text((PAD, y), ticker, font=tf, fill=WHITE)
        y += text_h(draw, ticker, tf) + 28

    if secs and lf:
        draw.text((PAD, y), label, font=lf, fill=ORANGE)
        y += text_h(draw, label, lf) + 22

    # hook 서브헤드 — 가장 강렬한 수치 불릿 (WHITE + ORANGE 수치 강조)
    if hook and hf:
        # 얇은 오렌지 구분선 후 hook 텍스트
        draw.rectangle([PAD, y, PAD + 84, y + 3], fill=ORANGE)
        y += 14
        draw_highlighted_text(draw, hook, PAD, y, hf, get_font(44, "bold"), MAX_W, gap=10)

    bg = add_logo_badge(bg)
    out = output_dir / "slide01_cover.jpg"
    bg.save(str(out), quality=95)
    print(f"✅ slide01_cover.jpg")


def _pick_summary_bullet(bullets: list[str], body_bullets: list[str]) -> str | None:
    """요약 박스용 불릿 선정.
    1) body에 없는 불릿 중 숫자 포함 우선
    2) body에 없는 불릿 중 마지막
    3) 모두 body에 있을 때 → body 중 숫자 포함 불릿 (시각적 앵커 역할)
    불릿 1개이면 None."""
    if not bullets or len(bullets) < 2:
        return None
    non_body = [b for b in bullets if b not in body_bullets]
    # body에 없는 불릿 중 숫자 포함 우선
    for b in non_body:
        if _FIN_RE.search(b):
            return b
    if non_body:
        return non_body[-1]
    # 모두 body에 있음 → 역순으로 숫자 포함 불릿 우선
    for b in reversed(body_bullets):
        if _FIN_RE.search(b):
            return b
    # FIN_RE 없어도 마지막 불릿이 synthesis statement이면 visual anchor로 허용
    # (단, 불릿이 3개 이상일 때만 — 2개이면 중복이 너무 뚜렷함)
    if len(body_bullets) >= 3:
        return body_bullets[-1]
    return None


def _rewrite_summary_text(sec_type: str, label: str, bullets: list[str], selected: str | None) -> str | None:
    """요약 박스를 본문 복사가 아닌 한 줄 해석으로 재작성한다."""
    label_l = label.lower()
    joined = " ".join(bullets)

    if "mirantis" in label_l:
        return "HW 중심 구조에서 SW까지 밸류체인 확장"
    if "nostrum" in label_l:
        return "유럽 진출로 3대륙 전력 파이프라인 완성"
    if "5gw" in label_l and ("워런트" in joined or "주식 매입 권리" in joined):
        return "NVIDIA도 IREN 성장 업사이드에 직접 연동"
    if "60mw" in label_l or "$3.4b" in label_l:
        return "핵심은 60MW 자체보다 200MW+ 증설 옵션"
    if sec_type == "red" and "gpu 공급 병목" in label_l:
        return "단기 실적보다 GPU 공급 정상화 시점이 핵심 변수"
    if sec_type == "red" and "horizon" in label_l:
        return "일정 지연이지만 연말 매출화 가이던스는 유지"

    if selected and selected not in bullets[:3]:
        return selected
    return None


def _should_use_full_bg(bg_path: Path | None, n_bullets: int) -> bool:
    """좁은 제품컷이나 저해상도 이미지는 full-bleed로 처리해 어색한 strip을 피한다."""
    if bg_path is None:
        return False
    if n_bullets <= 3:
        return True

    iw, ih = _get_image_size(bg_path)
    aspect = iw / ih if ih else 1
    low_res = iw < 1200 or ih < 700
    near_square = aspect < 1.45
    return n_bullets <= 4 and (low_res or near_square)


def _estimate_bullet_height(draw, bullet: str, base_f, max_w: int, gap: int) -> int:
    """불릿 하나가 차지할 예상 픽셀 높이 (줄바꿈 포함)."""
    lh = text_h(draw, "가Ag", base_f) + gap
    words = bullet.split()
    lines, cur_w = 1, 0
    for w in words:
        ww = text_w(draw, w + " ", base_f)
        if cur_w + ww > max_w and cur_w > 0:
            lines += 1; cur_w = ww
        else:
            cur_w += ww
    return lh * lines


def render_content_slide(sec: dict, idx: int,
                         assets_dir: Path | None, output_dir: Path) -> None:
    sec_type, label, bullets = sec['type'], sec['label'], sec['bullets']
    accent = BLUE_ACCENT if sec_type == 'blue' else RED_ACCENT

    bg_path = find_bg_img(assets_dir, label.split())
    n_bullets = len(bullets)

    # 불릿 ≤ 3이면 전체 배경 이미지 + 하단 그라데이션 (cover 스타일)
    # 불릿 4+이면 상단 스트립 이미지 + 검정 본문 영역
    FULL_BG_MODE = _should_use_full_bg(bg_path, n_bullets)

    if FULL_BG_MODE:
        bg = load_bg(str(bg_path), darken=0.48 if n_bullets >= 4 else 0.40)
        bg = add_bottom_gradient(bg, height=580)
        bg = add_top_gradient(bg, height=180)
        content_top = 440  # 하단 절반 시작
    elif bg_path:
        TOP_H = 400  # 상단 이미지 높이
        bg = Image.new("RGB", (W, H), BLACK)
        bg = paste_top_image(bg, str(bg_path), top_h=TOP_H, darken=0.25)
        content_top = TOP_H - 40  # 페이드 영역과 약간 겹쳐서 gap 최소화
    else:
        bg = Image.new("RGB", (W, H), DARK_BG)
        content_top = 76

    bg = add_top_label(bg, label, accent)
    draw = ImageDraw.Draw(bg)

    # ── 섹션 헤더 (multi-line 지원: max_w 기준으로 fit, 최대 52pt) ──
    sec_font = fit_font(draw, label, MAX_W, 52, "black", min_sz=24)
    # 헤더가 래핑될 경우 높이 재계산
    def _header_height(draw, text, font, max_w):
        words = text.split()
        lines, cw = 1, 0
        lh = text_h(draw, "가Ag", font) + 6
        for w in words:
            ww = text_w(draw, w + " ", font)
            if cw + ww > max_w and cw > 0: lines += 1; cw = ww
            else: cw += ww
        return lh * lines
    header_h = _header_height(draw, label, sec_font, MAX_W)

    # ── 본문 불릿 — 불릿 수에 따라 폰트 동적 조정 ──
    n = len(bullets)
    body_bullets = bullets[:min(n, 4)]
    # 불릿 수 적을수록 폰트 크게 → 공간 활용
    body_sz = {1: 38, 2: 36, 3: 34}.get(len(body_bullets), 32)
    base_f = get_font(body_sz, "regular")
    hl_f   = get_font(body_sz, "bold")

    summary_bullet = _pick_summary_bullet(bullets, body_bullets)
    summary_text = _rewrite_summary_text(sec_type, label, bullets, summary_bullet)

    sum_f = get_font(31, "bold")
    BOX_H = 0
    if summary_text:
        box_max_w = W - 40 * 2 - 20 * 2
        # 박스 높이 추정
        words = summary_text.split()
        lines_cnt = 1; cw = 0; prefix = "→  "
        for w in words:
            ww = text_w(draw, prefix + w + " ", sum_f) if not cw else text_w(draw, w + " ", sum_f)
            if cw + ww > box_max_w and cw > 0: lines_cnt += 1; cw = ww
            else: cw += ww
        BOX_H = 14 * 2 + (text_h(draw, "가", sum_f) + 10) * lines_cnt + 12  # py*2 + lh*lines + margin

    # ── 수직 배치: 이미지 바로 아래서 시작, 남은 공간을 bullet 간격으로 흡수 ──
    DIVIDER_H = 22
    BOTTOM_SAFE = H - 80  # 로고 배지 위
    y_start = content_top + 20  # 이미지 끝에서 20px 아래 즉시 시작
    y = y_start

    # 가용 공간에서 헤더+divider+박스 고정 높이를 빼고 남은 공간을 bullet 사이 GAP으로 분배
    fixed_h = header_h + 14 + DIVIDER_H + (BOX_H + 16 if summary_text else 0)
    bullet_base_h = sum(_estimate_bullet_height(draw, b, base_f, MAX_W, 0) for b in body_bullets)
    avail_for_gaps = BOTTOM_SAFE - y_start - fixed_h - bullet_base_h
    n_gaps = len(body_bullets)
    # summary 없을 때 GAP을 더 키워 빈 공간 흡수
    gap_max = 28 if summary_text else 44
    GAP = max(18, min(gap_max, avail_for_gaps // n_gaps)) if n_gaps > 0 else 24

    draw.text((PAD, y), label, font=sec_font, fill=WHITE)
    y += header_h + 14
    y = draw_divider(draw, y, color=accent)

    BULLET_PREFIX = "·  "
    pf = get_font(body_sz, "regular")  # 프리픽스 폰트
    for bullet in body_bullets:
        # 불릿 프리픽스 (LIGHT_GRAY · 문자)
        prefix_w = text_w(draw, BULLET_PREFIX, pf)
        draw.text((PAD, y), BULLET_PREFIX, font=pf, fill=LIGHT_GRAY)
        y = draw_highlighted_text(draw, bullet, PAD + prefix_w, y, base_f, hl_f, MAX_W - prefix_w) + GAP

    if summary_text:
        # summary box를 bullets 직후 배치, 하단 초과 시 BOTTOM_SAFE 제한
        box_y = min(y + 8, BOTTOM_SAFE - BOX_H - 10)
        box_max_w = W - 40 * 2 - 20 * 2
        prefix = "→  "
        words = summary_text.split()
        raw_lines: list[str] = []
        cur: list[str] = []
        for w in words:
            candidate = (prefix if not raw_lines else "   ") + " ".join(cur + [w])
            if text_w(draw, candidate, sum_f) <= box_max_w:
                cur.append(w)
            else:
                raw_lines.append((prefix if not raw_lines else "   ") + " ".join(cur))
                cur = [w]
        if cur:
            raw_lines.append((prefix if not raw_lines else "   ") + " ".join(cur))
        draw_summary_box(draw, 40, box_y, W - 40,
                         [(ln, WHITE) for ln in raw_lines], sum_f, outline=accent)

    bg = add_logo_badge(bg)
    fname = f"slide{idx:02d}_{_safe(label[:20])}.jpg"
    bg.save(str(output_dir / fname), quality=95)
    print(f"✅ {fname}")


def render_cta(n_total: int, output_dir: Path) -> None:
    bg = Image.new("RGB", (W, H), BLACK)
    d0 = ImageDraw.Draw(bg)
    for i in range(0, W, 60): d0.line([(i, 0), (i, H)], fill=(20, 20, 20), width=1)
    for j in range(0, H, 60): d0.line([(0, j), (W, j)], fill=(20, 20, 20), width=1)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r in range(300, 0, -10):
        a = int(40 * (1 - r / 300))
        gd.ellipse([(W//2 - r, H//2 - r), (W//2 + r, H//2 + r)], fill=(255, 107, 53, a))
    bg = Image.alpha_composite(bg.convert("RGBA"), glow).convert("RGB")
    draw = ImageDraw.Draw(bg)

    def cx(t, f): return (W - text_w(draw, t, f)) // 2

    q = "더 많은 미국 주식 · 증시 소식이 궁금하다면?"
    qf = fit_font(draw, q, W - 96, 38, "bold")
    draw.text((cx(q, qf), 180), q, font=qf, fill=WHITE)
    draw.rectangle([(W//2 - 200, 248), (W//2 + 200, 250)], fill=ORANGE)

    af = fit_font(draw, ACCOUNT, W - 96, 88, "black")
    draw.text((cx(ACCOUNT, af), 270), ACCOUNT, font=af, fill=ORANGE)

    sub = "스톡디엠 | 미국 주식 · 증시"
    sf = fit_font(draw, sub, W - 96, 34, "regular")
    draw.text((cx(sub, sf), 390), sub, font=sf, fill=LIGHT_GRAY)

    btn = "+ 팔로우"
    bf = get_font(38, "bold")
    bw, bh = text_w(draw, btn, bf), text_h(draw, btn, bf)
    bx, by = (W - bw - 48) // 2, 452
    draw.rounded_rectangle([bx, by, bx + bw + 48, by + bh + 24], radius=30, fill=ORANGE)
    draw.text((bx + 24, by + 12), btn, font=bf, fill=WHITE)

    draw.rectangle([(W//2 - 300, 560), (W//2 + 300, 562)], fill=(50, 50, 50))

    v1 = "● 출처가 정확하고 빠른 미국 주식 뉴스"
    v2 = "● 주요 월가 리포트 · 거시 경제 · 세계 뉴스 속보"
    v1f = fit_font(draw, v1, W - 96, 33, "bold")
    v2f = fit_font(draw, v2, W - 96, 33, "bold")
    draw.text((cx(v1, v1f), 590), v1, font=v1f, fill=WHITE)
    draw.text((cx(v2, v2f), 646), v2, font=v2f, fill=WHITE)

    slo = '"Make Stock Great Again"'
    slof = get_font(28, "regular")
    draw.text((cx(slo, slof), 740), slo, font=slof, fill=(120, 120, 120))

    draw.rectangle([0, H - 6, W, H], fill=ORANGE)

    fname = f"slide{n_total:02d}_cta.jpg"
    bg.save(str(output_dir / fname), quality=95)
    print(f"✅ {fname}")


# ═══════════════════════════════════════════════════════════════════════════════
# 메인
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    ap = argparse.ArgumentParser(description="@stoock_dm 카드뉴스 생성기")
    ap.add_argument("--script",   required=True, help="scripts.txt 경로")
    ap.add_argument("--output",   required=True, help="결과 이미지 저장 폴더")
    ap.add_argument("--assets",   default=None,  help="배경 이미지 폴더 (기본: scripts.txt 와 같은 폴더)")
    ap.add_argument("--font-dir", default=None,  help="Noto Sans CJK 폰트 폴더 추가 탐색")
    args = ap.parse_args()

    if args.font_dir:
        add_font_dir(args.font_dir)

    script_path = Path(args.script).resolve()
    output_dir  = Path(args.output).resolve()
    assets_dir  = Path(args.assets).resolve() if args.assets else script_path.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"📖 파싱 중: {script_path}")
    data = parse_scripts(script_path)
    secs = data['sections']
    print(f"   제목  : {data['title']}")
    print(f"   섹션  : {len(secs)}개")
    print(f"   배경  : {assets_dir}")
    print(f"   출력  : {output_dir}")
    total = len(secs) + 1  # cover + sections

    print(f"\n🎨 생성 시작 (총 {total}장)\n")
    render_cover(data, assets_dir, output_dir)
    for i, sec in enumerate(secs, start=2):
        render_content_slide(sec, i, assets_dir, output_dir)

    print(f"\n📁 완료 → {output_dir}")
    for f in sorted(output_dir.glob("slide*.jpg")):
        print(f"   {f.name}  ({f.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
