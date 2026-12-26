# Decisions

Every decision someone could question later: a library, database, architecture,
hosting, data format, or an approach tried and rejected. Newest first.
Never edit an old entry: add a new one that supersedes it and say so.

<!--
## 2026-12-27 — The server runs `docker-compose.prod.yml` behind the shared Caddy
Why: The server already has one Caddy for all projects (umumiy-caddy.md), so the project publishes no port; only `web` joins the `proxy` network (`mall-web`), and Caddy serves `media/` from the volume with a CORS header for the Netlify site. A separate full file keeps the local `docker-compose.yml` unchanged. The bot stays on polling.
Rejected: an override file on top of `docker-compose.yml` (published ports are merged, not replaced, without `!reset`), an own Caddy in this project (ports 80/443 are taken), webhook for the first deploy (more to configure).
Revisit when: a shared parent domain is available (cookies on Safari) or the bot needs a webhook.

## 2026-12-27 — Production is a separate `prod` branch that takes pull requests from `main` only
Why: The developer asked that untested code cannot reach the server. GitHub rulesets cannot limit the source branch of a pull request, so a CI job fails for any source but this repository's `main`, and the ruleset makes that job and the tests required.
Rejected: deploying from `main` (every merge would be live), automatic deploy from CI (needs server secrets in GitHub; not set up).
Revisit when: deploy is automated.

## 2026-12-26 — CI with GitHub Actions now, CD later
Why: developer's decision. CI tests and builds on every push and needs no secrets; all its steps passed on a clean copy (263 tests, website lint and build, docs check).
Rejected: CD now (no manual deploy has been done yet, needs server access and secrets the day before the demo). Netlify does not wait for CI, so a red run does not stop a Netlify deploy.
Revisit when: the first manual deploy to DigitalOcean and Netlify has worked.

## 2026-12-26 — Product import/export and adding products through the bot go to the next version
Why: developer's decision. The demo is on 2026-12-27; today products are added one by one in /tenant/.
Rejected: building it before the demo (no time left); a multi-row admin form (slow for a large catalog).
Revisit when: the demo is over and the next version is planned.

## 2026-12-26 — A bot password reset keeps a verified e-mail but un-verifies it
Why: The independent review found that the reset deleted the e-mail of a real customer who had verified by e-mail only. Keeping it verified would let someone who opened an account on another person's phone take it back by e-mail. So the address stays, stops working for reset until it is confirmed again, and old confirmation links die (the token now includes the password hash). A never-verified address is still removed. Remaining risk: the real owner confirms an address that is not theirs; the website warns about it.
Rejected: deleting it (loses the customer's address, and the profile cannot add one), keeping it verified (account takeover).
Revisit when: the profile lets a user add or change the e-mail.

## 2026-12-26 — Hand over a working demo on 27 December; no code change for the pending questions
Why: The developer approved these recommendations on 2026-12-26. Deploy and the real-phone test are not done yet, so the remaining day goes to review, demo data and deploy. The channel post stays in uz-lat + ru (already how the code works). Language requirements stay as they are: 4 languages for mall, floor, category, shop name and promotion; uz-lat + ru for item and news. This differs from the OPEN_QUESTIONS #20 answer ("4 languages for the demo") and is left as is to avoid a migration and retest.
Rejected: making all models require 4 languages (or making them optional) before the demo, a 4-language channel post, measuring KPIs now (analytics is deferred, #16).
Revisit when: the stakeholder answers (#4, #20, #28, and whether a demo is accepted instead of the full MVP, #15) or after the demo.

## YYYY-MM-DD — <the decision, one line>
Why: <the reason, with the number or evidence that settled it>
Rejected: <alternatives and why not>
Revisit when: <the condition that would change it>
-->

## 2026-12-26 — Password reset through the bot, by the shared contact
Why: a customer without a linked Telegram or verified e-mail could not get back in. Telegram vouches for the number in a person's own contact, so the code reaches only the phone's owner. Customers only; old sessions end. If the phone was never verified, the registration e-mail is removed, so whoever typed someone else's number keeps no way in.
Accepted risk: a number that moved to a new owner opens the old account. A legitimate e-mail of a never-verified phone is lost and cannot be added again yet.
Rejected: SMS (costs money, needs a provider); reset by an administrator only.
Revisit when: the profile can change the e-mail, or SMS is added.

## 2026-12-26 — Complaint from the bot is a reply to a question; map zone check only warns
Why: a complaint needs a reason, so the button asks and the tenant replies (the same pattern as the contact message); no new table or state. The zone check warns, as docs/chizma_talablari.md asked: a map is often uploaded before the zone ids are filled in. SMTP uses Django's own settings, so no new library.
Rejected: a button that complains without a reason (the superuser cannot judge it); refusing the map upload (blocks the normal order of work).
Revisit when: comments are so many that one message each is noise (then a daily digest).

## 2026-12-26 — "Published shop" for empty places means published and active
Why: a shop with `is_active=False` is hidden on the site (the rent ended), so its zone is empty. The same rule as in `shops/`. The API also filters taken zones, because a shop can be published after the place was marked.
Rejected: checking `status` only (a closed shop would block its own zone for ever); deleting the Space row when a shop is published (loses data the admin entered).
Revisit when: the mall wants to announce who comes next to a place that is still taken.

## 2026-12-25 — Admin 2FA with django-otp TOTP, self-enrolment at first login
Why: the developer asked for the quickest second factor; django-otp 1.8.1 gives the device model, code check, replay protection and back-off on wrong codes. It works without Telegram or email. Own 2FA page instead of OTPAdminSite, which needs devices created beforehand.
Accepted risk: until a new account enrols, the password alone is enough to enrol, so staff sign in right after getting an account. TOTP secrets are stored unencrypted in the database (django-otp default). No backup codes: the superuser resets a lost device.
Rejected: codes through the Telegram bot (needs a linked account and a running bot); a hand-written TOTP (more code to review).
Revisit when: a real deployment has many staff, or the client asks for backup codes.

## 2026-12-25 — docs/ADMIN_GUIDE.md added as a new top-level doc
Why: the developer asked for an admin manual with one table per role (overrides the "no new top-level docs" rule).
Rejected: a section in README (too long for staff to use).
Revisit when: the guide moves into the admin panel itself.

## 2026-12-25 — Demo floor maps are generated by a script; "3D" is an isometric vector view
Why: Five floors share the same stairs, lifts, toilets and mother's room, so one script (scripts/make_floor_maps.py) keeps them aligned and redrawable. Floor contents 4 (electronics, shoes, beauty, sport, books) and 5 (food court, cinema, services) are ASSUMPTIONS: the developer asked to make them up. These are demo visitor maps, not the customer's drawings (OPEN_QUESTIONS #23 stays as is) and not construction or fire-safety documents.
Rejected: Drawing each SVG by hand (they would drift apart). A real 3D model (Blender, Three.js): much more work, and the site map is 2D.
Revisit when: The customer sends real floor plans.

## 2026-12-25 — Staff link their own Telegram; the mall admin cannot set anyone's Telegram id
Why: With the field in the admin form, a mall admin could put their own id on a tenant and get the shop's order notices and bot buttons. 2FA would not stop that, because the bot trusts the id. The code typed back into the same session proves that the browser and the Telegram account belong to one person.
Rejected: Keeping /id plus manual entry. Linking on Start alone (a sent link could bind the wrong account).
Still open: an admin who resets a tenant's password can log in as them and link; 2FA (not built) closes this if the admin cannot reset it.
Revisit when: 2FA is built, or tenants cannot get through the linking page on their own.

## 2026-12-25 — The mall admin works for the mall only; shops are run by their tenants. Supersedes the channel approval by an admin (2026-12-22) and admin moderation of shop commentaries (2026-12-25)
Why: The developer decided it and accepted the plan. Each role now has an explicit permission list (before, admin meant everything). The admin only opens a shop, places it, assigns the tenant and ends the rent. Tenants send their own promotions to the channel and get their own daily report. A tenant cannot hide a commentary, only reply and complain; the superuser hides. Pinning is removed: the home page is the mall's, promotions show newest first. Failure alerts to admins carry only a count.
Rejected: Letting tenants hide commentaries (negative ones would vanish). Removing admin pages from the site (the superuser still needs them).
Revisit when: The mall wants to moderate shop content, or a second technical person needs superuser access.
Known limits: The admin creates tenant accounts, so they could reset a tenant's password or set its Telegram id. A tenant who deletes an item also deletes its commentaries.

## 2026-12-25 — Videos and commentaries are two tables with three nullable foreign keys; one commentary model with an optional rating
Why: The developer accepted the proposals on 2026-12-25. One field cannot hold several videos. A check constraint makes exactly one of mall, shop or item set, so the database stays correct without generic relations. Stars for shops and items need a finished order, to limit fake ratings. Changing the text removes the shop's reply, because it answered other words. A hidden commentary cannot be edited or deleted by its author, so hiding cannot be undone by reposting a rating.
Rejected: Separate Review and Commentary models (double API and moderation). GenericForeignKey (no database checks). Complaint button and bot notice for new commentaries (left for later).
Revisit when: Spam appears, or videos grow beyond what one server disk holds (then object storage).

## 2026-12-25 — Instagram videos get an uploaded cover and title; the site never autoplays them
Why: The API returns only the link and the kind, so the design cannot show calm video cards. The developer asked for a backend brief (docs/BACKEND_BRIEF.md) and will build it in a separate session.
Rejected: Instagram embeds (third-party scripts, slower page, no control over the look).
Revisit when: The mall wants covers taken from Instagram automatically (needs the Instagram API).

## 2026-12-25 — Commit messages are written in Uzbek from now on; overrides AGENTS.md section 0
Why: The developer asked on 2026-12-25. The Conventional Commit prefix (feat, fix, docs) stays in English. Already pushed commits were not rewritten (that needs a force push).
Rejected: Rewriting the pushed history.
Revisit when: The repository is shown to readers who do not know Uzbek.

## 2026-12-25 — Daily report at 09:00 for the previous day; only order status messages can be muted
Why: A report sent in the evening would miss later orders. Codes and admin answers are needed to finish an action the person started, so they cannot be muted. Both are assumptions the developer may change.
Rejected: A report at 21:00; muting every message.
Revisit when: The mall admins want another hour, or buyers ask to mute more.

## 2026-12-25 — Contact, approval and webhook are built before 27 December; supersedes the "after 27 December" priority of contact (2026-12-22)
Why: The developer asked for them on 2026-12-25. Staff are recognised by the Telegram id a mall admin saves in /admin/ (they send /id to the bot), and the role is checked again on every press or reply. The approval button carries a hash of the post text. Channel posts go through the Notification table, so they are retried like other messages. The webhook needs a secret of 32+ characters and refuses requests without it.
Rejected: Linking staff through the website flow (there is no frontend yet). Posting to the channel directly from the bot handler (no retry, no record).
Revisit when: Staff get a self-service linking screen, or two bot processes are needed.

## 2026-12-25 — Bot screens are plain data built by sync functions; handlers only send them
Why: Screens can be tested with the database and no Telegram (18 new bot tests). Each cart and order function takes the Telegram id of the person pressing, so a forged button cannot reach another account. The confirmation button carries a hash of the cart, so a changed price or quantity is shown again before ordering.
Rejected: Logic inside aiogram handlers (hard to test). Keeping the cart in bot memory (the database cart is shared with the website). The rate limit is in memory because there is one polling process.
Revisit when: The bot moves to webhook with more than one process (the rate limit then needs Redis).

## 2026-12-22 — Orders and cart keep item and shop ids; names are shown in the user's chosen language
Why: The developer decided: the order stores the id, and names appear in the language the user picked, everywhere (cart, orders, shop pages). So a name is read by id in the current language, not copied in one language at checkout. The price is still copied at checkout (a price change must not change an old order).
Rejected: Copying the name in one language at checkout (the current code: orders show only the Uzbek Latin name, that is the gap we fix). Copying all 4 names into each order (more data, the same history problem is solved by the price copy).
Risk accepted: If a shop or item is renamed, old orders show the new name. If an item is deleted, the order needs a fallback text (not decided yet, see OPEN #25).
Revisit when: The stakeholder asks for an invoice (a document that must show the name as it was at purchase).

## 2026-12-22 — Promotions go to the mall Telegram channel only after a mall admin approves them in the bot; the site is not affected
Why: The developer decided (2026-12-22). The shop owner publishes; the site shows it at once (2026-12-22 rule). The bot sends the mall admins a request with Approve and Reject buttons. Approve posts it to the channel (the bot is an admin of the channel). Reject keeps it off the channel and on the site. This is the only place where the mall admin decides, and it is limited to the channel.
Changed from the earlier entry "the mall does not interfere": the mall now approves channel posts. The site still is not approved by the mall.
Rejected: Automatic posting without approval (the mall wants a check on the channel). Approval that also hides the promotion on the site (conflicts with the site rule).
Revisit when: The mall wants to approve on the site too, or the channel gets many posts a day.

## 2026-12-22 — Shopper contact goes through the bot to the mall admin (OPEN #27, variant A)
Why: The developer chose A (2026-12-22). The shopper writes in the bot, the message goes to the mall admins' chat, and the admin's reply goes back to the shopper. Shoppers reach the mall without leaving Telegram. Only linked shoppers can write (the phone is verified), which limits spam and fake accounts. The shopper's Telegram ID is shown to admins only inside this chat.
Rules: a rate limit per shopper (for example 5 messages per 10 minutes); the bot tells the shopper when the admin replies; messages are stored in the database with a timestamp (history, not deleted).
Rejected: Only contact details (B) and a form (C), not chosen by the developer. Shoppers writing to the admin's personal account (no record, no rate limit).
Priority: after 27 December (see the bot features entry).
Revisit when: The mall admin cannot answer in time, or the volume of messages needs more than one admin.

## 2026-12-22 — Bot features by role (developer approval)
Why: The developer approved the proposals (2026-12-22). Shoppers browse the catalog in the bot (category and floor buttons, /search), view and edit the cart in the bot, and buy on the site. They see order status and can turn notifications on or off. Mall admins approve channel posts, post news to the channel, get a daily report and failure alerts. Tenants get a notice for each new order, can accept or cancel it from the bot (only their own shop's orders, checked on the server), and see the channel result of their promotion. The contact option for shoppers is not decided yet (OPEN #27).
Rejected: Checkout in the bot (the site handles purchases). Search with free text only (buttons are easier on a phone).
Priority for 27 December: must-have first (verification, order status, tenant order notice, channel approval, channel post), then shopper catalog buttons, cart view, /orders and notification switch, then contact, daily report and channel news.
Revisit when: The stakeholder answers OPEN #27, or the 27 December scope changes.

## 2026-12-24 — Confirmation codes, frontend in a separate session, full scope by 27 December
Why: Developer's decisions. The website (React, separate session and worktree) registers the user with a password; the bot only gives the code that proves the Telegram owner is the person in the browser. Codes are asked at registration, password reset and website checkout, not on every cart edit or password login. Orders can also be placed in the bot (no code). Email verification stays. The bot will speak 4 languages. Server work (webhook, deploy) comes later; the developer wants the whole scope by 27 December. Implementation: only an HMAC of the code is stored, 5 minutes, 5 tries, 60 s between sends; codes are sent through Celery but not written to the Notification table.
Rejected: Registration inside the bot (password would stay in the chat). A code on every cart change. Storing plain codes.
Revisit when: Scope does not fit: the AI warned that 3 days is very tight; cut from the "later" list first.

## 2026-12-24 — OpenAPI with drf-spectacular 0.30.0; descriptions live in core/api_schema.py
Why: The developer asked for it and for the docs to stay current. The schema comes from the code, supports Django 5.2, and tests fail on a missing description, a stale docs/openapi.yaml, or answer keys that differ from the schema. Swagger UI files come from the sidecar package, not a CDN. Docs pages are staff only when DEBUG is off. This supersedes "drf-spectacular after the sprint" in the entry below.
Rejected: Decorators inside each view (makes the views long). Hand-written YAML (drifts).
Revisit when: api_docs.py and the schema repeat too much: then build API.md and the Postman collection from the schema.

## 2026-12-24 — docs/API.md and the Postman collection are generated from a live local run
Why: The developer asked for professional API documentation in Uzbek (this adds a new doc file, an override of AGENTS.md §6). Examples taken from real answers cannot drift from the code silently, and the same run checks 53 cases.
Rejected: Writing the examples by hand (they go stale). drf-spectacular/OpenAPI (a new dependency; worth it after the sprint).
Revisit when: The API gets an OpenAPI schema.

## 2026-12-23 — Bot message delivery: the Notification table is the source of truth, with retries and a sweeper
Why: The developer approved the proposal (2026-12-23). A stopped worker only delays messages, but a message can be lost if Redis is down when it is queued, Telegram returns an error, or Redis loses data. So: containers restart automatically (restart: unless-stopped); the Notification row is written as pending in the same transaction as the event and only its ID goes to Redis; 3 retries with growing delay, then failed; a Celery beat task every 1-2 minutes queues old pending rows again (beat runs inside the single worker); the row is locked and its status checked before sending; failed rows are visible in /admin/. A rare duplicate message is accepted as better than a lost one.
Rejected: Sending only through Redis with no database row (message lost if Redis fails). A separate beat container (not needed with one worker).
Revisit when: More than one worker runs: beat must then move to its own service, or tasks are scheduled twice.

## 2026-12-23 — Celery 5.7.0 and Redis 8.12 (alpine); the worker uses the backend image
Why: These were the current releases on PyPI and Docker Hub on 2026-12-23. The redis client is 8.2.1 (Celery's kombu accepts below 9). The worker runs the same image as web, so the code cannot differ; it skips the entrypoint so only web runs migrations. The queue accepts JSON only (pickle can run code) and is saved to disk (appendonly), so jobs survive a restart. No result store: nothing reads job results.
Rejected: A separate worker image (two images to keep equal). A Redis result backend (unused data). Publishing port 6379 (see the earlier Redis decision).
Revisit when: A task needs a result in the web request, or scheduled jobs are needed (then add Celery beat).

## 2026-12-22 — Bot messages go through a Celery queue with Redis; Redis is not exposed to the internet
Why: The developer chose option C (Celery + Redis) for sending bot messages (2026-12-22). Redis listens only inside the Docker network (no published port), with a password from .env. A public Redis port is a common way for servers to be taken over (scanners find open Redis within hours), so no port is opened on the DigitalOcean server. A local Redis (Docker) is used on the developer's machine. Locally and on the server the queues are separate databases, so they do not mix.
Rejected: Publishing the Redis port on the server (open to the internet). Django calling Telegram directly on each event (slow requests, lost messages on error). Polling the Notification table without a broker (option A) — the developer chose C.
Revisit when: The number of messages grows beyond one worker's capacity, or Redis must be reached from outside (then use an SSH tunnel or a private network, not a public port).

## 2026-12-22 — Implemented: UUID4 keys, JWT for the API, order names in 4 languages; migrations regenerated
Why: The developer confirmed the three changes (2026-12-22). Implementation: UUIDModel base for every table and User.id; simplejwt 5.5.1 (current on PyPI, supports Django 5.2) with rotation and blacklist; the refresh cookie is path-limited to /api/v1/auth/ and needs the X-Requested-With header (blocks forged cross-site calls); OrderItem.name_uz_lat/uz_cyr/ru/en with migration 0002. The initial migrations were rewritten because the project has no deployment yet; the dev database was recreated.
Rejected: Keeping the session login for the API (cross-site cookie plus CSRF tokens, more moving parts). Keeping integer IDs with a separate public ID (two keys for one row).
Revisit when: Migrations must be kept for a deployed database: then new migrations only, no rewrite.

## 2026-12-22 — HTTPS through Caddy; domain exists, local first, then the server
Why: The developer chose Caddy (2026-12-22). Caddy gets and renews the TLS certificate by itself, so there is less to set up than with Nginx. No domain exists yet, so the stack runs locally with docker compose first. Moving to the DigitalOcean server happens after a domain is bought.
Rejected: Nginx with manual certificates (more steps, more to get wrong). A raw IP address for the demo (secure cookies and the JWT refresh cookie need HTTPS).
Revisit when: The domain is bought (then the server move is planned), or the demo must run without a domain.
Update 2026-12-22: the developer confirmed a domain exists. Local first, then the server, as decided above.

## 2026-12-22 — Product messages: 4 languages, uz-lat and ru required, uz-cyr and en optional (OPEN #26)
Why: The developer decided (2026-12-22). The same rule as the item names (2026-12-22). If an optional language is empty, the uz-lat text is shown.
Rejected: All 4 required (more work for the shop owner, not asked for). Only uz-lat (ignores the language rule).
Revisit when: The stakeholder changes the required languages (OPEN #20).

## 2026-12-22 — Confirmed: JWT for the API (access token in memory, refresh token in an httpOnly cookie with rotation); Django admin sites keep sessions; all model IDs are UUID4
Why: The developer chose both (2026-12-22). JWT suits the React site on another domain (no cross-site cookie needed for the API). UUID4 IDs hide the number of users and orders from URLs and are safer across the bot and the site.
Confirmed 2026-12-22 (developer: "JWT A, admin sessiyada qoladi, UUID4 ha"). Consequences: (1) The current session login (phone + password, CSRF header) is replaced by JWT for the API. The Django admin sites (/admin/, /tenant/) keep Django sessions, because the admin does not use JWT. So there are two login systems. (2) Every primary key and foreign key changes from integer to UUID4. The dev database is recreated (no real data exists yet).
Rejected: Keeping integer IDs (sequential IDs reveal order counts and are guessable). Keeping sessions for the API (works, but the React site is cross-origin, which is why CORS credentials and CSRF were needed).
Revisit when: The API needs logout from all devices, or tokens are needed outside the browser.

## 2026-12-22 — Promotions are published at once by the shop owner; the mall admin does not hide them (OPEN #24)
Why: The stakeholder (via the developer, 2026-12-22): the shop owner sets the promotion, and it appears on the site at once. The mall does not interfere. So the approval step and the mall admin's hide button are not built. The shop owner can take its own promotion down.
Rejected: Mall admin hiding promotions (proposed earlier as a safety measure, dropped by the stakeholder's decision). Approval queue before publishing.
Revisit when: A wrong or misleading promotion causes a complaint that the shop owner does not fix.

## 2026-12-22 — Roles are User.role only (customer, tenant, admin); the "content manager" role is removed
Why: The code uses one role field and two admin sites. A content-manager role would need Django groups and a third set of permissions, with no user asking for it. The developer confirmed the roles table (ARCHITECTURE 4) on 2026-12-22.
Rejected: Django groups for roles (a second permission system to keep in sync). A content manager role for the mall (the mall admin does this work).
Revisit when: The mall has staff who should edit content but not manage users.

## 2026-12-22 — OrderItem copies the name in all 4 languages at checkout (supersedes the name part of the entry "Orders and cart keep item and shop ids")
Why: The developer chose option B (2026-12-22). A deleted item (item = NULL) must still show its name in the buyer's language, and order history must not change when a name is edited later. So the order line stores name_uz_lat, name_uz_cyr, name_ru and name_en at checkout. The language is picked when the order is shown. Price and price type are copied too (as before).
Rejected: Option A, item FK only with a "deleted item" text (loses the name in history). Keeping one copied name in uz-lat (current code, wrong for the language rule).
Changed from the earlier entry: "a renamed item shows the new name in old orders" is no longer true. Old orders keep the names of checkout time.
Revisit when: The stakeholder asks for a document that must show the item name from a different time, or the number of languages changes.

## 2026-12-22 — Each shop in a mall settles its own sales; promotions are entered and approved by the shop owner
Why: The stakeholder (via the developer, 2026-12-22): every shop in the mall keeps its own accounts, so the cart already makes one order per shop. Promotions are entered by the shop owner, who approves them (OPEN #5). The mall admin may hide a promotion (ASSUMPTION, OPEN #24).
Rejected: One order for the whole cart (mixes the accounts of several shops). Mall-level approval of all promotions (adds a role and a step the stakeholder did not ask for).
Revisit when: The stakeholder answers OPEN #24.
Update 2026-12-22: superseded for the mall admin's role, see the entry "Promotions are published at once by the shop owner; the mall admin does not hide them".

## 2026-12-22 — Demo stakeholder answers: no online payment, phone and email only, floor plans uploaded by admin
Why: Stakeholder answers relayed by the developer on 2026-12-22 (OPEN #6, #7, #8, #9, #13, #20, #23): no online payment in the MVP; personal data limited to phone and email (verification only); no integration with existing systems; promo video is a demo substitute from a found video, uploaded in the admin; data goes live at once (admin approval code supported but not used now); demo languages all required, optional later in the code; floor plans uploaded in the admin after a check (docs/chizma_talablari.md).
Rejected: Online payment in MVP (large legal and technical work, budget). Collecting Telegram ID as personal data (not needed for the MVP).
Revisit when: The stakeholder confirms these in writing, or the MVP is released.

## 2026-12-22 — 2FA with an authenticator app (TOTP) for the mall admin and the tenant console; not for customers
Why: The developer decided (OPEN #22). TOTP needs no paid SMS provider and works offline. It protects the admin panel, where prices, promotions and floor maps are changed. Customers do not get 2FA, so login stays simple (phone + password, OPEN #7). Estimated work: about 1 day, with tests and a short admin guide.
Rejected: SMS 2FA (paid provider, per-message cost, more setup). 2FA for every customer (extra friction for the buyers, not asked for).
Update 2026-12-22 (same day): the developer extended it to the tenant console (/tenant/). So TOTP covers both admin sites: /admin/ (mall) and /tenant/ (tenants). Customers are still excluded.
Revisit when: The stakeholder asks for 2FA for customers.

## 2026-12-22 — The React site logs in with a session cookie and a CSRF header (cross-origin, credentials on)
Why: The API and the React site are on different domains (Netlify and DigitalOcean). Login is a server session, so the browser must send the session cookie across origins: CORS_ALLOW_CREDENTIALS=True and SameSite=None (already set for production). Every changing call sends the token from /auth/csrf/ in the X-CSRFToken header. Django rotates the token at login, so the frontend fetches a new one after a 403 and tries once more.
Rejected: Token in localStorage with Authorization header (the session and CSRF protection already exist in Django; a second token system adds risk). Same-domain hosting for the API and site (no domain bought yet, OPEN #21).
Revisit when: The API and site share one domain (cookies can then be SameSite=Lax), or a mobile app needs a login (then tokens may be better).

## 2026-12-22 — Tenant cabinet stays on the Django admin (/tenant/); no separate React cabinet in Stage 5
Why: The Stage 5 plan asked for a React cabinet with DRF. The 2026-12-22 decision (ARCHITECTURE 3, "only Django admin") and the developer's choice of two admin sites already give tenants a safe console with row-level limits (tested). Building a second, React cabinet in the same five days would duplicate the same permissions twice. This is a deviation from STAGES.md, recorded here.
Rejected: A React cabinet with DRF write endpoints for items, promotions and shops (duplicate permission code, more risk before 27 December).
Revisit when: Tenants need a mobile-first editing screen, or the cabinet must work without Django admin.

## 2026-12-22 — Developer override: finish the whole plan by 2026-12-27 (scope not cut)
Why: The developer chose to finish every stage in STAGES.md by 27 December, against the advice to demo a smaller scope (option B). This overrides the recommendation in the 2026-12-22 deadline discussion. AGENTS.md: the developer's instruction wins; recorded here.
Rejected: Cutting scope to a demo (option B), which the developer had recommended against us.
Risks accepted: Stages 5, 5b and 6 may be thin. Items that need outside input cannot be finished alone: the Telegram bot token (created by the developer in BotFather), an email provider, the DigitalOcean server access, the floor SVG files (OPEN #23), and the stakeholder content (OPEN #5, #20).
Rule for this sprint: each stage is tested before the next one starts. What is not done is listed in TODOS.md, not hidden.
Revisit when: A stage is more than one day late, or an outside input is missing on 26 December.

## 2026-12-22 — Stage 2 confirmations: Item languages, Floor descriptions, sellable quantity
Why: The developer confirmed the ASSUMPTIONS of the 2026-12-22 Stage 2 entry, with one change. Item: uz-lat and ru are required, uz-cyr and en optional. Floor: description is required in all 4 languages. Item gets sellable_quantity: the count of items the shop admin has approved as ready to sell. It is not the warehouse stock, because some goods are in stock but not ready for sale.
Rules: sellable_quantity empty = no count set. A count of 0 must mark the item unavailable (is_available=False). A promotion's items must belong to the promotion's own shop (checked in the admin form).
Rejected: Syncing sellable_quantity with a warehouse system (no such system in the MVP).
Revisit when: The stakeholder defines how stock and sellable counts relate (OPEN #8 existing systems).

## 2026-12-22 — Stage 2 data model: 6 catalog models plus photos, Instagram posts and Notification; shop tenants via ManyToMany
Why: The developer approved the model list model by model on 2026-12-22. Shop has many photos and a tenant may own several shops, so Shop.owner (ForeignKey) becomes Shop.tenants (ManyToMany). Prices are whole sums (integer) to avoid rounding errors. Shop and Promotion use soft delete (is_active) because later orders need their history. Floor is hidden until its map is ready (is_published).
Rejected: Single owner ForeignKey on Shop (one tenant per shop only). Float prices (rounding). Hard delete of shops (breaks order history later). Cron job to hide expired promotions (queryset filter is simpler and cannot be forgotten).
ASSUMPTION (to confirm): Item names: uz-lat and ru required, uz-cyr and en optional. Floor description optional. Shop and Promotion status default to published (approval mode immediate, decisions 2026-12-20).
Revisit when: The stakeholder answers OPEN #20 or #5, or an order flow needs Item stock counts.

## 2026-12-22 — Confirmed by the developer: "verified" means phone verified by the bot OR email verified
Why: The developer confirmed the ASSUMPTION in the 2026-12-22 entry above. Cart and purchase open after either verification. This confirms that entry; it does not replace it.
Rejected: Requiring both phone and email (more friction, the developer chose either one).
Revisit when: The stakeholder asks for both channels to be required.

## 2026-12-22 — Telegram bot scope: option A (registration, contact, order and promo messages); catalog and purchase on the website; news through a channel
Why: The developer approved the proposal. The bot is strong at personal messages and phone verification, and weak at large screens (catalog, map, cart). A Telegram channel reaches everyone, while the bot can only write to users who pressed /start.
Rejected: Full bot with Mini App catalog and cart (much more work, separate skills, not needed for the 27 December demo). Bot only for verification (drops the developer's "universal bot" requirement).
Revisit when: The Mini App is wanted for a second release, or the bot's broadcast limits block the promotions flow.

## 2026-12-22 — Customers without Telegram verify with email; the phone stays required
Why: The developer decided it. Telegram is not on every phone, so email is the second way to verify an account. ASSUMPTION: "verified" means phone verified by the bot OR email verified. Purchase and cart need one of them (developer to confirm).
Rules: Email is verified with a link or code. Password reset goes to Telegram first, then to a verified email. The phone number is still required at sign-up and used for contact.
Rejected: Telegram-only verification (excludes people without Telegram). SMS (not researched yet, costs money).
Revisit when: The developer confirms or changes the ASSUMPTION above.

## 2026-12-22 — Cart and purchase only for verified customers; cart stored in the database
Why: The developer decided it (3-masala). Only a customer with a verified phone can add to cart or buy. Guest carts are not kept, which keeps one rule for everyone and avoids merging a guest cart at login.
Rejected: Session-based guest cart with merge at login (extra code, no benefit for the developer's rules).
Revisit when: Guests must be allowed to buy without sign-up.

## 2026-12-22 — Customer sign-up: phone + password required, email optional; phone verified by Telegram bot
Why: The developer decided it. Phone is the main contact channel for customers, so it is the login identifier. Telegram is free and the bot is already in the plan (Stage 6). Password reset goes to Telegram first, to email only when the email is verified.
Rules: (1) Phone and password are required; email is optional and must be verified before it is used. (2) Login uses phone + password (custom auth backend). (3) Unverified customers can browse the site, read news and use the map, but cannot add to cart or buy. (4) Password reset: Telegram first, email if verified; before the bot exists, only admin reset.
Consequence: Buying needs phone verification, so the Telegram bot's contact step must exist before customers can buy. This affects the order of Stage 5 and Stage 6 (to be decided).
Rejected: SMS OTP now (needs an SMS provider and paid messages; not researched yet). Email-only sign-up (the developer wants phone contact).
Revisit when: The bot's contact step is delayed, or SMS is added as a second verification channel.

## 2026-12-22 — Custom user model core.User with a role field; two separate admin sites
Why: Stage 2 needs customers, tenants and mall admins in one login system. AUTH_USER_MODEL can only be changed before the first users migration, so it is set now (the dev database had no users and was reset). Roles: customer (self-registered), tenant and admin (set only in the admin). Two admin sites make a tenant unable to reach models that are not registered on the tenant site (safe by default).
Rejected: Standard User with a Profile model (two tables, harder phone login). One admin site with permission checks everywhere (one missed get_queryset would leak another shop's data).
Revisit when: login by phone is built (decision #2), or the tenant cabinet moves to the API in Stage 5 (the tenant site may then be replaced).

## 2026-12-22 — All language content and the site UI use 4 languages, all mandatory: uz-lat, uz-cyr, ru, en. Fields are stored per language (name_uz_lat, name_uz_cyr, name_ru, name_en). Supersedes the 2026-12-21 site-language entry (uz, ru, en) and the 2026-12-20 3-language entry
Why: The developer decided this (OPEN_QUESTIONS #20, answered by the developer on 2026-12-22). Translating one language into another changes the meaning, so every value is entered by its owner in all 4 languages. Search runs on the stored text of all 4 fields. Stakeholder confirmation of "all mandatory" is still open (OPEN #20), so the choice is an ASSUMPTION until then.
Rejected: 3 mandatory languages (the developer chose 4). A separate translation table now: it is the next version (see Revisit). Machine translation: it changes the meaning. Generic names such as name_uz, name_eng: the codes must show the script (lotin or kirill) so that they are not confused.
Revisit when: (1) The stakeholder asks for fewer mandatory languages (OPEN #20). (2) Admins find 4-fold entry too slow: then the copy-from-one-language helper in the admin form is the first fix. (3) The number of languages grows beyond 4: then move to a translation table (django-parler style, planned for the next version).

## 2026-12-21 — Git workflow: one `main` branch; work goes through feature branches and pull requests; each deploy watches only its own folder
Why: The developer chose option 1 (2026-12-21). One history keeps version tags, VERSION, CHANGELOG and docs in one place (the project has one version for the whole app). The two deploy targets are separated by folder, not by branch: Netlify skips a build when `src/frontend` did not change (`ignore` in src/frontend/netlify.toml), and the DigitalOcean deploy will use the same rule (`src/backend`) once its deploy mechanism exists (Stage 1.0.0). Stage 1 was merged into `main` by PR #1 with a merge commit, so tag v0.1.0 (965fb03) is in main's history.
Rejected: Two long-lived branches `main_backend` and `main_frontend`: shared files (VERSION, CHANGELOG, docs, docker-compose.yml, .env.example) would need to live in both and drift apart; a change that touches API and frontend needs two merges in the right order. Two repositories: more setup for a 6-day project. Squash merges: they would drop the release tag's commit from main's history, so use merge commits for releases.
Revisit when: The team grows and needs separate review rules per app, or a deploy target cannot filter by folder.

## 2026-12-21 — Frontend and backend run on separate hosts: React on Netlify, Django API on DigitalOcean. CORS allows only the listed frontend origins. Supersedes the Vite proxy / one-domain entry below
Why: The developer's hosting is fixed: the frontend on Netlify, the backend on the DigitalOcean server. The browser calls the API from another origin, so the API must send CORS headers for the Netlify origin. Development uses the same setup (Vite on localhost:5173 calls localhost:8000), so dev and production behave the same. Implemented with django-cors-headers 4.9.0; origins come from `DJANGO_CORS_ALLOWED_ORIGINS`. An empty list blocks all cross-origin calls. Checked: the listed origin gets `Access-Control-Allow-Origin`, another origin gets none (test in core/tests/test_health.py and curl).
Rejected: One domain with nginx serving React and /api (the earlier plan, ASSUMPTION): does not match the chosen hosting. Vite proxy in development: it hides the cross-origin setup, so such bugs would appear only after deploy.
Revisit when: The API and the site share one domain (then CORS can be dropped), or session login fails across the two sites (Stage 5 auth: cookie SameSite/Secure settings or token auth).

## 2026-12-21 — The backend runs in Docker in development and production (docker-compose.yml: PostgreSQL 18 + the Django web image, served by gunicorn)
Why: One command (`docker compose up --build`) starts the same stack for everyone, and the same Python 3.12 image and gunicorn server run locally and on DigitalOcean. The database runs from a versioned image with a named volume. Secrets stay out of the image: `.dockerignore` excludes `**/.env`, and `find /app -name ".env*"` in the built image finds 0 files. The container runs as the non-root user `app`.
Rejected: Running Django directly on the host only (works, but differences between machines show up late). PostgreSQL in Docker with runserver on the host: possible, but then dev and production run different servers. Podman: not used; the DigitalOcean server runs Docker.
Revisit when: Docker cannot run on the DigitalOcean server (check at Stage 1.0.0), or image rebuilds slow the daily work too much.

## 2026-12-21 — Project layout: backend in src/backend/, frontend in src/frontend/, Docker and deploy files at the repo root (developer's request)
Why: The developer asked for `src/` so that one repository holds two separately deployed apps (Netlify and DigitalOcean) with clear folders. The Docker build context is the repo root, because settings.py reads `VERSION` from the repo root (in the image: /app/VERSION).
Rejected: Keeping `backend/` and `frontend/` at the root (the developer asked for src/). Two repositories: more setup work for a 6-day project.
Revisit when: A second repository is needed (for example a separate bot repository or a team split).

## 2026-12-21 — Backend uses Django 5.2 LTS (not 6.1, the newest release)
Why: Stage 1 needs a stable base for 6 days of work and for the portfolio. Django 5.2 is an LTS release (long security support). Django 6.1.4 was the newest on PyPI on 2026-12-21, and newer non-LTS releases change more often. Checked with `pip index versions django`. Works with Python 3.12 (ARCHITECTURE section 2 says 3.12+; the system Python 3.14 was not used for the venv).
Rejected: Django 6.1 (newest, non-LTS, more frequent changes). Django 6.0 (non-LTS).
Revisit when: The next LTS line is needed, or a package we need does not support 5.2.

## 2026-12-21 — Development: Vite proxies /api to Django; production: one domain (nginx) serves both, so no CORS setup
Why: The browser sees one origin in development (port 5173 proxies /api to port 8000), so Django needs no CORS settings. In production, nginx serves the React build and forwards /api to Django on the same domain (STAGES Stage 7, ASSUMPTION).
Rejected: django-cors-headers with two separate origins: more settings to get right, and one more package to learn in 6 days.
Revisit when: The API is used by another domain (for example a separate mobile app), then CORS is added.

## 2026-12-21 — Stack changed: backend Django REST Framework, frontend React (TypeScript), database PostgreSQL. The site is no longer Django templates. Supersedes the 2026-12-20 stack entry
Why: The developer decided this. The API is separated from the frontend, and the React frontend suits the interactive map, the site design and the mobile use. The Django admin panel is enough for the admin (mobile-friendly), so no React admin is built.
Rejected: Django templates for the site (the previous decision, now replaced). Next.js (rejected on 2026-12-20).
Revisit when: The 27-December schedule cannot hold the React and DRF work (Stage 1-4 are at risk). Then the scope or date is discussed with the stakeholder, not the stack changed silently.
Consequence: React and DRF are new to the developer. The API and the auth between React and Django need a stage of their own.

## 2026-12-21 — 2FA moves to the next stage (after 27 December). Supersedes the 2026-12-21 2FA entry below
Why: The developer decided this, and asked not to reconsider it. The admin uses the Django admin panel, and the 27-December core is already large with the React frontend.
Rejected: 2FA in the core (the earlier decision). Its risk to the date is now removed.
Revisit when: The stakeholder requires 2FA before launch (OPEN #22 stays as a note), or the next stage starts.

## 2026-12-21 — The marketplace is not cut: cart, orders and order status in the tenant cabinet all stay in the 27-December MVP. Supersedes the cut option in the bot entry below
Why: The developer said the marketplace must be in the MVP (OPEN #12). Only the bot is made minimal. Order status in the cabinet is part of Stage 5b and is not moved out. The developer will send a file describing how the bot and the map work, which will be the basis for the next stage plan.
Rejected: Cutting order status from the cabinet (the first option considered), because the developer wants the full marketplace.
Revisit when: Stage 5b is not done by 2026-12-26. Then the date is discussed with the stakeholder (OPEN #15), not the scope cut silently.

## 2026-12-21 — The Telegram bot is minimal for 27 December (search, shop card, contacts, language choice); 2FA stays in the core. Supersedes the bot scope of the 2026-12-19 entry
Why: The developer decided this to free time for the marketplace (Stage 5b, OPEN #12) inside the 6 remaining days. 2FA is a TZ §7 security requirement, so it stays. The minimal bot is: /start, language choice (uz, ru, en), shop search by text, shop card with address and contact button. Promotions and marketplace features are not in the bot for now. This scope is an ASSUMPTION for the developer to confirm.
Rejected: Dropping 2FA to save time (it is a TZ security requirement). Dropping the marketplace (the developer decided it is MVP).
Revisit when: Stage 5b cannot finish by 2026-12-26; then the marketplace cut list is agreed with the stakeholder.

## 2026-12-21 — Marketplace MVP: products, cart and orders; each shop runs its own sales. Delivery and payment come later, but the design must allow them without rework. Settles the open functions of the entry below
Why: The developer decided (OPEN_QUESTIONS #12). Marketplace is one shared platform (like Uzum Market): each shop has its own storefront and manages its own sales. MVP needs products, cart and orders. Delivery and payment (Click/Payme, OPEN #6) are a later stage. The developer asked that the MVP data model does not need rewriting when they are added (ARCHITECTURE.md section 3.1: Order per shop, status field, provider hooks).
Rejected: A single shared order for all shops (a cart with mixed shops produces one Order per shop instead). Building payment now (#6 is not confirmed by the stakeholder, and the date is 6 days away).
Revisit when: The stakeholder answers #6, or the marketplace stage does not fit the 27-December plan (STAGES.md needs a re-split; the cut list is agreed with the stakeholder).

## 2026-12-21 — The marketplace (tenant sales) is part of the MVP; the exact functions (cart, payment, delivery, order) are not yet decided
Why: The developer decided this (OPEN_QUESTIONS #12). This reverses the 2026-12-20 assumption that marketplace is not in the MVP. It is the largest scope item, and 6 days are left. Online payment is open with the stakeholder (#6), so the payment part depends on that answer.
Rejected: Keeping only a link from the portal to the tenant. This was the previous assumption, now replaced by the developer's decision.
Revisit when: The functions are listed (cart and order only, or payment too). If the scope does not fit 27 December, the cut list is agreed with the stakeholder. STAGES.md needs a marketplace stage before this is built.

## 2026-12-21 — 2FA is included in the 2026-12-27 core (supersedes "2FA later" in the 2026-12-20 authentication entry)
Why: The developer decided this (OPEN_QUESTIONS #22). TZ §7 requires 2FA for the admin, and the developer wants it in the core. This adds a second login step to Stage 5 (tenant login) and the admin login. The risk to 27 December is noted in STAGES.md.
Rejected: Adding 2FA after 27 December. It is a security requirement in the TZ, and the developer chose to include it now.
Revisit when: The 2FA work (TOTP or similar) does not finish by 2026-12-26, then it is moved out and this is recorded.

## 2026-12-21 — Site languages are uz, ru and en; admin input languages are 4 (uz Latin, uz Cyrillic, ru, en). Supersedes the 3-language mandatory entry of 2026-12-20
Why: The developer decided this (OPEN_QUESTIONS #11 and #18). English was added for foreign guests. Which admin languages are mandatory, and whether English entry is mandatory, is still open (OPEN_QUESTIONS #20).
Rejected: Only 3 languages (uz, ru and one more). The developer chose the 4-language set.
Revisit when: The stakeholder answers #20 (which languages are mandatory). Search and admin forms may need changes.

## 2026-12-21 — The 27-December demo runs on the developer's existing DigitalOcean server; the real (live) hosting is decided later with the stakeholder
Why: The developer already runs small projects on a DigitalOcean server with Docker and Linux (OPEN_QUESTIONS #21). A demo there is the fastest way to test deployment before the date. Where to host the real product, and at what cost, is for the stakeholder talk.
Rejected: Choosing a new PaaS now. The price and the free-tier limits are not checked yet, and the developer already has a working server.
Revisit when: The stakeholder talk decides the live hosting, or the demo server cannot run Django and PostgreSQL.

## 2026-12-19 — By 2026-12-27 the core must be finished well (site, map, shop search, tenant cabinet). Analytics and other features come later; supersedes the scope entry below
Why: The stakeholder answered #16: analytics and other features are added later, and the core must be finished fully by the date. The Telegram bot and admin panel are not named as core, so their status is open (OPEN_QUESTIONS #17). The date stays 2026-12-27.
Rejected: Keeping the full MVP (bot, admin panel, analytics) for the date. It conflicts with the 8 days left and with the stakeholder's wish for a polished core.
Revisit when: The stakeholder answers #17, or the core is not done by the date.

## 2026-12-19 — Tenant data appears on the site immediately for now; the code must support both modes (immediate publish and admin approval)
Why: The developer decided (answering OPEN_QUESTIONS #13): this question will be settled with the stakeholder later. Until then, data is published immediately, which is the simpler path for the 27-December core. The developer also asked that the code handle both modes, so switching later is a config change, not a rewrite.
Rejected: Building only the approval flow now. It adds admin work that may not be needed, and the stakeholder has not decided yet.
Revisit when: The stakeholder answers #13. Then we choose the mode and set the config value, and update this entry.

## 2026-12-19 — The 2026-12-27 core includes a simple Telegram bot (search and contacts) and a simple admin panel (data entry only); analytics is later. Supersedes the core-only entry above for the bot and admin parts
Why: The stakeholder answered #17 with "A": the bot and the admin panel are part of the core, in a simple version. Analytics and other features are later (#16). Work for the date: site, map, shop search, tenant cabinet, simple bot, simple admin. The volume is large for 8 days; this is a risk we must report.
Rejected: Full bot features and a full admin panel (approval flows, roles, audit log) by the date. They are not part of the simple version.
Revisit when: The stakeholder moves the date, or we cannot finish the simple versions by the date (then the cut list is discussed with the stakeholder).

## 2026-12-20 — Authentication: Django built-in auth with groups for roles (no third-party auth package, 2FA later)
Why: Django's auth, groups and permissions cover the roles in ARCHITECTURE section 4 (content manager, tenant). This is the least code for 27 December. 2FA is required by the TZ (section 7) but is not in the 27-December core (OPEN_QUESTIONS #22).
Rejected: django-allauth and other auth packages: more setup and more to learn in 7 days, and the core needs only passwords. 2FA now: adds a second login flow before the core works.
Revisit when: The stakeholder requires 2FA for launch (#22), or social login is requested.

## 2026-12-20 — Stage plan: seven stages from 2026-12-20 to 2026-12-27 (version 0.1.0 to 1.0.0), accepted as a risk
Why: The 27-December core (site, map, search, tenant cabinet, simple bot, simple admin) must fit in 7 days. STAGES.md splits it into stages of 0.5 to 1.5 days. The plan is tight: if stage 0.5.0 slips, the bot (0.6.0) is cut to a minimal version, agreed with the stakeholder.
Rejected: A longer plan. The date is fixed by the stakeholder (OPEN_QUESTIONS #15). Dropping the map or the cabinet: they are in the core.
Revisit when: Any stage misses its definition of done by more than one day.

## 2026-12-20 — Stack: Python + Django (site and admin), aiogram (Telegram bot), PostgreSQL. Supersedes the Next.js + Payload + grammY choice in docs/RESEARCH.md section 5
Why: The developer knows Django and wants one language for the site, the admin and the bot. Django has a ready admin panel (fits the simple admin in the 27-December core, OPEN_QUESTIONS #17). aiogram is an asyncio Telegram framework in Python (https://www.libhunt.com/compare-aiogram-vs-python-telegram-bot, not verified in detail). PostgreSQL is kept: it is the usual choice for Django and the TZ suggests it.
Rejected: Next.js + Payload CMS. Strong option, but the developer does not know it, and 8 days is too short to learn it. grammY (Node.js) for the bot, because the stack would not be JavaScript.
Revisit when: The developer finds Django slows the 27-December work, or the hosting cannot run Python (check in phase 5).

## 2026-12-20 — Search data is entered by the admin in 3 languages (mandatory); no transliteration library is needed for search
Why: The developer decided this. Each shop, product and service has a field per language, so search runs on the stored text. This removes the need for a lotin-kirill-type converter, which was the open point in RESEARCH.md section 2.3.
Rejected: Automatic transliteration at search time (lotin-kirill or alifbo). It is less accurate for names and loanwords, and it adds work for the admin later.
Revisit when: The stakeholder does not accept 3-language entry (OPEN_QUESTIONS #20), or the admin finds the entry too slow.

## 2026-12-20 — The floor map is an open design topic; the developer will guess the approach and discuss it later
Why: The developer said the map approach will be discussed in more detail later (OPEN_QUESTIONS #19). Until then, the research options (react-svg-pan-zoom and similar) are not chosen.
Rejected: Choosing a map library now, before the stack and the time budget are settled.
Revisit when: Phase 3 (architecture) starts. The map choice is needed for the stage plan.

## 2026-12-19 — Scope for 2026-12-27 is the full MVP including the Telegram bot and admin panel (supersedes the open option in the entry below)
Why: The stakeholder answered #15: all functions must be launched by 27 December, including the core site, map, shop search, tenant cabinet, Telegram bot and admin panel. Analytics is not named yet (OPEN_QUESTIONS #16). The date does not move. This is a scope and time risk, not a settled plan.
Rejected: Shrinking the scope without the stakeholder's approval.
Revisit when: The stakeholder moves the date or removes modules (#16 is the first candidate).

## 2026-12-19 — The stakeholder asked for the full MVP (option C) for the 2026-12-27 date; this conflicts with the time and is open (OPEN_QUESTIONS #15)
Why: The stakeholder answered question #14 with "C": all TZ modules (Telegram bot, admin panel, analytics) by 27 December. The TZ itself estimates 8–12 weeks for that scope, and 27 December is about 8 days away. Both cannot be true, so the scope or the date must change.
Rejected: Choosing option A (demo) on our own. The stakeholder's answer decides the goal; we must ask which part to cut or which date to move.
Revisit when: The stakeholder answers #15 (new date, or a smaller scope).

## 2026-12-19 — Tenants manage their own shop data through a web cabinet, not a Telegram bot
Why: The developer answered (brainstorm 01, question 4): each tenant enters products, prices and services in a personal cabinet and runs the shop itself. The bot stays a buyer-facing tool (search, contacts, map). This answers OPEN_QUESTIONS #1, which the TZ and the voice message described differently.
Rejected: Telegram bot for tenant data entry. It is harder to show product lists and prices in a structured way, and the TZ mentions the cabinet in section 5.
Revisit when: Tenants say they cannot use a web form on a phone, or the mall decides that tenants should only use the bot.

## 2026-12-19 — Final delivery deadline is 2026-12-27, which replaces the TZ timeline of 8–12 weeks
Why: The developer gave the deadline (brainstorm 01, question 5). It is about 8 days from today, so the TZ schedule (section 10, 8–12 weeks) cannot be met. MVP scope must be cut to what can be finished and tested by that date.
Rejected: Keeping the full TZ MVP. It would not finish by the deadline. Splitting into more stages after the deadline is still open.
Revisit when: The stakeholder gives a different deadline, or confirms that 27 December is only a demo date, not the full launch.
