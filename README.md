# Scorestra

[![CI](https://github.com/sadpig70/Scorestra/actions/workflows/ci.yml/badge.svg)](https://github.com/sadpig70/Scorestra/actions/workflows/ci.yml)


> **다차원 요인을 가중 점수로 매기고, 등급 tier로 분류해, 분포·우선순위로 집계하는 결정론 평가-스코어링 플랫폼.**
> `score → classify → aggregate` — 하나의 커널, N개 도메인 스코어 팩.

Scorestra는 **하나의 결정론 assessment-scoring 커널 + N개 스코어 팩** 구조다. HELIX corpus의 여러
프로젝트(ForgeQuarantine·LoopKit·DetourDesk·FieldRoot·LazarettoStage)가 **같은 machine**을 도메인만
바꿔 반복 구현해 왔다: *배치 정규화 → 항목별 가중 다요인 점수 → 등급 tier/band 분류(+우선순위) →
분포 집계 리포트*. Scorestra는 그 machine을 커널로 한 번만 정의하고 각 도메인을 **스코어 팩**으로 얹는다.

## 계보 — HELIX Condense가 emit한 5번째 `-stra`

HELIX의 machine-aware 라우팅은 corpus 후보를 실코드 machine으로 판정한다. 위 5개 프로젝트는 처음엔
기존 4 플랫폼(Attestra 게이트·Clearstra price·Routestra route·Certstra certify)의 primitive로
**환원되지 않아 defer**됐다. 그러나 defer는 "버림"이 아니라 **아직 커널이 없는 novel machine 클러스터**의
신호였다 — 5개가 공유하는 스코어링 substrate(M15)는 4 커널 어디에도 없다:

- **Attestra M2** = discrete verdict(pass/fail) — 등급 점수→tier가 아님
- **Routestra M9** = score → **단일 선택**(best 하나) — classify-all + 분포 집계가 아님
- **Clearstra M6** = pricing(비용) · **Certstra** = certify verdict

`helix.py status`의 `next_action`이 이 클러스터에 대해 **CONDENSE**(새 플랫폼 emit)를 제안했고,
Scorestra는 그 레시피로 emit된 결과다 — Certstra(4번째)에 이은 **두 번째 Condense-emit 플랫폼**.

| 플랫폼 | 동사 | machine |
|---|---|---|
| [Attestra](https://github.com/sadpig70/Attestra) | attest | predicate 게이트 → verdict |
| [Clearstra](https://github.com/sadpig70/Clearstra) | clear | 청산/가격 |
| [Routestra](https://github.com/sadpig70/Routestra) | route | 자원 라우팅(score→select) |
| [Certstra](https://github.com/sadpig70/Certstra) | certify | 인증 verdict |
| **[Scorestra](https://github.com/sadpig70/Scorestra)** | **score** | **가중 스코어 → 등급 분류 → 분포 집계 (M15)** |

## 스코어링 machine (커널)

```
score(item, weights)      # 가중 다요인 점수 = clamp(Σ value·weight), [0,1]
classify(score, bands)    # 등급 band 분류 (임계값 내림차순)
assess(items, weights, bands, now)     # score->band 모드: 항목별 score+tier → 분포·ranking·top
classify_by_rules(item, rules)          # rule-ladder: 다변수 조건(all/any) 사다리 → tier
assess_rules(items, rules, now)         # rule-ladder 모드: 항목별 tier → 분포
```

팩은 **순수 도메인 데이터**만 기여한다: `weights`(요인→가중치) + `bands`(등급 임계값). 스코어링·집계
로직은 커널에 한 번만 산다(중복 금지). 요인 값의 *산출*(예: crypto 위험도 계산)은 결정론 경계 밖 메타층.

## 레퍼런스 팩

`pqc-exposure`(ForgeQuarantine PQC 노출: 6요인 → urgent/high/monitor/archive) · `loop-kit`(LoopKit 자동화 루프 노출: impact·autonomy·frequency → full_loop/pause_ready/noticeable/ambient) · `lazaretto-risk`(LazarettoStage 생물 방출 위험: trait·ecosystem·containment → critical/constrained/watched/permissive) · `detour-posture`(DetourDesk 공급망 promise: delay-vs-buffer AND reliability) · `field-posture`(FieldRoot plot: risk OR cloud-dependence). 각 팩은 `source_project`로 원본(github.com/sadpig70/*)을 추적하고, 소스 있으면 실행되는 parity 테스트를
동봉한다(`tests/test_*_parity.py`, CI에선 skip). 커널은 두 분류 모드를 지원한다: **단일-score→band**(가중 점수 → 등급) + **rule-ladder**(다변수 AND/OR — DetourDesk 2-변수 AND, FieldRoot 2-변수 OR). 후자는 전자의 일반화다.

## 결정론 경계

커널·팩 = 순수 stdlib, 시계·네트워크·AI 없음. 시간은 주입(`now`). `python cli.py determinism` → clean.

## 빠른 시작

```bash
python cli.py pack                              # 스코어 팩 레지스트리
python cli.py assess --pack pqc-exposure --now T  # 샘플 배치 → 항목별 tier + 분포
python cli.py determinism                        # 결정론 경계 검사
python -m unittest discover -s tests -q          # 테스트
```

## 라이선스

MIT License © 2026 sadpig70 (Jung Wook Yang)
