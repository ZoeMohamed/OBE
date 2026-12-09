# KoPlay Product, Deployment, and Competitive Audit

**Audit date:** 9 October 2026  
**Scope:** Flutter mobile frontend, Node/Mongo API deployed on the VPS, Rails forum service, current business flow, release provenance, and competitor positioning.  
**Evidence standard:** repository inspection, clean-source automated tests, read-only VPS inspection, public health probes, and official competitor documentation. No production records were changed.

## Executive verdict

KoPlay has a substantial working product and a healthy deployed backend. The strongest technical fact is that the Node API running on the VPS is built from the exact current backend `main` commit. The frontend source also passes its complete local test suite. However, the complete system cannot yet be described as fully synchronized and publicly production-ready:

- The frontend working copy is one commit ahead of its remote `main`.
- The installed simulator app and local IPA files do not provide exact commit provenance for the newest frontend source.
- The public Node API still uses plaintext HTTP on a raw IP address.
- The new Rating V1 engine is present in code but disabled in the live environment.
- Paid tournament sponsorship exists partly in the backend, but payment credentials are absent and there is no user checkout flow in the frontend.
- The backend supports more sport runtimes than the migrated frontend exposes.
- Automated tests are strong, but this audit did not perform destructive production flows or a two-device authenticated production test.

The best defensible product direction is not a generic “sports super app.” AYO already owns that language locally, while Playtomic, Strava, Nike Run Club, OpenSports, Spond, and Reclub cover most isolated KoPlay features. Reclub and Playtomic already connect large portions of discovery, event participation, scoring, and ratings, so the loop itself is not globally unique. KoPlay's most promising competitive wedge is an **individual-first, cross-sport verified amateur athlete identity**:

> Find a compatible player, organize a real game, score it with the rules of that sport, and turn the result into verified progress on one cross-sport profile.

This is currently a target position rather than a fully delivered or exclusive USP. The product needs to connect discovery directly to invitations or matches, enable the verified rating path in production, expose more of its sport engines in the mobile app, and prove that one portable cross-sport identity is more valuable than Reclub's club-centered model or Playtomic's court-centered model.

## 1. Exact source and deployment state

| Surface | Verified version/state | Sync result | Meaning |
|---|---|---:|---|
| Backend remote `main` | `4e29a8cbd8cf7c96b7b9c00bc22ad17266767c96` | Green | Current authoritative backend source |
| VPS Node release | `api-20261008-163638-4e29a8c` | Green | Exact match with backend remote `main` |
| Local backend checkout | `202f10d…`, 32 commits behind | Amber | Stale checkout; it is not the deployed source |
| Frontend remote `main` | `14ef67b7caed2e0f84d66d37f12a524876854249` | Amber | Remote source does not contain the newest local Padel change |
| Frontend local `main` | `05fb3879fc6c081e9a4e886db5872ce200b3042c`, one commit ahead | Amber | Clean and tested, but not pushed to remote |
| Installed iOS simulator app | bundle version `1.0.0+2` | Amber | Installed before the latest commit; exact source commit is not embedded/proven |
| Local `KoPlay.ipa` | Modified 20 September, bundle version `1.0.0+2` | Red for current release proof | Stale; also contains an old forum port URL |
| Local `Koplay Refactor.ipa` | Modified 9 September, bundle version `1.0.0+1` | Red for current release proof | Stale |

The latest frontend-only commit adds Padel next-round generation and recovery, adjusts Padel/profile behavior, temporarily hides HYROX profile stats, and deletes several infrastructure documentation files. Because that commit is not on remote `main`, a deployment process that pulls only `main` cannot reproduce the current local frontend behavior.

The VPS deployment model is clear:

1. Backend changes are pushed to the backend repository `main` branch.
2. `sudo koplay-deploy` exports the immutable `main` commit into a timestamped release directory.
3. It installs dependencies, starts a rehearsal container, runs private health checks, and then switches the systemd/Podman service.
4. If the release is unhealthy, the deployment command can restore the previous release.

The frontend is not hosted by the VPS. It must be built and distributed as an iOS/Android artifact. Therefore “backend live” does not prove that TestFlight, the simulator, or a user's installed app contains the newest frontend commit.

## 2. Deployed architecture

```mermaid
flowchart LR
    A[Flutter iOS/Android app] -->|HTTP :8080| B[Node 24 / Express 5 API]
    B --> C[(MongoDB)]
    B --> D[Firebase Auth/Admin and push]
    B -. disabled in live env .-> E[Midtrans]
    A -->|HTTP :80| F[Caddy]
    F --> G[Rails forum]
    G --> H[(PostgreSQL)]
    I[Backend GitHub main] --> J[sudo koplay-deploy]
    J -->|immutable release| B
```

### Backend deployment health

- `api-koplay` is active under systemd with zero recorded restarts for the inspected release.
- The Node API and MongoDB run in root Podman containers.
- Rails, PostgreSQL, and Caddy run as rootless Podman containers.
- Node `/health`, `/health/db`, and `/sports` returned HTTP 200.
- Rails `/up` returned HTTP 200 directly and through Caddy.
- Protected Node endpoints correctly returned 401 without a bearer token.
- The inspected Node logs contained no error-like or warning-like events in the preceding 24 hours.
- The live sport catalogue returned ten sports: Badminton, Basketball, HYROX, Padel, Pickleball, Running, Soccer, Squash, Table Tennis, and Tennis.

### Provider configuration

| Provider/capability | Live state | Effect |
|---|---:|---|
| MongoDB | Configured | Core data path is available |
| Firebase Admin/project | Configured | Google/Firebase identity and push infrastructure can initialize |
| Google client audience allowlist | Not configured | Token audience policy should be made explicit |
| Google Maps/Places | Not configured | No server-side Places fallback; current manual venue entry still works |
| Midtrans | Not configured | Sponsorship payment endpoints cannot complete and return service unavailable |
| Redis | Not configured | Acceptable for one API instance; multi-instance realtime fan-out is not ready |
| Rating V1 flags | Not configured, therefore disabled | Current production reads/writes use the legacy rating behavior |
| Email verification requirement | Not configured, defaults off | Registration does not require verification by default |
| Live WebSocket flag | Not configured, defaults on | Backend WebSocket support is active by default |

### Security and release risk

The highest-priority release problem is transport security. The mobile app calls `http://103.210.69.43:8080`, and the iOS app allows arbitrary cleartext loads. Port 8080 does not serve HTTPS, and the public website domain is not currently an HTTPS reverse proxy for the Node health route. Login tokens, profile traffic, chat, and sports data should not travel over this public cleartext connection.

The existing iOS build script already recognizes this distinction: a raw HTTP build is suitable only for internal testing, not public App Store distribution.

## 3. Automated verification

| Target | Command/scope | Result |
|---|---|---:|
| Frontend local HEAD | `flutter analyze` | Pass, no issues |
| Frontend local HEAD | `flutter test` | **969/969 passed** |
| Backend remote `main` clean archive | `npm test` | **1253/1253 passed** |
| Backend Mongo integration guard suite | `npm run test:integration:mongo` | 6 guard tests passed; 6 real DB tests skipped because a disposable loopback Mongo environment was not supplied |

The repositories have broad automated coverage: about 160 frontend unit/widget test files, 17 device integration test files, and 377 unique Express routes. These results establish source-level confidence. They do not replace an authenticated, two-account, two-device production smoke test. Flutter's ordinary `flutter test` also does not execute every device integration flow.

## 4. Current end-to-end product flows

### Application shell and identity

The app shell exposes Home, Forum, Tournament/Create, Chat, and Profile. The identity flow supports email registration/login, OTP, forgot/reset password, Google/Firebase exchange, secure token storage, and a canonical profile session.

### Home and discovery

Home combines people search, follow actions, one-card-at-a-time player discovery, filters, notifications, and leaderboards. Discovery can match users using sport, location, availability, gender, school, date, and time.

The important business gap is what happens after a positive swipe: the current “Play Together” action resolves to a follow relationship. It does not immediately create a game, invite the player, or open a shared planning flow. The acquisition promise therefore breaks before the match begins.

### Tournament and sport execution

**Public tournaments** support non-Running/HYROX sports through a shared creation path: rating range, rating effect, player limit, notes, manual location, date/time, public lobby, join requests, host approval, details, and group chat. The shared setup is broad, but a complete sport-specific play/result UI is not present for every backend sport.

**Private Padel** is the deepest competitive flow in the migrated frontend. It includes Americano, Mexicano, Mix Americano, and Mix Mexicano; player search and invitations; roster/pairs; starting a match; sport-specific scoring; leaderboard; and, in the unpushed local commit, next-round generation and recovery.

The primary Padel interaction currently increments or decrements the score during play. Correction, undo, and early finish exist, but the UI does not provide an obvious zero-to-final-result shortcut for a player who kept score outside the app. This creates adoption risk for casual matches. Reclub avoids making one method mandatory by offering both a scorepad and manual score entry, while Playtomic and DUPR primarily accept completed match results. KoPlay should support both **Live Score** and **Quick Result**, with only one scorer required and the opposing side asked to confirm the final result.

**Private Running** supports a single-user session. It uses device GPS through the native geolocation stack, sends bounded location points to KoPlay's backend, and lets the server calculate distance and pace. It supports start, pause, resume, finish, result, and history. It does not send GPS points to Google, and it currently has no map, background run recording, live safety sharing, training plan, or wearable integration.

**Private HYROX** supports a single-user server-timed workout with stations/laps, pause/resume, next station, finish, result, and history. HYROX profile statistics are temporarily hidden by the latest local frontend commit.

The backend already contains sport modules for Badminton, Basketball, Padel, Pickleball, Soccer, Squash, Table Tennis, Tennis, Running, and HYROX. This is valuable platform work, but most of that breadth is not yet accessible as a mature sport-native mobile experience.

### Chat, forum, and notifications

- Direct chat supports requests, messages, images, and user search.
- Tournament group chat is tied to the tournament domain.
- The client polls rather than maintaining a realtime subscription, so immediate multi-device behavior still needs an exact device test.
- The forum is a separate Rails service supporting feed, detail, creation, replies, voting, and reactions.
- Notifications have evolved beyond the old business document and now include tournament announcements as well as social actions.
- Firebase Cloud Messaging infrastructure exists, but this audit did not prove delivery through APNs/FCM to a physical device.

### Profile, rating, and premium

Profiles contain identity, avatar, follows/followers, matches, sports, availability, assessments, and public views. The intended competitive value is the rating/history layer, but Rating V1 is disabled in the live environment.

Premium is presentation-only in the examined implementation. A hardcoded policy can display Premium/Founding visuals without a paid entitlement. It should not be marketed as a live subscription benefit until entitlement, purchase, renewal, and restore behavior exist.

## 5. Business capability readiness

| Capability | Source maturity | Live/backend state | End-to-end product state |
|---|---:|---:|---:|
| Auth and profile | Green | Green | Amber: physical-device provider tests still needed |
| Home search/follow/discovery | Green | Green | Amber: positive discovery does not become a game |
| Direct/group chat | Green | Green | Amber: polling and multi-device proof incomplete |
| Forum | Green | Green health | Amber: no new controlled production mutation in this audit |
| Public tournament setup/lobby | Green | Green | Amber: sport execution coverage is uneven |
| Private Padel | Green on local HEAD | Green API | Amber: newest round flow is unpushed; multi-device smoke test needed |
| Private Running | Green in source | Green API | Amber: foreground GPS only; physical route test still needed |
| Private HYROX | Green in source | Green API | Amber: profile stats hidden in newest frontend commit |
| Cross-sport verified rating | Green/feature-flagged | Rating V1 off | Red for USP claim |
| Push delivery | Green infrastructure | Configured | Amber: APNs/FCM delivery not freshly proven |
| Paid sponsorship | Partial backend | Midtrans absent | Red: no payment and no frontend checkout |
| Premium membership | Presentation | No entitlement system | Red |
| HTTPS public API | Client supports current HTTP | Missing | Red, public-release blocker |

## 6. Competitive comparison

The comparison below uses current official product/help pages rather than app-store marketing alone.

| Product | Current strength | Overlap with KoPlay | Implication for KoPlay |
|---|---|---|---|
| [AYO Indonesia](https://ayo.co.id/) | Indonesian sports community, venue booking/payment, sparring, play-together, competitions, teams, and stats; it publicly reports substantial local scale | Community, player discovery, competitions, stats | KoPlay cannot own “sports super app” or generic all-in-one language. AYO has a stronger local venue network |
| [Playtomic](https://playerhelp.playtomic.com/hc/en-gb/articles/19832151055121-How-to-sign-up-for-an-Open-Match-Padel-Tennis) | Court booking, paid open matches, competitive/casual filters, and player level/reliability | Matchmaking, ratings, Padel/Tennis competition | Matching and ratings by themselves are not unique; KoPlay needs a broader athlete identity and sport-native result loop |
| [Strava](https://www.strava.com/features) | GPS activities, maps, segments, challenges, clubs, leaderboards, events, and messaging | Running tracking, community, leaderboard | Running should enrich retention/profile data; it is not a strong standalone acquisition USP |
| [Nike Run Club](https://www.nike.com/nrc-app) | Pace/location/distance/splits, guided runs, plans, challenges, watches, and live location sharing | Running tracker | KoPlay should avoid competing feature-for-feature until its core social competition loop is proven |
| [OpenSports](https://opensports.net/) | Leagues, tournaments, pickup, registrations, schedules, memberships, payments, and organizer messaging | Tournaments, pickup, chat | OpenSports is deeper for organizer operations and payments |
| [Spond](https://www.spond.com/en-us/features-for-teams-overview/) | Teams/groups, events, availability, invitations, reminders, messaging, and payments | Community administration and coordination | KoPlay should focus on the individual player's competitive identity rather than club administration |
| [Reclub](https://help.reclub.co/hc/reclub-help/articles/1765846073-what-is-reclub) | Clubs, discovery, meets, invites/RSVP, competitions, match generation, score entry, next-round generation, leaderboards, internal ratings, and DUPR integration for pickleball | Very high overlap with KoPlay, including Padel/Mexicano-style operations and result-driven progress | This is the closest broad analogue. KoPlay needs an individual-first, portable cross-sport reputation rather than relying on club administration and external single-sport rating |
| [UTR Sports](https://www.utrsports.net/) | Find similarly rated Tennis/Pickleball players, join verified events, record results, and move a verified rating | Player discovery, events, verified results, rating and progress | Strong proof that a verified competitive identity is valuable, but currently concentrated on racket sports |
| [DUPR](https://www.dupr.com/) | Portable Pickleball rating calculated from recorded match results across clubs, leagues, and tournaments | Verified reputation and matchmaking signal | KoPlay's rating must establish comparable trust while spanning several sports |
| [GoodRec](https://www.goodrec.com/) | Find and pay for organized pickup games with the venue, equipment, teams, and replacements handled | Discovery, joining games, local sports community | Stronger convenience and supply operations; weaker overlap with cross-sport verified reputation |

### Closest existing products

There is no evidence that KoPlay owns an entirely new category. The closest products already cover most of the intended loop:

1. **Reclub is the closest multi-sport/community analogue.** It discovers meets, clubs, users, competitions, and coaches using sport, location, and skill filters. It supports invites and RSVP, score entry, match generation, next-round generation, standings, and organizer-finalized results. For Pickleball it can submit scores to DUPR.
2. **Playtomic is the closest commercial open-match analogue.** A player can find or create a Padel/Tennis match, request a spot based on level, chat, pay, validate the result, and update a dynamic sport level and reliability score.
3. **UTR Sports is the closest verified-athlete analogue.** It helps Tennis/Pickleball players find level-compatible play and events, then uses verified results to update a portable rating.
4. **DUPR is the clearest reputation layer.** It turns Pickleball match results from different clubs, leagues, and tournaments into one portable rating.

KoPlay's opportunity is therefore a distinct combination and market execution, not an untouched feature category.

### What is not unique

The following features are useful but already common across one or more competitors:

- sports community and profiles;
- player discovery or open matches;
- chat and forums;
- GPS running;
- tournament creation;
- ratings and leaderboards;
- venue discovery/booking;
- challenges, teams, or clubs.

Treating the feature list as the USP would position KoPlay as a smaller version of several established products.

## 7. Recommended competitive wedge

### Defensible product wedge

KoPlay should attempt to own the **individual amateur athlete's verified progress across sports**, especially in Indonesia. Venue products answer “where and when can I book?” Club products such as Reclub answer “how do I organize my group and its meets?” Tracking products answer “how did I train?” KoPlay can center the individual and answer:

> **Who should I play, how do we play correctly, and how does the result build my reputation?**

The differentiated loop is:

```mermaid
flowchart LR
    A[Discover compatible player] --> B[Invite with consent]
    B --> C[Plan and chat]
    C --> D[Play with sport-native scoring]
    D --> E[Verify result]
    E --> F[Update sport rating and athlete profile]
    F --> G[Rank, rematch, and find the next opponent]
    G --> A
```

This combines assets KoPlay already has in different stages: compatibility filters, consent-based invitations, tournament chat, sport-native scoring engines, ratings, history, and a cross-sport profile. Reclub and Playtomic already provide much of this behavior in different structures. Defensibility would have to come from all of the following working together: a player-first graph, one trusted identity across multiple sports, deep sport-native scoring, Indonesian network density, and a smooth path from compatible person to rematch.

### Positioning language

**English:** “KoPlay is the amateur athlete network where every game becomes verified progress.”

**Concrete English:** “Find players who match your sport, level, location, and availability. Play with sport-native scoring and build one verified profile across sports.”

**Indonesian:** “Temukan partner yang cocok, main dengan aturan olahraga yang benar, dan ubah setiap hasil menjadi reputasi atlet yang terverifikasi.”

The word “verified” should become the main public claim only after the Rating V1 cutover, match consent/result rules, and at least one full sport flow are running in production with an auditable history. Even then, the claim is positioning rather than proof of a globally unique category.

## 8. Priority execution plan

### P0 — Establish release trust

1. Put the Node API and Rails forum behind HTTPS domains; use secure WebSockets where applicable.
2. Remove broad iOS arbitrary-load permission from public builds.
3. Review and push the current frontend commit, or deliberately revert it; do not leave release behavior only on one machine.
4. Build a new traceable TestFlight/Android artifact from a recorded Git commit and API environment.
5. Make the app expose build number and commit in an internal diagnostics screen.
6. Update deployment and domain documentation so it names the actual live commit, service URL, and test counts.

### P1 — Complete the USP loop

1. Change the positive discovery action from follow-only into “invite to play” or “create game with this player,” with follow as a supporting action.
2. Preserve explicit invitee consent, then create one canonical lobby/chat/match context.
3. Make Padel the first fully proven reference sport: two accounts, two devices, invite, accept, score, recover, finish, verify, rate, profile history, and rematch.
4. Let each match choose **Live Score** or **Quick Result**. Live Score should be optional; Quick Result should accept set totals after play and require opponent or organizer confirmation.
5. Enable Rating V1 using a controlled cutover/backfill and retain auditability of every rating change.
6. Show verified results, sport-specific rating, reliability/completion behavior, and history on public profiles.

### P2 — Expand sport depth

1. Move the most locally valuable backend sport engines into the migrated frontend, based on measured demand; likely candidates are Badminton, Tennis, and Pickleball.
2. Reuse the common discovery/lobby/invite/history shell while keeping scoring rules native to each sport.
3. Add reporting, blocking, dispute, cancellation, and no-show policies before increasing public matching volume.
4. Integrate or link venue partners instead of immediately building a full venue marketplace against AYO/Playtomic.

### P3 — Monetize after the competition loop works

1. Configure Midtrans securely and build payment status, retry, webhook reconciliation, cancellation, extension, and refund behavior.
2. Build a real premium entitlement model before displaying paid badges or benefits.
3. Label sponsored placements and protect discovery fairness.
4. Measure conversion from discovery → invite → accepted → started → completed → verified → rematch before selling reach.

### P4 — Use Running and HYROX for retention

Keep both private-first and use them to enrich the athlete profile and weekly engagement. Add maps, background recording, safety sharing, training plans, and wearables only when evidence shows they strengthen the main network loop. Strava and Nike Run Club make a tracking-first strategy expensive and weakly differentiated.

## 9. Decision dashboard

| Question | Answer |
|---|---|
| Is the deployed backend the current backend `main`? | **Yes**, exact commit match |
| Is the frontend local source synchronized with remote `main`? | **No**, local is one commit ahead |
| Can the newest frontend behavior be proven in the distributed app? | **No**, build provenance is incomplete and local IPA files are stale |
| Are the API and databases healthy? | **Yes** for inspected read-only health checks |
| Are all end-to-end product flows proven on production devices? | **No**, source tests are strong but authenticated multi-device proof is incomplete |
| Is Running GPS sent to Google? | **No**; native device location is sent to KoPlay's backend for distance/pace calculation |
| Is the public transport secure? | **No**, the main API currently uses public plaintext HTTP |
| Is verified Rating V1 live? | **No**, its production flags are disabled/unset |
| Are paid sponsorship and premium live businesses? | **No**, both are incomplete |
| Does KoPlay have a credible USP? | **A credible target wedge, not an exclusive category:** individual-first, verified cross-sport identity for Indonesian amateur athletes |

## 10. Evidence limits

- Production checks were read-only and did not create users, tournaments, payments, forum posts, or messages.
- No real Midtrans charge, APNs/FCM delivery, Google identity exchange, two-device score synchronization, or physical outdoor GPS route was executed during this audit.
- The Mongo integration command deliberately skipped real database cases because the required disposable loopback test database was not provided.
- Official competitor pages describe current product capabilities; market share and user-count claims belong to the respective companies and were not independently audited.
- The business reference document is dated 1 September 2026 and contains flows that have since changed. It should be refreshed as a product specification rather than treated as current release approval.
