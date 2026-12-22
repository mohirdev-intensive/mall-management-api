## Now
Phase 4 (Build). Stage 1 (0.1.0) is done and tagged v0.1.0, pushed. Stage 2 (0.2.0) started on branch `feat/stage-2-users`: custom User with roles and two admin sites are committed; the 2-3 user decisions are recorded. Next: phone + password sign-up with Telegram/email verification, then Stage 2 models. Deadline 2026-12-27.

## Open
- [ ] Stage 2 (0.2.0): data models and Django admin (STAGES.md)
- [ ] Map approach (OPEN_QUESTIONS #19): recommend react-zoom-pan-pinch, to decide before Stage 4
- [ ] Stakeholder: confirm that all 4 languages are mandatory for content (#20; developer decided 2026-12-22)
- [ ] Stakeholder: sales/promo approval (#5), online payment in MVP (#6), data collection (#7), existing systems (#8), photo/drone material (#9), floor plans (#23), real hosting and cost (#21)
- [ ] Developer: fit Stage 5b (marketplace: cart, orders) into the 6-day plan. Bot is minimal, 2FA after 27 December. Stage 5b still needs a cut or an extended date (#12)

## Phases
- [ ] 4. Build: stage by stage, VERSION + CHANGELOG + git tag per stage (Stage 1 tagged v0.1.0)
- [ ] 5. Ship: live URL, docs/DEPLOY.md with rollback steps
- [ ] 6. Reflect: PORTFOLIO.md, ai-log/PROGRESS.md

## Done
- [x] Fork the template (0.0.0)
- [x] 1. Brainstorm: docs/brainstorm/01, OPEN_QUESTIONS #1–#22, PRD v0.1 (branch phase/1-brainstorm)
- [x] 2. Research: docs/RESEARCH.md with sources, stack decided Django + aiogram (branch phase/2-research)
- [x] 3. Planning: ARCHITECTURE, STAGES rewritten for DRF + React + PostgreSQL (2026-12-21), decisions and open questions (branch phase/3-planning)
- [x] Stage 1 (0.1.0): src/backend/ (Docker), src/frontend/ (Netlify), health check, CORS, tag v0.1.0 (branch phase/4-build, 2026-12-21)
