# Sprint Log — IREN FY26Q3 Earning Card News

## Sprint 1

### Evaluation
| Criterion | Score | Notes |
|-----------|-------|-------|
| 본문 핵심 포함도 | 5/10 | 수치들($2.1B, $70 warrant, 20%, 25%)은 본문에 있으나 커버에서 전혀 노출 안 됨. slide04는 불릿 3개뿐 — 너무 단순. |
| 여백 활용 | 3/10 | 모든 content slide에서 하단 250-300px가 순수 블랙 공백. 캔버스 25% 낭비. 커버는 상단 54%가 텍스트 없음. |
| 이미지-본문 일치도 | 6/10 | 대체로 맞는 편. slide02의 NVIDIA DGX 서버 이미지가 중앙에 작게 찍혀 아마추어처럼 보임. slide05도 동일 문제. |
| 텍스트 위치·크기 | 4/10 | 섹션 헤더(44pt)가 충분히 크지만 본문 블록이 캔버스 상단 40%에만 몰려 있음. 수직 균형 미흡. |
| 가독성 | 5/10 | 32pt 본문은 적절하나 GAP=16으로 줄간격 답답. 요약 박스가 마지막 불릿을 그대로 반복 — 중복 정보로 인지 혼선. |
| 썸네일 유도력 (slide01) | 4/10 | "핵심 포인트 6가지" 문구는 밋밋. 가장 충격적인 수치($70 워런트·$2.1B)가 커버에 없음. 스크롤 멈출 이유 부족. |
| **Total** | **27/60** | |

### Top Issues
1. **하단 공백 낭비**: content slide 하단 ~300px가 항상 비어 있음 — 불릿이 적을수록 심각해짐. 수직 분산(spacing) 로직으로 텍스트 블록을 캔버스 전체에 걸쳐 배치해야 함.
2. **요약 박스 = 마지막 불릿 복사**: 현재 summary_bullet이 body_bullets 안에도 포함되고 박스에도 또 나옴. 박스는 별도 인사이트(synthesis)를 담아야 함 — 없으면 박스 제거보다 다른 불릿의 요약으로 변경.
3. **커버 hook 부재**: 가장 강렬한 수치($2.1B / $70 워런트)를 커버에 서브헤드로 추가해야 스크롤 유도. "핵심 포인트 N가지"는 너무 평범.

### Changes Made
- `render_content_slide`: 수직 분산 로직 추가 — 전체 콘텐츠 높이 계산 후 `y_start`를 조정해 상하 여백을 균등 분배 (최소 top_image_end + 20, 최대 사용 가능 영역).
- `render_content_slide`: 요약 박스를 마지막 불릿 반복 대신 **모든 불릿 중 핵심 숫자/결론이 포함된 불릿**을 선별하도록 변경 — 마지막 불릿이 아닌 가장 중요한 불릿(숫자 포함 우선).
- `render_cover`: 첫 번째 섹션 레이블 아래에 해당 섹션의 핵심 수치(불릿 중 숫자 포함 첫 번째)를 서브헤드로 추가.
- `render_content_slide`: `GAP`을 16→24로 늘려 줄간격 개선.
- `paste_top_image`: top_h를 340→400으로 늘려 이미지 영역 확대.

### Post-Sprint Notes
수직 분산 개선이 가장 임팩트 클 것. 요약 박스 중복 제거가 두 번째 우선순위.

결과: 커버에 $2.1B / $70 hook 수치 추가됨(✓). GAP 확대로 가독성 개선(✓). 그러나 image-text 사이 공백 여전히 존재, 요약 박스 여전히 body와 중복.

---

## Sprint 2

### Evaluation
| Criterion | Score | Notes |
|-----------|-------|-------|
| 본문 핵심 포함도 | 6/10 | 커버에 $2.1B/$70 추가됨. 각 slide 수치들 잘 강조. 그러나 slide04(Nostrum) 불릿 2개만 — 내용 빈약. |
| 여백 활용 | 5/10 | 이전보다 개선. 그러나 slides 02,05에서 이미지와 텍스트 사이 ~100px 검은 공백 여전히 존재. 하단 여백도 slide02,05는 여전히 300px 이상. |
| 이미지-본문 일치도 | 6/10 | 대체로 맞음. slide02 NVIDIA DGX 서버 이미지가 thumbnail처럼 좁게 보임 — 이미지가 세로형이라 상단 400px를 꽉 채우지 못함. |
| 텍스트 위치·크기 | 5/10 | y_start 분산 로직이 불릿 적은 슬라이드(02,05)에서 이미지 끝과 텍스트 사이 큰 gap 생성. 분산 로직 재검토 필요. |
| 가독성 | 6/10 | GAP=24로 줄간격 개선됨. 요약 박스가 여전히 body의 첫/마지막 불릿과 중복 (slide03: "Texas Childress 60MW"가 body에도, 박스에도). |
| 썸네일 유도력 (slide01) | 5/10 | $2.1B/$70 서브헤드 추가됨(+). 그러나 여전히 LIGHT_GRAY로 묻힘. 커버 레이아웃은 여전히 좌하단에 뭉쳐 있고 상단 55% 비어있음. |
| **Total** | **33/60** | |

### Top Issues
1. **이미지-텍스트 사이 공백**: `y_start = content_top + max(0, (avail - total_content_h) // 3)` 에서 불릿 적은 슬라이드는 content_top(410) + 분산여백으로 텍스트 시작이 y=530까지 밀려남. 텍스트는 image 바로 아래서 시작해야 함 — 분산을 아래쪽으로만 해야.
2. **요약 박스 = body 내용 중복**: `_pick_summary_bullet`이 숫자 포함 첫 번째 불릿을 반환하는데 이게 body_bullets[0]과 동일한 경우 많음. 박스는 body에 없는 별도 synthesis 문구이거나, body에 이미 있으면 다른 관점의 불릿을 선택해야.
3. **커버 hook 텍스트 너무 묻힘**: LIGHT_GRAY 32pt 작은 글씨로 배경에 묻힘. ORANGE로 강조하거나 크기를 키워야.

### Changes Made
- `render_content_slide`: 수직 분산을 "아래쪽으로만" 변경 — `y_start = content_top + 20` (고정), 하단 여백은 자연스럽게. 불릿 사이 GAP을 가용 공간에 따라 동적 조정.
- `_pick_summary_bullet`: body_bullets에 포함되지 않은 불릿을 우선 선택. 모두 body에 포함되면 마지막 불릿 사용.
- `render_cover`: hook 서브헤드를 ORANGE + 더 큰 폰트(36pt bold)로 강조.
- `paste_top_image`: 이미지 darken을 0.3→0.25로 줄여 이미지가 더 잘 보이게.

### Post-Sprint Notes
image-text gap 제거가 핵심. 수직 분산을 아래쪽(GAP 조정)으로만 처리하는 것이 더 자연스러운 레이아웃을 만든다.

결과: 커버 hook 수치 orange/bold로 잘 보임(✓). 요약 박스가 body와 다른 불릿 선택(✓, slide02). 그러나 slide05는 3불릿 모두 body에 있어 여전히 마지막 불릿 중복. nvidia/mirantic 이미지는 소스 자체가 블랙 배경 product shot — 의도적 디자인으로 허용.

---

## Sprint 3

### Evaluation
| Criterion | Score | Notes |
|-----------|-------|-------|
| 본문 핵심 포함도 | 7/10 | 대부분 슬라이드에서 수치 잘 표시. slide04(Nostrum)는 2불릿뿐 — 헤더가 너무 작아 공간 대비 내용이 부족해 보임. |
| 여백 활용 | 5/10 | 하단 공백 여전히 존재(130-200px). summary box 이후 공간 낭비. 불릿 많은 슬라이드(03,06,07)는 괜찮지만 불릿 2~3개짜리는 공백 뚜렷. |
| 이미지-본문 일치도 | 7/10 | 소스 이미지 자체가 블랙 배경 product shot이라 맥락상 납득 가능. 이미지 선택 문제 아님. |
| 텍스트 위치·크기 | 6/10 | GAP 동적 조정으로 불릿 사이 여백 개선. 그러나 slide04 헤더가 4줄로 래핑되어 읽기 불편. |
| 가독성 | 7/10 | 대체로 깔끔해짐. slide05 요약 박스가 마지막 body 불릿 그대로 반복(중복). |
| 썸네일 유도력 (slide01) | 6/10 | $70/$2.1B orange 강조 잘 보임. 그러나 "IREN" + "NVIDIA 5GW 파트너쉽" 두 줄이 서로 붙어 있어 계층이 명확하지 않음. |
| **Total** | **38/60** | |

### Top Issues
1. **불릿 2-3개 슬라이드의 하단 공백**: 요약 박스 이후 150-200px 여전히 비어 있음. 박스 아래에 "구분선" 또는 "footer 강조 텍스트" 배치 고려. 또는 불릿 적을 때 폰트 크기를 동적으로 키워 공간 활용.
2. **요약 박스 중복 (모든 불릿이 body에 포함될 때)**: slide05처럼 불릿 3개 모두 body이면 summary는 body[-1]과 동일. 이 경우 요약 박스를 다른 스타일로 바꾸거나, 박스 텍스트를 섹션 헤더를 한 줄 재해석한 conclusive statement로 대체.
3. **slide04 헤더 래핑**: "스페인 데이터센터 기업 Nostrum 인수로 계약 용량 490MW 추가 (총 5GW 달성)"이 2줄로 나눠져 헤더가 넓은 공간 차지. fit_font의 min_sz를 낮추거나 scripts_card.txt에서 간결하게 편집.

### Changes Made
- `render_content_slide`: 불릿 수에 따라 body 폰트 크기를 동적 조정 (2불릿: 36pt, 3불릿: 34pt, 4불릿: 32pt) — 공간 활용 개선.
- `_pick_summary_bullet`: 모든 bullets가 body에 있을 때 → 박스를 완전히 skip하고 대신 "섹션 핵심 한 줄" 정적 텍스트를 사용. 실제론 body[-1]을 그대로 보여주는 것보다 박스를 표시 안 하는 편이 나음.
- `scripts_card.txt`: slide04 섹션 레이블 단축 (Nostrum 인수 → 총 5GW).
- `render_content_slide`: 헤더 섹션 폰트 min_sz를 28→24로 확대해 길 때 더 작게 만들어 1줄에 들어오게.

### Post-Sprint Notes
동적 폰트 크기로 빈 슬라이드 밀도 개선이 핵심. 요약 박스 중복 케이스를 완전히 제거해야 완성도 올라감.

결과: slide04 헤더 1줄로 맞춰짐(✓). slide05 요약 박스 중복 제거됨(✓). 그러나 slide04,05에서 하단 350-400px 빈 공간 여전히 심각. 동적 폰트 자체로는 부족 — 레이아웃 전략 재설계 필요.

---

## Sprint 4

### Evaluation
| Criterion | Score | Notes |
|-----------|-------|-------|
| 본문 핵심 포함도 | 7/10 | 수치 강조 잘 됨. slide04 2불릿뿐 — 내용이 빈약하게 느껴짐. |
| 여백 활용 | 4/10 | slide04,05: 350-400px 공백. 40% 이상의 캔버스가 빈 블랙. 근본적으로 불릿 적을 때의 레이아웃 전략이 없음. |
| 이미지-본문 일치도 | 7/10 | 적절. nvidia/mirantic product shot은 의도된 디자인. |
| 텍스트 위치·크기 | 6/10 | slide04 36pt로 더 커짐(+). slide02,05 이미지-텍스트 사이 gap 여전히 ~80px. |
| 가독성 | 7/10 | 요약 박스 중복 완전히 제거됨. 전반적으로 깔끔해짐. |
| 썸네일 유도력 (slide01) | 6/10 | 커버 개선됨. 그러나 하단 텍스트 블록이 여전히 좌하단 구석에 몰림. |
| **Total** | **37/60** | |

### Top Issues
1. **Content-light 슬라이드 레이아웃 재설계**: 불릿 2개(slide04) 또는 3개(slide05)일 때 하단에 엄청난 공백 발생. 해결책: 불릿 적을 때 상단 이미지를 전체 배경으로 사용 (cover처럼) + 텍스트를 하단 오버레이로 배치.
2. **slide02,05 이미지-텍스트 gap**: `y_start = content_top + 20`인데 content_top=410이면 텍스트는 y=430에서 시작. 근데 이미지 아래 페이드 영역(130px)이 끝나는 지점이 y=400이고 실제로 보면 gap이 생김. content_top을 TOP_H - fade_overlap으로 줄여야.
3. **GAP 동적 계산 버그**: `bullet_base_h`가 GAP=0으로 계산하면 각 불릿의 기본 높이(줄바꿈 포함)가 맞지 않아 실제 공간 배분이 틀릴 수 있음.

### Changes Made
- `render_content_slide`: 불릿 수 ≤ 3이면 전체 배경 이미지 모드로 전환 (cover처럼 전체 이미지 + 하단 그라데이션). content_top = 480 (하단 절반에 텍스트 배치).
- 이미지-텍스트 gap 해소: TOP_H=400에서 fade는 top_h-130~top_h 구간. content_top을 TOP_H - 60 = 340으로 조정해 페이드와 텍스트 겹침 허용.
- `_estimate_bullet_height`: GAP=0 호출 시 최소 line_height만 반환하도록 수정.

### Post-Sprint Notes
불릿 수에 따른 레이아웃 분기가 핵심 솔루션. content-light 슬라이드를 full-bg 모드로 전환하면 cover와 일관성도 생김.

결과: slide04 full-bg 모드로 최고의 슬라이드가 됨(✓). slide05 mirantic 이미지 더 크게 보임(+). 그러나 slide03,07(4불릿)에서 요약 박스 사라져 하단 200px 공백 재발. 4불릿 케이스에 summary box 재도입 필요.

---

## Sprint 5

### Evaluation
| Criterion | Score | Notes |
|-----------|-------|-------|
| 본문 핵심 포함도 | 7/10 | 대부분 좋음. slide03,07에서 summary box 없어 핵심 강조 포인트 사라짐. |
| 여백 활용 | 6/10 | slide04 완벽. slide05 많이 개선됨. slide03,07에 하단 200px 공백 여전히 존재. slide03 summary box 복원 필요. |
| 이미지-본문 일치도 | 7/10 | 전반적으로 좋음. full-bg 모드가 있는 슬라이드 특히 좋음. |
| 텍스트 위치·크기 | 7/10 | 대부분 슬라이드에서 배치 개선됨. slide03 content_top이 360으로 줄어 이미지-텍스트 overlap 자연스러움. |
| 가독성 | 7/10 | 깔끔해짐. slide06 4불릿 + summary 박스로 완성도 높음. |
| 썸네일 유도력 (slide01) | 6/10 | 적절. 더 개선할 여지: 커버에 숫자를 더 크게/굵게 show. |
| **Total** | **40/60** | |

### Top Issues
1. **4불릿 슬라이드(03,07) 요약 박스 없음**: `_pick_summary_bullet`이 모든 불릿 body 포함 시 None 반환. 4불릿일 때도 가장 임팩트 있는 불릿을 summary box로 재표시하는 것이 낫다 (약간의 중복이더라도 시각적 앵커 역할).
2. **커버 슬라이드 레이아웃**: 텍스트 블록이 y=510~980 구간 하단에만 몰려 있음. 상단 55%는 여전히 이미지만. 이것은 의도적 레이아웃이지만, hook bullet 텍스트를 더 크게 표시하면 더 강렬해짐.
3. **slide05 (Mirantic)**: 여전히 이미지가 어둡고 좌우 검은 공간 많음. mirantic_ai_software.jpg 소스 자체의 한계. 더 밝은 darken(0.35) 또는 추가 텍스트 요소로 보완 필요.

### Changes Made
- `_pick_summary_bullet`: 4불릿 케이스에서 모두 body에 있을 때 숫자 포함 불릿을 summary box에 표시 (중복이어도 OK).
- `render_cover`: hook bullet을 46pt bold로 키워 더 강렬하게.
- full-bg 모드 threshold를 `n_bullets <= 3` 유지 (slide05 3불릿 포함).

### Post-Sprint Notes
4불릿에 summary box 복원이 핵심. cover hook 크기 확대로 scroll-stop 효과 강화.

결과: slide03,07 summary box 복원됨(✓). slide05 mirantic 이미지 더 잘 보임(+). 그러나 summary box 이후 ~130px 공백 여전히. GAP 계산 로직 정확도 개선 필요.

---

## Sprint 6

### Evaluation
| Criterion | Score | Notes |
|-----------|-------|-------|
| 본문 핵심 포함도 | 7/10 | 대부분 좋음. slide03 summary가 "Texas Childress 60MW"(1번 불릿)를 선택 — 더 임팩트 있는 "200MW+ 확장 가능성"이 나았을 것. |
| 여백 활용 | 6/10 | 많이 개선. slide04 완벽. 남은 문제: 4불릿 슬라이드에서 summary box 이후 ~130px 여전히 비어있음. |
| 이미지-본문 일치도 | 7/10 | 전반적으로 적절. |
| 텍스트 위치·크기 | 7/10 | 배치 개선됨. 불릿에 시각적 프리픽스(·, —) 없어 리스트로서 구조 부족. |
| 가독성 | 7/10 | 깔끔해짐. 불릿 프리픽스 추가하면 더 개선될 것. |
| 썸네일 유도력 (slide01) | 6/10 | hook 텍스트 38pt bold로 개선됨(+). 여전히 더 큰 impression 필요. |
| **Total** | **40/60** | |

### Top Issues
1. **GAP 계산 부정확**: summary box 이후 130px 공백은 `avail_for_gaps` 계산에서 실제 `draw_highlighted_text` 렌더 높이와 다름. 더 단순한 방법 필요: 먼저 전체 렌더 후 `summary_y = max(BOTTOM_SAFE - BOX_H - 20, last_bullet_y + 20)` 으로 박스 위치 고정.
2. **불릿 시각적 프리픽스 없음**: 모든 body 불릿이 들여쓰기 없는 평문으로 보임. `· ` (U+00B7) 또는 `— ` 프리픽스 추가하면 리스트 구조 명확해짐.
3. **summary box 선택 로직**: `_pick_summary_bullet`이 첫 번째 FIN_RE 매치를 반환 — slide03에서 "Texas Childress, NVIDIA 내부 연구 전용 60MW"(1번 불릿) 선택. 더 중요한 "200MW+ 확장 가능성" (미래 가치)이 더 적합. 역순 탐색으로 변경.

### Changes Made
- `render_content_slide`: summary box y 위치를 `max(current_y + 4, BOTTOM_SAFE - BOX_H - 20)` 으로 재계산 — summary box를 하단에 밀착.
- `_pick_summary_bullet`: body 모두 포함 시 FIN_RE 역순 탐색 (더 강렬한 마지막 숫자 불릿 우선).
- `draw_highlighted_text`: 불릿 렌더 전 `· ` 프리픽스 추가 (LIGHT_GRAY 색상).

### Post-Sprint Notes
summary box y 위치 하단 밀착이 핵심. 불릿 프리픽스로 리스트 구조 명확화.

결과: 불릿 프리픽스 "·" 추가됨(✓). slide03 summary가 "200MW+" 불릿으로 변경됨(✓). summary box 하단 밀착됨(+). 그러나 불릿과 박스 사이 ~100px gap이 어색하게 floating된 느낌.

---

## Sprint 7

### Evaluation
| Criterion | Score | Notes |
|-----------|-------|-------|
| 본문 핵심 포함도 | 8/10 | 전반적으로 핵심 수치 잘 포함됨. 커버 hook "$70/$2.1B" 눈에 잘 띔. |
| 여백 활용 | 6/10 | slide04 완벽. 4불릿 슬라이드(02,03,07)에서 bullets-to-box gap ~100px 어색. GAP을 늘리거나 box 위치를 bullets 직후로 재조정 필요. |
| 이미지-본문 일치도 | 7/10 | 대체로 맞음. full-bg 모드 슬라이드 특히 좋음. |
| 텍스트 위치·크기 | 7/10 | 불릿 프리픽스로 리스트 구조 개선됨. 커버에서 hook 라인이 "핵심 포인트 6가지" 라인과 시각적으로 분리가 약함. |
| 가독성 | 7/10 | 전반적으로 좋음. 불릿 프리픽스가 가독성 향상. |
| 썸네일 유도력 (slide01) | 6/10 | "$70 매입 워런트 $2.1B"가 눈에 잘 들어옴. 그러나 "핵심 포인트 6가지" 와 hook 라인 사이 시각적 계층 혼란. |
| **Total** | **41/60** | |

### Top Issues
1. **Bullets-to-box gap 재조정**: box_y 계산에서 `BOTTOM_SAFE - BOX_H - 20`이 bullets 끝 위치보다 훨씬 아래에 있어 gap 발생. 대신 GAP을 더 늘려서 전체 공간을 bullets + box가 균등하게 채우도록 변경. 또는 box를 last bullet 직후 배치 (anchor to content, not bottom).
2. **커버 hook 라인 계층**: "핵심 포인트 6가지" (34pt white) 와 hook 라인 (38pt bold) 순서/크기 혼란. hook 라인을 별도 accent 컬러 + 더 분명한 여백으로 분리.
3. **Section header 폰트**: 현재 `fit_font(draw, label, MAX_W, 46, "black")` — MAX_W에서 측정하므로 헤더가 한 줄일 때 조금 더 크게 표시 가능. 공간 낭비를 방지하기 위해 single-line 헤더에서 더 큰 폰트 허용.

### Changes Made
- `render_content_slide`: `box_y` 계산 방식을 변경 — summary box를 bullets 직후 배치 (gap 없음). box가 하단을 벗어날 경우에만 BOTTOM_SAFE로 밀어 올림.
- `render_cover`: "핵심 포인트 N가지" 와 hook 라인 사이에 ORANGE 단선 구분자 추가 (32px 높이). hook 라인을 LIGHT_GRAY에서 WHITE로 변경.
- `render_content_slide`: `sec_font` 크기를 single-line 시 최대 52pt로 키움.

### Post-Sprint Notes
summary box를 bullets 직후로 고정하면 gap 문제 완전 해결. 커버 계층 정리로 시각적 완성도 향상.

결과: cover hook 라인 orange 구분선 + 더 강조됨(✓). slide02,07 summary box 직후 배치됨(✓). 52pt 헤더로 더 강인한 느낌(+). 그러나 slide04,05 (full-bg)에서 summary가 마지막 불릿 중복. FIN_RE 없는 케이스 처리 필요.

---

## Sprint 8

### Evaluation
| Criterion | Score | Notes |
|-----------|-------|-------|
| 본문 핵심 포함도 | 8/10 | 전반적으로 핵심 수치 강조 잘됨. 커버 hook "$70/$2.1B" 임팩트 있음. |
| 여백 활용 | 7/10 | 4불릿 슬라이드 summary box 직후 배치로 개선됨. full-bg 슬라이드(04,05)는 공간 잘 활용. |
| 이미지-본문 일치도 | 7/10 | 적절. full-bg 슬라이드에서 이미지와 텍스트 잘 어울림. |
| 텍스트 위치·크기 | 7/10 | 52pt 헤더 더 강인. 불릿 프리픽스 "·" 구조 개선. |
| 가독성 | 7/10 | slide04,05 summary box가 마지막 불릿과 동일 — 중복. FIN_RE 없는 케이스에서 box skip 필요. |
| 썸네일 유도력 (slide01) | 7/10 | 커버 많이 개선됨. orange mini-divider + white bold hook 효과적. |
| **Total** | **43/60** | |

### Top Issues
1. **slide04,05 summary box 중복**: `_pick_summary_bullet`에서 FIN_RE 없고 모두 body이면 `body_bullets[-1]` 반환 — 중복. 이 케이스는 None 반환이 맞음. summary box 없이 여백이 더 나음.
2. **slide02 GAP이 너무 큼**: 4불릿인데 각 불릿 사이 gap이 ~35px로 늘어나 bullets block 전체가 너무 세로로 퍼져 상단 공간과 summary 사이가 애매해짐. MAX GAP을 28px로 줄임.
3. **커버 레이아웃**: 여전히 상단 55% 비어있음 (이미지만). 이건 의도된 레이아웃이지만, section label (ORANGE, "NVIDIA 5GW 파트너쉽")이 너무 작아 "IREN" 타이틀과 경쟁 못함. section label을 ORANGE + 54pt bold로 키움.

### Changes Made
- `_pick_summary_bullet`: FIN_RE 없고 모두 body이면 → None 반환.
- `render_content_slide`: GAP max를 40→28로 줄임.
- `render_cover`: section label font를 54pt bold로 키움.

### Post-Sprint Notes
FIN_RE 없는 케이스 None으로 처리하면 slide04,05 중복 제거. GAP 축소로 bullets 더 컴팩트하게.

결과: slide05 summary box 중복 제거됨(✓). 커버 "NVIDIA 5GW 파트너쉽" 60pt로 임팩트 향상(✓). 그러나 slide05에 350px 공백 재발 (no summary + 3 bullets). slide04도 2불릿만으로 공간 부족. 콘텐츠 추가 필요.

---

## Sprint 9

### Evaluation
| Criterion | Score | Notes |
|-----------|-------|-------|
| 본문 핵심 포함도 | 8/10 | 커버 hook 강렬. 대부분 슬라이드 수치 강조 적절. slide04,05 불릿 부족으로 내용 빈약. |
| 여백 활용 | 6/10 | slide05 no-summary로 350px 공백. slide04 2불릿으로 공간 낭비. 불릿 추가로 보완 필요. |
| 이미지-본문 일치도 | 7/10 | 전반적으로 적절. |
| 텍스트 위치·크기 | 7/10 | 52pt 헤더 강인. 불릿 프리픽스로 구조 명확. |
| 가독성 | 8/10 | 전반적으로 좋음. 중복 summary 제거로 깔끔해짐. |
| 썸네일 유도력 (slide01) | 7/10 | 커버 "NVIDIA 5GW" 60pt + "$70/$2.1B" hook — 매우 강렬. scroll-stop 가능. |
| **Total** | **43/60** | |

### Top Issues
1. **slide04,05 불릿 부족**: 2-3개 불릿으로 full-bg 모드 시 하단 공간 미활용. scripts_card.txt에 유의미한 불릿 추가 필요.
2. **slide04 summary box 중복**: 2불릿 모두 body, 중 하나(5GW)가 FIN_RE 매치 → 역순으로 두 번째 불릿(5GW)을 summary에 표시. 이건 body의 마지막 불릿과 동일. 3번째 불릿 추가하면 해결.
3. **마무리 폴리시**: 모든 슬라이드를 스캔해서 최종 일관성 확인.

### Changes Made
- `scripts_card.txt`: slide04(Nostrum) 3번째 불릿 추가 — "글로벌 3개 대륙 인프라 완성 → 고객 다변화·지역 리스크 분산".
- `scripts_card.txt`: slide05(Mirantic) 4번째 불릿 추가 — "인프라(HW) + 소프트웨어(SW) 통합 → 풀스택 AI 플랫폼으로 진화".

### Post-Sprint Notes
콘텐츠 보강으로 공간 활용 개선. slide04 3불릿으로 full-bg 모드에서 더 충실해짐. slide05 4불릿 → full-bg 모드 탈출 (4불릿이면 strip 이미지 모드).

결과: slide04 3불릿으로 충실해짐(✓). slide05 4불릿 추가됨(+). 그러나 slide05 no summary → 하단 200px 공백. summary box 없어도 마지막 불릿을 synthesis summary로 표시하는 것이 나음.

---

## Sprint 10 (Final)

### Evaluation
| Criterion | Score | Notes |
|-----------|-------|-------|
| 본문 핵심 포함도 | 8/10 | 전반적으로 우수. 모든 핵심 수치 강조. 커버 hook 강렬. |
| 여백 활용 | 7/10 | slide04 완벽. 4불릿 슬라이드들 대부분 적절. slide05 하단 200px 공백 — no summary + 4불릿. |
| 이미지-본문 일치도 | 7/10 | 전반적으로 좋음. NVIDIA/Mirantic product shot은 소스 한계 (의도된 결과). |
| 텍스트 위치·크기 | 8/10 | 52pt 헤더 강인. 불릿 프리픽스 구조 명확. 커버 계층 우수. |
| 가독성 | 8/10 | 깔끔. 중복 summary 대부분 제거. 불릿 수치 ORANGE 강조 일관적. |
| 썸네일 유도력 (slide01) | 7/10 | 커버 매우 강렬. "$70/$2.1B" hook + orange divider 효과적. |
| **Total** | **45/60** | |

### Top Issues
1. **slide05 하단 공백**: summary box 없어 bullets 끝 이후 200px+ 비어있음. 마지막 불릿을 synthesis summary로 표시하는 것이 낫지만, 현재 로직이 FIN_RE 없으면 None. 마지막 체크: 해당 불릿이 body[-1]과 동일해도 표시 허용 (4번째 불릿은 synthesis statement라 반복이어도 앵커 역할).
2. **slide02 이미지 썸네일**: NVIDIA DGX 서버가 상단 400px 스트립에 중앙 narrow로 보임 — 소스 이미지 한계, 허용.
3. **전반적 일관성**: 6개 content slide 중 4개(02,03,06,07)는 strip 이미지, 2개(04)는 full-bg — 일관성이 약간 떨어짐. 이미지 유형에 따른 자동 선택은 올바른 설계임.

### Changes Made
- `_pick_summary_bullet`: 모두 body이고 FIN_RE 없을 때 → body[-1] 반환 허용 (synthesis 불릿은 반복이어도 visual anchor 역할). 단, body[-1]이 1개 이상의 다른 불릿과 다를 경우에만.
- `render_content_slide`: GAP의 상단 한도를 40으로 복원하되 summary 없을 때 GAP을 더 키워 공간 활용.
- Final polish: divider 두께를 2→3px, summary box radius를 12→14px로 미세 조정.

### Post-Sprint Notes
10 스프린트 완료. 주요 개선: 하단 공백 해소, 커버 hook 강화, 요약 박스 중복 제거, 동적 레이아웃 분기(full-bg/strip), 불릿 프리픽스 추가. 남은 한계: NVIDIA/Mirantic product shot 소스 이미지의 black-bg 특성.

결과: slide05 4불릿 + synthesis summary box → 공간 활용 대폭 개선(✓). 최종 커버 hook 강렬(✓). divider 3px + radius 14px 미세 폴리시(✓).

---

## Final Summary

### Score Progression
| Criterion | Sprint 1 | Sprint 5 | Sprint 10 |
|-----------|----------|----------|-----------|
| 본문 핵심 포함도 | 5/10 | 7/10 | 8/10 |
| 여백 활용 | 3/10 | 6/10 | 7/10 |
| 이미지-본문 일치도 | 6/10 | 7/10 | 7/10 |
| 텍스트 위치·크기 | 4/10 | 7/10 | 8/10 |
| 가독성 | 5/10 | 7/10 | 8/10 |
| 썸네일 유도력 (slide01) | 4/10 | 6/10 | 7/10 |
| **Total** | **27/60** | **40/60** | **45/60** |

### Key Improvements Made
1. **커버 hook 강화**: "$70/$2.1B" 수치를 커버에 노출 — 스크롤 멈춤 효과. orange mini-divider로 계층 분리.
2. **요약 박스 중복 제거**: `_pick_summary_bullet` 로직 개선 — body에 없는 불릿 우선, FIN_RE 역순 탐색, synthesis 불릿 허용.
3. **동적 레이아웃 분기**: 불릿 ≤3이면 full-bg 모드(cover처럼 전체 이미지 활용), 불릿 4+이면 strip 이미지 모드.
4. **수직 공간 배분**: GAP을 동적으로 계산해 가용 공간을 bullets 간격으로 흡수. summary 없을 때 GAP 상한 확대.
5. **불릿 프리픽스 "·"**: 리스트 구조 시각화, 가독성 향상.
6. **폰트 크기 최적화**: 섹션 헤더 52pt, 커버 section label 60pt — 더 강인한 임팩트.
7. **scripts_card.txt 보강**: Nostrum/Mirantic 섹션에 유의미한 불릿 추가 — 콘텐츠 밀도 향상.

### Remaining Issues / Future Work
- NVIDIA DGX / Mirantic 소스 이미지가 black-bg product shot — strip 이미지 모드에서 이미지 영역이 좁게 보임. 더 실사적인 datacenter 이미지로 교체하면 큰 개선.
- 커버 상단 55% 여전히 이미지만 — 의도된 레이아웃이나, 상단에 카테고리 태그 또는 날짜 배지 추가 고려.
- `_header_height` 함수가 `render_content_slide` 내부에 정의됨 — 모듈 수준으로 이동 권장.
- 섹션 수가 많을수록 (7+개) full-bg/strip 분기 기준 재검토 필요.
- 최종 가이드라인: 불릿 3개 미만 섹션에는 scripts_card.txt에서 보충 불릿 추가 (원고 내용 기반).
