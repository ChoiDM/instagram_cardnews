# Stock DM Instagram 카드뉴스 Generator

미국 주식·증시 인스타그램 계정 **@stoock_dm** 의 카드뉴스(슬라이드 이미지)를 생성하는 워크플로우.
사용자가 원고(scripts.txt)를 주면, 팩트체크·맞춤법 검수를 거쳐 1080×1080 인스타그램 캐러셀 이미지를 만든다.

---

## 1. Account / Persona

- **Username**: `@stoock_dm` (오타 주의 — `@stock_dm` 아님)
- **Brand**: 스톡디엠 | 미국 주식 · 증시
- **Slogan**: "Make Stock Great Again"
- **Category**: 미국 주식, 트레이딩, 거시경제, 월가 리포트
- **Watchlist**: `IREN`, `CRCL`, `DELL`, `NBIS`, `LITE`
- **Tone**: professional · calm · Instagram article (선정적이지 않고, 분석가 톤)

---

## 2. Repo Structure

```
card/
├── CLAUDE.md
├── scripts/
│   └── generate_cardnews.py        # PIL 기반 슬라이드 생성기 (현재 IREN FY26Q3 전용)
└── assets/
    └── {ticker}/                    # 예: iren/
        └── {YYYYMMDD}_{topic}/      # 예: 20260512_FY26Q3_Earning/
            ├── scripts.txt          # 사용자 원고 (한국어, 섹션별 🔵🔴 마커)
            ├── *.webp / *.jpg / *.png   # 배경 이미지 소스
            └── slide{N}_{name}.jpg  # 생성된 결과물
```

신규 카드뉴스 작업은 항상 `assets/{ticker}/{YYYYMMDD}_{topic}/` 하위에 새 폴더를 만들어 진행한다.

---

## 3. Pipeline

1. **원고 수신**: 사용자가 `scripts.txt` 또는 메시지로 원고 제공.
2. **검수 (필수, 생성 전)**:
   - **팩트체크**: 수치·날짜·고유명사·계약 조건 등은 신뢰 가능한 출처로 교차 확인. 불확실하면 사용자에게 확인을 요청한다.
   - **맞춤법·비문 검사**: 한국어 맞춤법, 띄어쓰기, 어색한 문장(비문) 점검. 수정 제안은 diff 형태로 보여주고 확정 후 반영.
3. **구조 설계**: 원고를 슬라이드 단위로 쪼갠다 (아래 §5 참조).
4. **이미지 생성**: `scripts/generate_cardnews.py` 패턴을 따라 슬라이드별 함수를 작성/수정해 PIL로 렌더링.
5. **결과 저장**: `assets/{ticker}/{YYYYMMDD}_{topic}/slideN_*.jpg` 로 저장 (quality=95).

> **중요**: 검수(2) 없이 이미지(4) 단계로 건너뛰지 않는다. 카드뉴스는 한 번 게시되면 수정이 번거롭다.

---

## 4. Design System

### Canvas
- **크기**: 1080 × 1080 (Instagram square, 변수명 `W`, `H`)
- **여백(PAD)**: 좌우 48px 기본

### Color Palette
| 용도 | RGB | 변수 |
|---|---|---|
| 배경 (다크) | `(0,0,0)` | `BLACK` |
| 본문 흰색 | `(255,255,255)` | `WHITE` |
| 메인 강조 (수치·핵심) | `(255,107,53)` | `ORANGE` |
| 보조 강조 | `(255,165,0)` | `ORANGE2` |
| 보조 텍스트 | `(200,200,200)` | `LIGHT_GRAY` |
| 긍정 섹션 라벨 | `(60,140,220)` | `BLUE_ACCENT` |
| 리스크 섹션 라벨 | `(220,60,60)` | `RED_ACCENT` |

### Typography
- **Font family**: Noto Sans CJK (regular / bold / black 3종 weight)
- **사이즈 가이드**:
  - 표지 대제목: 82pt black
  - 섹션 헤드: 40–50pt black
  - 본문: 32–34pt regular/bold
  - 캡션·메타: 28–30pt regular
- **자동 축소**: 텍스트가 영역을 넘으면 `fit_font()` 로 단계적 축소 (`scripts/generate_cardnews.py:68`).
- **줄바꿈**: 단어 단위 자동 줄바꿈은 `draw_wrapped()`, 색상 혼합 한 줄은 `draw_inline_parts()` 사용.

### Visual Motifs
- 다크 배경 + 실사 이미지 + 오버레이 (45% darken) + 그라데이션 페이드
- 우하단 `@stoock_dm` 오렌지 배지 (`add_logo_badge`)
- 상단 컬러 라벨 바 (블루=긍정, 레드=리스크) (`add_top_label`)
- 강조 박스: 라운드 12px, 오렌지 outline 2px, 다크그레이 fill
- 섹션 구분선: `draw_divider` (오렌지 또는 레드)

---

## 5. Slide Structure (표준 패턴)

원고의 `🔵 / 🔴` 마커 = 슬라이드 한 장. 표지 포함 보통 5~9장.

| # | 역할 | 함수 예시 |
|---|---|---|
| 1 | **표지(Hook)**: 종목명 + 이벤트 + 핵심 메시지 + 부제 | `render_cover` |
| 2..N | **본문**: 상단 라벨(🔵/🔴) + 섹션 헤드 + 디바이더 + 본문 라인 + 요약 박스 | `render_content_slide` |

> CTA(팔로우 유도) 슬라이드는 제외. `render_cta()` 함수는 코드에 보존됨.

본문 슬라이드 공통 레이아웃:
1. 상단 배경 이미지 (높이 ~340px) + 페이드
2. 상단 라벨 바 (52px)
3. 섹션 헤드 (자동 크기)
4. 오렌지/레드 디바이더
5. 본문 항목들 (`draw_inline_parts` 로 일반 텍스트 + 오렌지 강조 혼합)
6. 하단 요약 박스 (오렌지 outline)
7. 우하단 `@stoock_dm` 배지

---

## 6. Code Conventions

- `scripts/generate_cardnews.py` 가 현재의 사실상 템플릿. 새 카드뉴스는 이 파일을 **참조해서 새 함수를 추가**하거나, 종목·날짜별로 복제(`generate_{ticker}_{topic}.py`)해 사용한다.
- **경로 주의**: 현재 스크립트 상단의 `ASSETS`/`OUTPUT` 은 `/home/ubuntu/...` (Ubuntu) 로 하드코딩되어 있다. 이 레포는 macOS 환경(`/Users/dongminchoi/Documents/card`) 이므로, 실행 전 경로를 환경에 맞게 수정해야 한다. 가능하면 상대경로 또는 인자화하는 방향으로 개선.
- **폰트 경로**도 마찬가지 (`/usr/share/fonts/opentype/noto`) — macOS 에는 별도 설치 필요. 폰트가 없으면 PIL 이 falling back 하지 않고 에러가 난다.
- **함수 단위 분리**: 슬라이드 1장 = 함수 1개. `if __name__ == "__main__":` 에 순서대로 호출.
- **저장**: `bg.save(path, quality=95)` 고정.

---

## 7. Editorial Guidelines

- **숫자 표기**: `$3.4B`, `60MW`, `5GW` 처럼 단위 붙여서. 천 단위는 콤마 없이 B/M/K 약어.
- **종목명**: 영문 티커 + 한글 음차 병기 (예: `IREN(아이렌)`).
- **이모지**: 섹션 라벨에서만 사용 (🔵 긍정 / 🔴 리스크 / 💬 루머 / 📌 요약). 본문 내 남용 금지.
- **출처 불명 정보**: "찌라시", "루머" 같은 경우 별도 그레이 박스로 시각적 구분 (예: `slide5_mirantic` 의 가십 박스).
- **개인 의견**: 원고에 1인칭("저는…")이 있어도 슬라이드 본문은 가급적 3인칭/사실 진술로 변환.

---

## 8. User

- **이름/이메일**: dm.choi@saige.ai
- **언어**: 한국어 (지시·검수·결과 보고 모두 한국어 우선)
