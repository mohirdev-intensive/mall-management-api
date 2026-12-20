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
