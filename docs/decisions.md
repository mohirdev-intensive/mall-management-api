# Decisions

Every decision someone could question later: a library, database, architecture,
hosting, data format, or an approach tried and rejected. Newest first.
Never edit an old entry: add a new one that supersedes it and say so.

<!--
## YYYY-MM-DD — <the decision, one line>
Why: <the reason, with the number or evidence that settled it>
Rejected: <alternatives and why not>
Revisit when: <the condition that would change it>
-->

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
