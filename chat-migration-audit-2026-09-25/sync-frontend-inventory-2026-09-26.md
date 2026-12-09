# Frontend and workspace synchronization inventory — 26 September 2026

Read-only inventory completed around 01:00–01:13 WIB. Repository changes, build/install, app launch, API mutations, deployment, and database access were not performed in this sub-audit. This file is sanitized and contains no credentials or account data.

## Verdict

The standalone migration frontend is clean and matches GitHub `main`. The complete workspace and installed simulator apps are not synchronized. Source-route availability is good: all 84 identified main-API frontend method/path pairs have route declarations in backend commit `47df527`. Route existence does not prove payload compatibility, authorization, persistence, or successful device journeys.

## Repository inventory

Remote heads were checked freshly with `git ls-remote` without fetching into the user repositories. Ahead/behind counts below are zero because local HEAD exactly equals the freshly observed relevant remote head; dirty/untracked files remain separate unpushed work.

| Directory | Origin repository | Branch | Local and fresh remote HEAD | Local worktree |
|---|---|---|---|---|
| `/Users/zoemohamed/project/sports_migration` | `github.com/koplaysport/sports_migration` | `main` | `69f3e6be1bb62adf5795ad9c26802e3d63b468f1` | Clean; 0 ahead / 0 behind |
| `/Users/zoemohamed/project/sports-app/Json` | `github.com/koplaysport/firstsportapp` | `Json` | `1ab338b74de3f3d5ae32376beaee49ac5ef0abea` | 48 changed/untracked status entries; 0 ahead / 0 behind |
| `/Users/zoemohamed/project/sports-app` | `github.com/koplaysport/firstsportapp` | `leaderboard` | `960d34c6039ec1fd5e6b894af40beaf06b6070d8` | 444 changed/untracked status entries; commit equals remote |
| `/Users/zoemohamed/project/fullstack_koplay` | `github.com/koplaysport/fullstack_koplay` | `main` | `c9c24ff4bbbc77e32639ba52a602f96307799d54` | Four changed files; 0 ahead / 0 behind |

The four Fullstack modifications are `api/drop-index.js`, `shopfor/ansible/playbook.yml`, `shopfor/config/initializers/mongo.rb`, and `shopfor/setup-server.sh`. Their contents were not emitted. No cleanup/reset is appropriate for dirty legacy or Fullstack work.

Fullstack's `sports_migration` entry is a gitlink pinned to `3b53e3b8d760e4acfae3cdbc38228cbbddc69043`, 32 commits behind standalone migration HEAD. The local nested directory is empty. `git submodule status` reports no submodule mapping for that path in `.gitmodules`. This is a stale/broken frontend reference in Fullstack, not another deployed backend. Updating it matters only if Fullstack still owns an active build workflow.

## URL and build identity

[Migration API config](/Users/zoemohamed/project/sports_migration/lib/core/config/api_config.dart:4) defines two separate services:

| Service | Source default | Build override |
|---|---|---|
| Main Express API: auth, profile, chat, discovery, tournament | `http://103.210.69.43:8080` | `KOPLAY_API_BASE_URL` |
| Forum Rails API | `http://103.210.69.43:3000` | `KOPLAY_FORUM_API_BASE_URL` |

`backend_dev` is a repository name and `main` is a branch name; neither denotes one of these two service origins. Current `ios/Flutter/Generated.xcconfig` contains no custom main/forum origin override. Its defines are Flutter metadata plus an integration-test result flag. This generated-file observation does not prove the embedded configuration of already-installed apps.

[The TestFlight build script](/Users/zoemohamed/project/sports_migration/tool/build_ios_testflight.sh:49) passes only the main API override. It has no forum override; a build through this script retains the forum default. Legacy [Json API config](/Users/zoemohamed/project/sports-app/Json/lib/config/api_config.dart:4) likewise defaults its main services to port 8080 and its contract/forum service to port 3000.

Current migration source has iOS bundle `michelletian.sport-app.riverpod`, version `1.0.0+2`. Android application ID is `com.example.sports_migration`. Sources: [Xcode project](/Users/zoemohamed/project/sports_migration/ios/Runner.xcodeproj/project.pbxproj:513), [pubspec](/Users/zoemohamed/project/sports_migration/pubspec.yaml:19), [Android build](/Users/zoemohamed/project/sports_migration/android/app/build.gradle.kts:24).

### Installed simulator inventory

Read using `xcrun simctl list devices booted -j`, `xcrun simctl listapps`, and installed Info.plists. No app was launched or reinstalled.

| Simulator | Bundle | Display name | Version/build |
|---|---|---|---|
| iPhone 16e | `michelletian.sport-app.json` | Sports Migration | 1.0.0 / 1 |
| iPhone Air | `michelletian.sport-app` | Koplay | 1.0.0 / 17 |
| iPhone Air | `michelletian.sport-app.json` | Koplay | 1.0.67 / 40 |
| iPhone Air | `com.example.sportsMigration` | Sports Migration | 1.0.0 / 1 |
| iPhone Air | `com.example.sportsApp` | Sports App | 1.0.0 / 1 |

The current `.riverpod` bundle is absent from both booted simulators. These installed apps cannot certify the current standalone migration commit. This sub-audit did not inspect App Store Connect/TestFlight installation state.

## Specification and evidence authority

[AGENTS.md](/Users/zoemohamed/project/sports_migration/AGENTS.md) and [constitution](/Users/zoemohamed/project/sports_migration/.specify/memory/constitution.md) make paired domain/testing pages authoritative. Source inspection and deployed evidence must be distinguished; fixtures and goldens do not prove persistence or production behavior. Substantial implementation uses the project-local Specify → Clarify → Plan → Tasks → Analyze → Implement → Converge workflow; no source implementation was performed here.

Canonical chat artifacts are [domain/chat.md](/Users/zoemohamed/project/sports_migration/docs/domain/chat.md), [testing/chat.md](/Users/zoemohamed/project/sports_migration/docs/testing/chat.md), and [specs/021-chat-messaging](/Users/zoemohamed/project/sports_migration/specs/021-chat-messaging/spec.md), including its plan, tasks, data model, and API contract. Current commit `69f3e6b` adds per-viewer unread normalization. Recent iPhone unread-drive evidence explicitly uses synthetic/offline fixtures. Backend membership/persistence, authenticated two-account request/accept/reply, group membership, and visual acceptance gates remain open.

The [chat start contract](/Users/zoemohamed/project/sports_migration/specs/021-chat-messaging/contracts/chat-api.md:103) requires canonical `chat._id|id` plus `message` when creating/reusing a direct chat. Presence of a `/chats/start` route does not establish that all server response branches satisfy this.

Minor documentation issue: `docs/README.md` links to `docs/agent-policies/development.md` and `production.md`, but neither file exists locally. The linked policies could not be read. This is a broken documentation reference, not evidence that any technical boundary has been implemented.

## Main API static route comparison

Frontend examined: `69f3e6be1bb62adf5795ad9c26802e3d63b468f1`, all `lib/features/**/data/*.dart` repositories excluding the separate forum service.

Backend declaration source: `/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js`, checkout HEAD `47df527fd561de4120428e3a997b06f2a5d87790`. Root audit identifies this commit as the active release and independently confirmed that the live routes file has the identical SHA-256 below. Thus the declaration comparison covers the live route table, while response behavior remains untested here.

Routes file SHA-256: `784e861d714b971a4183de009f5ee14e57085dbfc553ec784647b8fee0882573`.

Method: extracted direct ApiClient calls, stripped query parameters, normalized interpolation/Express parameter names, and manually expanded variable paths for chat, follower/following lists, discovery, leaderboard, Padel scoring, and HYROX helpers. All dynamic ApiClient call sites encountered in these data repositories were accounted for. Confidence is high for these explicitly enumerated source method/path pairs, not for all possible runtime URL values or broader API semantics. No HTTP mutations were made.

Result: **84 unique method/path pairs found; 84 declarations matched; 0 missing declarations.** The table below points to a representative client call site and the matching backend declaration. Parameter names are normalized to `:param` solely for comparison.

| Method | Normalized client path | Frontend evidence | Backend declaration line |
|---|---|---|---|
| DELETE | `/padel/:param/players/:param` | [lib/features/tournament/padel/data/padel_prestart_repository.dart:105](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_prestart_repository.dart:105) | [L287](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:287) |
| DELETE | `/tournaments/:param` | [lib/features/tournament/data/public_tournament_creation_repository.dart:176](/Users/zoemohamed/project/sports_migration/lib/features/tournament/data/public_tournament_creation_repository.dart:176) | [L232](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:232) |
| DELETE | `/workouts/sessions/:param/laps/:param` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:253](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:253) (expanded) | [L533](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:533) |
| GET | `/assessment/questions/:param` | [lib/features/profile/data/assessment_repository.dart:69](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/assessment_repository.dart:69) | [L165](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:165) |
| GET | `/assessment/results` | [lib/features/profile/data/assessment_repository.dart:139](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/assessment_repository.dart:139) | [L169](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:169) |
| GET | `/assessment/results/:param` | [lib/features/profile/data/assessment_repository.dart:154](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/assessment_repository.dart:154) | [L170](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:170) |
| GET | `/assessment/sports` | [lib/features/profile/data/assessment_repository.dart:55](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/assessment_repository.dart:55) | [L164](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:164) |
| GET | `/chats` | [lib/features/chat/data/chat_repository.dart:73](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:73) | [L133](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:133) |
| GET | `/chats/:param/messages` | [lib/features/chat/data/chat_repository.dart:127](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:127) (expanded) | [L140](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:140) |
| GET | `/chats/requests` | [lib/features/chat/data/chat_repository.dart:74](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:74) | [L135](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:135) |
| GET | `/chats/requests/sent` | [lib/features/chat/data/chat_repository.dart:75](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:75) | [L136](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:136) |
| GET | `/discovery` | [lib/features/tournament/data/public_tournament_repository.dart:49](/Users/zoemohamed/project/sports_migration/lib/features/tournament/data/public_tournament_repository.dart:49) (expanded) | [L235](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:235) |
| GET | `/discovery/users` | [lib/features/discovery/data/discovery_repository.dart:93](/Users/zoemohamed/project/sports_migration/lib/features/discovery/data/discovery_repository.dart:93) (expanded) | [L474](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:474) |
| GET | `/followers/:param` | [lib/features/follow/data/follow_repository.dart:78](/Users/zoemohamed/project/sports_migration/lib/features/follow/data/follow_repository.dart:78) (expanded) | [L151](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:151) |
| GET | `/following/:param` | [lib/features/follow/data/follow_repository.dart:78](/Users/zoemohamed/project/sports_migration/lib/features/follow/data/follow_repository.dart:78) (expanded) | [L152](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:152) |
| GET | `/group-chat` | [lib/features/chat/data/chat_repository.dart:76](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:76) | [L512](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:512) |
| GET | `/group-chat/:param/messages` | [lib/features/chat/data/chat_repository.dart:129](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:129) (expanded) | [L515](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:515) |
| GET | `/leaderboard` | [lib/features/leaderboard/data/leaderboard_repository.dart:83](/Users/zoemohamed/project/sports_migration/lib/features/leaderboard/data/leaderboard_repository.dart:83) (expanded) | [L477](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:477) |
| GET | `/leaderboard/general` | [lib/features/leaderboard/data/leaderboard_repository.dart:69](/Users/zoemohamed/project/sports_migration/lib/features/leaderboard/data/leaderboard_repository.dart:69) (expanded) | [L478](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:478) |
| GET | `/notifications` | [lib/features/notifications/data/notification_inbox_repository.dart:34](/Users/zoemohamed/project/sports_migration/lib/features/notifications/data/notification_inbox_repository.dart:34) | [L490](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:490) |
| GET | `/padel/:param/leaderboard` | [lib/features/tournament/padel/data/padel_live_scoring_repository.dart:117](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_live_scoring_repository.dart:117) | [L274](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:274) |
| GET | `/padel/:param/search-players` | [lib/features/tournament/padel/data/padel_player_search_repository.dart:62](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_player_search_repository.dart:62) | [L283](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:283) |
| GET | `/profile` | [lib/features/auth/data/api_auth_repository.dart:316](/Users/zoemohamed/project/sports_migration/lib/features/auth/data/api_auth_repository.dart:316) | [L91](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:91) |
| GET | `/profile/availability` | [lib/features/profile/data/availability_repository.dart:40](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/availability_repository.dart:40) | [L117](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:117) |
| GET | `/profile/follow-counts` | [lib/features/follow/data/follow_repository.dart:21](/Users/zoemohamed/project/sports_migration/lib/features/follow/data/follow_repository.dart:21) | [L155](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:155) |
| GET | `/profile/followers` | [lib/features/notifications/data/notifications_repository.dart:32](/Users/zoemohamed/project/sports_migration/lib/features/notifications/data/notifications_repository.dart:32) | [L153](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:153) |
| GET | `/profile/following/ids` | [lib/features/follow/data/follow_repository.dart:29](/Users/zoemohamed/project/sports_migration/lib/features/follow/data/follow_repository.dart:29) | [L154](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:154) |
| GET | `/profile/match-stats` | [lib/features/player_stats/data/player_stats_repository.dart:25](/Users/zoemohamed/project/sports_migration/lib/features/player_stats/data/player_stats_repository.dart:25) | [L110](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:110) |
| GET | `/profile/playing-today` | [lib/features/profile/data/playing_today_repository.dart:28](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/playing_today_repository.dart:28) | [L125](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:125) |
| GET | `/search` | [lib/features/search/data/search_repository.dart:45](/Users/zoemohamed/project/sports_migration/lib/features/search/data/search_repository.dart:45) | [L103](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:103) |
| GET | `/sport-interests` | [lib/features/profile/data/edit_profile_repository.dart:50](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/edit_profile_repository.dart:50) | [L105](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:105) |
| GET | `/sports` | [lib/features/tournament/data/tournament_catalogue_repository.dart:32](/Users/zoemohamed/project/sports_migration/lib/features/tournament/data/tournament_catalogue_repository.dart:32) | [L173](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:173) |
| GET | `/sports/:param/modes` | [lib/features/tournament/data/tournament_catalogue_repository.dart:42](/Users/zoemohamed/project/sports_migration/lib/features/tournament/data/tournament_catalogue_repository.dart:42) | [L174](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:174) |
| GET | `/tournaments/:param` | [lib/features/tournament/data/public_tournament_creation_repository.dart:114](/Users/zoemohamed/project/sports_migration/lib/features/tournament/data/public_tournament_creation_repository.dart:114) | [L180](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:180) |
| GET | `/tournaments/:param/join-requests` | [lib/features/tournament/data/public_tournament_creation_repository.dart:127](/Users/zoemohamed/project/sports_migration/lib/features/tournament/data/public_tournament_creation_repository.dart:127) | [L252](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:252) |
| GET | `/tournaments/history` | [lib/features/tournament/data/tournament_history_repository.dart:28](/Users/zoemohamed/project/sports_migration/lib/features/tournament/data/tournament_history_repository.dart:28) | [L179](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:179) |
| GET | `/u/:param` | [lib/features/public_profile/data/public_profile_repository.dart:38](/Users/zoemohamed/project/sports_migration/lib/features/public_profile/data/public_profile_repository.dart:38) | [L102](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:102) |
| GET | `/workouts/sessions/:param` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:147](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:147) (expanded) | [L527](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:527) |
| GET | `/workouts/sessions/:param/result` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:273](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:273) (expanded) | [L529](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:529) |
| GET | `/workouts/stations` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:108](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:108) (expanded) | [L523](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:523) |
| PATCH | `/notifications/:param/read` | [lib/features/notifications/data/notification_inbox_repository.dart:72](/Users/zoemohamed/project/sports_migration/lib/features/notifications/data/notification_inbox_repository.dart:72) | [L492](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:492) |
| PATCH | `/tournaments/:param/config` | [lib/features/tournament/padel/data/padel_prestart_repository.dart:60](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_prestart_repository.dart:60) | [L184](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:184) |
| PATCH | `/workouts/sessions/:param/laps/:param` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:181](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:181) (expanded) | [L532](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:532) |
| POST | `/assessment/preview` | [lib/features/profile/data/assessment_repository.dart:85](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/assessment_repository.dart:85) | [L167](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:167) |
| POST | `/assessment/submit` | [lib/features/profile/data/assessment_repository.dart:123](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/assessment_repository.dart:123) | [L168](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:168) |
| POST | `/auth/google` | [lib/features/auth/data/api_auth_repository.dart:186](/Users/zoemohamed/project/sports_migration/lib/features/auth/data/api_auth_repository.dart:186) | [L74](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:74) |
| POST | `/chats/:param/accept` | [lib/features/chat/data/chat_repository.dart:279](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:279) | [L144](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:144) |
| POST | `/chats/:param/messages` | [lib/features/chat/data/chat_repository.dart:251](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:251) | [L141](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:141) |
| POST | `/chats/:param/reject` | [lib/features/chat/data/chat_repository.dart:291](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:291) | [L145](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:145) |
| POST | `/chats/start` | [lib/features/chat/data/chat_repository.dart:165](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:165) | [L137](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:137) |
| POST | `/follow/:param` | [lib/features/follow/data/follow_repository.dart:119](/Users/zoemohamed/project/sports_migration/lib/features/follow/data/follow_repository.dart:119) | [L149](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:149) |
| POST | `/group-chat/:param/messages` | [lib/features/chat/data/chat_repository.dart:193](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:193) (expanded) | [L516](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:516) |
| POST | `/group-chat/:param/read` | [lib/features/chat/data/chat_repository.dart:303](/Users/zoemohamed/project/sports_migration/lib/features/chat/data/chat_repository.dart:303) | [L517](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:517) |
| POST | `/login` | [lib/features/auth/data/api_auth_repository.dart:246](/Users/zoemohamed/project/sports_migration/lib/features/auth/data/api_auth_repository.dart:246) | [L67](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:67) |
| POST | `/logout` | [lib/features/auth/data/api_auth_repository.dart:279](/Users/zoemohamed/project/sports_migration/lib/features/auth/data/api_auth_repository.dart:279) | [L68](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:68) |
| POST | `/padel/create` | [lib/features/tournament/padel/data/padel_creation_repository.dart:47](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_creation_repository.dart:47) | [L267](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:267) |
| POST | `/padel/invite` | [lib/features/tournament/padel/data/padel_creation_repository.dart:91](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_creation_repository.dart:91) | [L285](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:285) |
| POST | `/padel/match/force-finish` | [lib/features/tournament/padel/data/padel_live_scoring_repository.dart:134](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_live_scoring_repository.dart:134) (expanded) | [L278](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:278) |
| POST | `/padel/score` | [lib/features/tournament/padel/data/padel_live_scoring_repository.dart:134](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_live_scoring_repository.dart:134) (expanded) | [L271](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:271) |
| POST | `/padel/score/tick` | [lib/features/tournament/padel/data/padel_live_scoring_repository.dart:134](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_live_scoring_repository.dart:134) (expanded) | [L272](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:272) |
| POST | `/padel/undo-score` | [lib/features/tournament/padel/data/padel_live_scoring_repository.dart:134](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_live_scoring_repository.dart:134) (expanded) | [L273](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:273) |
| POST | `/profile/picture` | [lib/features/profile/data/edit_profile_repository.dart:97](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/edit_profile_repository.dart:97) | [L93](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:93) |
| POST | `/profile/update` | [lib/features/profile/data/edit_profile_repository.dart:77](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/edit_profile_repository.dart:77) | [L92](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:92) |
| POST | `/push/devices/deregister` | [lib/features/auth/data/api_auth_repository.dart:268](/Users/zoemohamed/project/sports_migration/lib/features/auth/data/api_auth_repository.dart:268) | [L81](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:81) |
| POST | `/push/devices/register` | [lib/features/notifications/data/push_notification_repository.dart:44](/Users/zoemohamed/project/sports_migration/lib/features/notifications/data/push_notification_repository.dart:44) | [L80](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:80) |
| POST | `/register` | [lib/features/auth/data/api_auth_repository.dart:151](/Users/zoemohamed/project/sports_migration/lib/features/auth/data/api_auth_repository.dart:151) | [L66](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:66) |
| POST | `/tournaments/:param/join-requests/:param/respond` | [lib/features/tournament/data/public_tournament_creation_repository.dart:156](/Users/zoemohamed/project/sports_migration/lib/features/tournament/data/public_tournament_creation_repository.dart:156) | [L253](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:253) |
| POST | `/tournaments/:param/request-join` | [lib/features/tournament/data/public_tournament_repository.dart:75](/Users/zoemohamed/project/sports_migration/lib/features/tournament/data/public_tournament_repository.dart:75) | [L250](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:250) |
| POST | `/tournaments/:param/start` | [lib/features/tournament/padel/data/padel_prestart_repository.dart:122](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_prestart_repository.dart:122) | [L186](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:186) |
| POST | `/tournaments/create` | [lib/features/tournament/data/public_tournament_creation_repository.dart:69](/Users/zoemohamed/project/sports_migration/lib/features/tournament/data/public_tournament_creation_repository.dart:69) | [L183](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:183) |
| POST | `/tournaments/generate` | [lib/features/tournament/padel/data/padel_creation_repository.dart:169](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_creation_repository.dart:169) | [L190](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:190) |
| POST | `/tournaments/remove/players` | [lib/features/tournament/padel/data/padel_creation_repository.dart:141](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_creation_repository.dart:141) | [L188](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:188) |
| POST | `/tournaments/set-pairs` | [lib/features/tournament/padel/data/padel_creation_repository.dart:156](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_creation_repository.dart:156) | [L189](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:189) |
| POST | `/unfollow/:param` | [lib/features/follow/data/follow_repository.dart:133](/Users/zoemohamed/project/sports_migration/lib/features/follow/data/follow_repository.dart:133) | [L150](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:150) |
| POST | `/workouts/sessions` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:134](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:134) | [L525](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:525) |
| POST | `/workouts/sessions/:param/finish` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:263](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:263) (expanded) | [L539](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:539) |
| POST | `/workouts/sessions/:param/laps` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:160](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:160) (expanded) | [L531](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:531) |
| POST | `/workouts/sessions/:param/laps/:param/pause` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:221](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:221) (expanded) | [L535](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:535) |
| POST | `/workouts/sessions/:param/laps/:param/resume` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:238](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:238) (expanded) | [L536](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:536) |
| POST | `/workouts/sessions/:param/laps/:param/start` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:204](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:204) (expanded) | [L534](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:534) |
| POST | `/workouts/sessions/:param/next` | [lib/features/tournament/hyrox/data/hyrox_session_repository.dart:242](/Users/zoemohamed/project/sports_migration/lib/features/tournament/hyrox/data/hyrox_session_repository.dart:242) (expanded) | [L538](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:538) |
| PUT | `/profile/availability/:param` | [lib/features/profile/data/availability_repository.dart:91](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/availability_repository.dart:91) | [L119](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:119) |
| PUT | `/profile/playing-today` | [lib/features/profile/data/playing_today_repository.dart:40](/Users/zoemohamed/project/sports_migration/lib/features/profile/data/playing_today_repository.dart:40) | [L126](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:126) |
| PUT | `/tournaments/:param/pairs` | [lib/features/tournament/padel/data/padel_prestart_repository.dart:86](/Users/zoemohamed/project/sports_migration/lib/features/tournament/padel/data/padel_prestart_repository.dart:86) | [L185](/Users/zoemohamed/project/api-hyrox-runtime-20260925/src/routes/index.js:185) |

## Forum route boundary

The forum repository uses a separate ForumApiClient. Its 17 unique method/path combinations were reviewed separately against local `fullstack_koplay/shopfor/config/routes.rb` declarations at Fullstack `c9c24ff`. The local routes file SHA-256 is `be212559f0dcf7245055c42132147b25089a6642bc7250dc6db7d69493d21551`, exactly matching the live routes hash independently supplied by the root audit. The root identifies active Rails checkout `/app/api_shopandforum` at `04fd8234d127e984fa10eaac22b77266377fc85c`, matching its GitHub main. Only the route declaration file is established identical to Fullstack here; the rest of the service is not claimed identical. This proves declaration coverage, not reachability, authentication, response compatibility, or successful forum behavior.

- `GET /forums`, `POST /forums`, `GET /forums/:slug`, `DELETE /forums/:slug`.
- `GET /forums/:slug/comments`, `POST /forums/:slug/comments`, `DELETE /comments/:id`.
- For each of `/forums/:id` and `/comments/:id`: `POST .../upvote`, `POST .../downvote`, `DELETE .../vote`, `POST .../reactions`, `DELETE .../reactions`.

All are structurally declared by the local Rails resource routes. Source: [forum repository](/Users/zoemohamed/project/sports_migration/lib/features/forum/data/forum_repository.dart:145), [ForumApiClient](/Users/zoemohamed/project/sports_migration/lib/features/forum/data/forum_api_client.dart), [Rails routes](/Users/zoemohamed/project/fullstack_koplay/shopfor/config/routes.rb).

## Safe next actions

1. Align backend candidate, GitHub main, and live release identity through the root reconciliation work before deployment.
2. Resolve forum origin against the reachable intended service and make release configuration explicit for both services.
3. Build/install the current `.riverpod` app from a recorded frontend SHA; then perform controlled fresh-login and two-account chat QA against the chosen backend SHA.
4. Preserve legacy and Fullstack dirty files. Decide whether the Fullstack frontend gitlink remains an active workflow before updating it.
5. Reconcile evidence docs after actual backend/device verification; do not mark release gates passed from this static route match.
