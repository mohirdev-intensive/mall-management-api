## Now
Phase 4 (Build), Stage 1 (0.1.0) is done in code and docs: code in `src/backend` (Django API in Docker with PostgreSQL) and `src/frontend` (React, CORS for Netlify). Next: developer review, then tag `v0.1.0` (commits are made, not pushed), then Stage 2 (0.2.0). Deadline 2026-12-27.

## Open
- [ ] Review Stage 1 with the developer, then tag `v0.1.0` (5 commits on phase/4-build, not pushed)
- [ ] Stage 2 (0.2.0): data models and Django admin (STAGES.md)
- [ ] Map approach (OPEN_QUESTIONS #19): recommend react-zoom-pan-pinch, to decide before Stage 4
- [ ] Stakeholder: which admin languages are mandatory (#20)
- [ ] Stakeholder: sales/promo approval (#5), online payment in MVP (#6), data collection (#7), existing systems (#8), photo/drone material (#9), floor plans (#23), real hosting and cost (#21)
- [ ] Developer: fit Stage 5b (marketplace: cart, orders) into the 6-day plan. Bot is minimal, 2FA after 27 December. Stage 5b still needs a cut or an extended date (#12)

## Phases
- [ ] 4. Build: stage by stage, VERSION + CHANGELOG + git tag per stage (Stage 1 done in code, not yet tagged)
- [ ] 5. Ship: live URL, docs/DEPLOY.md with rollback steps
- [ ] 6. Reflect: PORTFOLIO.md, ai-log/PROGRESS.md

## Done
- [x] Fork the template (0.0.0)
- [x] 1. Brainstorm: docs/brainstorm/01, OPEN_QUESTIONS #1–#22, PRD v0.1 (branch phase/1-brainstorm)
- [x] 2. Research: docs/RESEARCH.md with sources, stack decided Django + aiogram (branch phase/2-research)
- [x] 3. Planning: ARCHITECTURE, STAGES rewritten for DRF + React + PostgreSQL (2026-12-21), decisions and open questions (branch phase/3-planning)
- [x] Stage 1 (0.1.0) code: src/backend/ (Docker), src/frontend/ (Netlify), health check, CORS (branch phase/4-build, 2026-12-21)
