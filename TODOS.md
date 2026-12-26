## Now
Phase 5 (Ship). 0.21.1 is on main and prod; docker-compose.prod.yml and the Caddy steps are written, tested locally only.
Next: merge deploy/prod-compose, then first deploy by docs/DEPLOY.md (domain, server .env, Caddy, Netlify).

## Open
- [ ] Developer: make the AI demo video (HeyGen), under 50 MB, and upload it in /admin/
- [ ] Review nit: the reset confirm answer can tell whether a phone is registered (password similarity check)
- [ ] Review nit: a star rating cannot be removed while editing a comment
- [ ] Independent review of the 0.21.1 fixes (auth code) in a fresh session
- [ ] Developer: send the stakeholder the questions on languages, 22-December answers, shop count, channel address and demo on 27 December (#4, #15, #20, #28)
- [ ] Deploy: follow "Before the first deploy" in docs/DEPLOY.md
- [ ] Two shops on one floor must not share a zone_id
- [ ] Mark featured shops in /admin/ (the home page shows the first shops until then)
- [ ] Send one real mail to your own address and check that it arrives (SMTP is set in .env)
- [ ] Try the new-comment notice and the complaint button with a real bot
- [ ] Website: check every page in 4 languages with its loading and error states
- [ ] Website: unknown places rely on the `shop-` id prefix, against FRONTEND_BRIEF section 3 and 7; write the rule into chizma_talablari.md or drop the feature
- [ ] Demo data: shop contacts and photos; move the demo Instagram post to a shop
- [ ] Mall phone in /admin/ is saved without +998; floors 2, 4 and 5 have no demo shops
- [ ] Enrol your own admin account in 2FA and try /admin/ and /tenant/ in the browser
- [ ] Make a non-superuser mall admin and a tenant, try /admin/, /tenant/ and the bot with each; link Telegram on /tenant/telegram/
- [ ] Upload a real photo and video in /admin/ and check them on the API
- [ ] Production: reverse proxy serves media/ and accepts 60 MB uploads
- [ ] Try the new bot in Telegram: all 4 languages, catalog, cart, order
- [ ] Create the Telegram channel, make the bot its admin, set TELEGRAM_CHANNEL_ID
- [ ] Link a tenant and an admin on /tenant/telegram/ and /admin/telegram/, then try order notice, channel approval and contact
- [ ] Developer: click through the new website yourself (checked so far by an automated browser)
- [ ] Website: try Telegram verification and password reset with a real bot; check Instagram and video blocks with real data
- [ ] Replace demo data before the server: promotion banner shows a phone number, floor 2 name and description, duplicate category
- [ ] Telegram link button: test with the real bot token (not set yet)
- [ ] Mobile check of the whole site on a real phone (360 px)
- [ ] Stage 7: deploy to DigitalOcean and Netlify, then tag v1.0.0 (docs/DEPLOY.md not executed)
- [ ] Telegram channel posting
- [ ] Stakeholder: confirm that all 4 languages are mandatory for content (#20; developer decided 2026-12-22)
- [ ] Stakeholder: confirm in writing the answers of 2026-12-22 (#5–#9, #13, #20, #23); #24 answered: the mall does not hide promotions
- [ ] Floor plans: check against docs/chizma_talablari.md before import
- [ ] Developer: fit Stage 5b (marketplace: cart, orders) into the 6-day plan. Bot is minimal, 2FA after 27 December. Stage 5b still needs a cut or an extended date (#12)
- [ ] Next version (after the demo): product import/export for shops with django-import-export, each shop only its own products
- [ ] Next version (after the demo): shops add their own products through the Telegram bot
- [ ] CD: deploy automatically only after CI passes, added after the first manual deploy

## Phases
- [ ] 4. Build: stage by stage, VERSION + CHANGELOG + git tag per stage (Stage 1 tagged v0.1.0)
- [ ] 5. Ship: live URL, docs/DEPLOY.md with rollback steps
- [ ] 6. Reflect: PORTFOLIO.md, ai-log/PROGRESS.md

## Done
- [x] CI: GitHub Actions for backend tests, website build and docs check; first run green (0.21.1)
- [x] Independent review of feat/frontend (10 findings) and 8 fixes (0.21.1)
- [x] Website: featured shops, shop floor on the order page, Instagram player, photo and video rows (0.21.0)
- [x] New website in design D: all public and buyer pages, 4 languages (0.15.0)
- [x] Admin 2FA, Instagram cover and title, admin guide (0.14.0)
- [x] Demo floor maps and upload script; unpublished Instagram posts hidden (0.13.0)
- [x] Mall admin and tenant duties separated; mall photos and news (0.11.0)
- [x] Media volume, videos, product endpoint, commentaries (0.10.0)
- [x] Bot: order accept/cancel, mute, news, daily report, failure alerts (0.9.0)
- [x] Bot: tenant order notice, channel approval, contact, webhook mode (0.8.0)
- [x] Bot: 4 languages, menu, catalog, cart, checkout, orders (0.7.0)
- [x] Fork the template (0.0.0)
- [x] 1. Brainstorm: docs/brainstorm/01, OPEN_QUESTIONS #1–#22, PRD v0.1 (branch phase/1-brainstorm)
- [x] 2. Research: docs/RESEARCH.md with sources, stack decided Django + aiogram (branch phase/2-research)
- [x] 3. Planning: ARCHITECTURE, STAGES rewritten for DRF + React + PostgreSQL (2026-12-21), decisions and open questions (branch phase/3-planning)
- [x] Stage 1 (0.1.0): src/backend/ (Docker), src/frontend/ (Netlify), health check, CORS, tag v0.1.0 (branch phase/4-build, 2026-12-21)
- [x] Empty shop places: admin, `floors/` → `spaces` and the website map (0.16.0)
- [x] BACKEND_BRIEF part B, SMTP settings, map zone check, complaint button and comment notice (0.17.0)
- [x] Password reset through the Telegram bot, backend (0.18.0)
- [x] Bot: button to the website after a code (0.19.0)
- [x] Website: bot link on the login and reset pages, code form (0.20.0)
- [x] Stage 2: data models and Django admin (0.2.0)
- [x] Map approach chosen and built (react-zoom-pan-pinch)
