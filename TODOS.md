## Now
Phase 3 (Planning): open questions reviewed on 2026-12-21. Decided: stack DRF + React (TS) + PostgreSQL, admin in Django only, 2FA after 27 December, 3 site languages (uz, ru, en), 4 admin input languages, demo on the existing DigitalOcean server. Next: rewrite STAGES.md for the new stack, then start Stage 1 (0.1.0). Deadline 2026-12-27.

## Open
- [ ] Rewrite docs/STAGES.md for DRF + React (Stage 1 and 3-4 change), 2FA moved out
- [ ] Confirm the stage plan and the 7-day risk with the developer
- [ ] Stage 1 (0.1.0): Django project, PostgreSQL, `/health/`, i18n skeleton
- [ ] Map approach (OPEN_QUESTIONS #19), to discuss before Stage 4
- [ ] Stakeholder: which admin languages are mandatory (#20)
- [ ] Stakeholder: sales/promo approval (#5), online payment in MVP (#6), data collection (#7), existing systems (#8), photo/drone material (#9), real hosting and cost (#21)
- [ ] Developer: fit Stage 5b (marketplace: cart, orders) into the 6-day plan. Bot is minimal, 2FA stays in core. Stage 5b still needs a cut (#12)

## Phases
- [ ] 3. Planning: detailed PRD, docs/ARCHITECTURE.md, docs/STAGES.md, decisions, project README
- [ ] 4. Build: stage by stage, VERSION + CHANGELOG + git tag per stage
- [ ] 5. Ship: live URL, docs/DEPLOY.md with rollback steps
- [ ] 6. Reflect: PORTFOLIO.md, ai-log/PROGRESS.md

## Done
- [x] Fork the template (0.0.0)
- [x] 1. Brainstorm: docs/brainstorm/01, OPEN_QUESTIONS #1–#22, PRD v0.1 (branch phase/1-brainstorm)
- [x] 2. Research: docs/RESEARCH.md with sources, stack decided Django + aiogram (branch phase/2-research)
