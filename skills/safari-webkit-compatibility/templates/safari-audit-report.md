# Safari compatibility report

**Date:** YYYY-MM-DD  
**Site/build/commit:**  
**Owner:**  
**Reviewed target policy:** Safari __ stable; Safari __ legacy; 27.3 beta research only  
**Test artifacts:** screenshots / traces / logs links

## Executive status
- Outcome: PASS / PASS WITH KNOWN RISKS / FAIL / NOT FULLY VERIFIED
- Critical journeys covered:
- Environment caveats:
- Unresolved P0/P1:

## Finding ledger
| ID | Priority | Page/component | Safari version/device | Expected vs actual | Evidence/source | Confidence | Root cause | Patch/file | Verification |
|---|---|---|---|---|---|---|---|---|---|
| S-001 | P1 |  |  |  |  | CONFIRMED / LIKELY / RISK |  |  |  |

## Test run records
| Test flow | macOS Safari 27.2 real | iOS Safari 27.2 real | Older target | Playwright WebKit | Result/evidence |
|---|---|---|---|---|---|
| Main page / navigation | NOT RUN | NOT RUN | NOT RUN | NOT RUN | |
| Responsive / zoom / orientation | NOT RUN | NOT RUN | NOT RUN | NOT RUN | |
| Login / credentials | NOT RUN | NOT RUN | NOT RUN | NOT RUN | |
| Checkout / forms | NOT RUN | NOT RUN | NOT RUN | NOT RUN | |
| Keyboard / sticky / safe area | NOT RUN | NOT RUN | NOT RUN | NOT RUN | |
| Media / motion | NOT RUN | NOT RUN | NOT RUN | NOT RUN | |
| PWA / offline / storage (if used) | N/A | N/A | N/A | N/A | |
| VoiceOver / assistive tech | NOT RUN | NOT RUN | NOT RUN | N/A | |

**Allowed states:** PASS, FAIL, BLOCKED, NOT RUN, N/A. A test does not pass merely because the app built.

## Performance (instrument + environment)
| Metric | Before | After | Device/connection | Sample size | Caveat |
|---|---:|---:|---|---:|---|
| LCP p75 | | | | | |
| INP p75 | | | | | |
| CLS p75 | | | | | |
| JS total / heap / animation FPS | | | | | |

## Files changed and reasons

## Risks / residual defects / device access still needed

## Reproduction and verification commands

## Source / release-note links checked (with access date)

## Release decision
- Ship / Block / Ship with documented waiver
- Sign-off owner and date:
