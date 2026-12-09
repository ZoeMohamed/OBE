> Historical pre-fix snapshot. The current outcome is recorded in [the 26 September execution result](sync-deployment-result-2026-09-26.md). The main/live divergence and Forum failures described below have since been repaired.

# KoPlay synchronization status — 26 September 2026

Verification window: approximately 01:08–01:15 WIB. This report is the current summary; earlier reports remain historical snapshots.

**Overall result: NOT SYNCHRONIZED.** The new Flutter source matches its GitHub main, and the live Node API matches the HYROX branch. The live Node API does not match backend main. A pre-existing integration is unfinished. This check did not merge, push, deploy, change application configuration, install an app, or overwrite existing work.

## Plain-language map

`backend_dev` is a repository name. `main` and `feat/hyrox-runtime-staging` are two branches in it. The deployed API is a release exported from one commit; changing a GitHub branch does not automatically change the running release.

```text
Frontend local sports_migration 69f3e6b
  = GitHub sports_migration/main 69f3e6b
  != installed simulator application identity/build

Backend GitHub main be3bdc3
  != live Node API 47df527

Backend local HYROX branch 47df527
  = GitHub HYROX branch 47df527
  = VPS live release 47df527

Forum live tracked source 04fd823
  = GitHub api_shopandforum/main 04fd823
  but client default port 3000 times out externally
```

The legacy Json app and fullstack reference package are separate repositories and do not need to become byte-for-byte copies of the new Flutter app. Their local edits must be preserved rather than erased to make a status table appear clean.

## Synchronization matrix

| Layer | Verified state | Verdict |
| --- | --- | --- |
| New Flutter source | Local clean `sports_migration/main` and fresh remote main both `69f3e6be1bb62adf5795ad9c26802e3d63b468f1` | Synchronized source |
| Flutter installed build | Source bundle `.riverpod`, version `1.0.0+2`; neither inspected simulator has `.riverpod` installed | Not synchronized |
| Backend main | GitHub `backend_dev/main` = `be3bdc34e72b6e0a83026798da2c280b53a7f283`; `api.git` returns the same main ref | Current remote identified; URL alias versus sync not proven |
| Live Node source | Release `api-20260925-hyrox-47df527`; 125 tracked runtime/package files match commit `47df527`, no extra source files | Synchronized with HYROX, not main |
| Backend local primary checkout | `/project/api` main `094bc46`, 35 modified and 16 untracked entries excluding node_modules | Not synchronized; preserve local work |
| Local HYROX worktree | `/project/api-hyrox-runtime-20260925` clean `47df527` | Matches live HYROX source |
| Existing integration worktree | `/project/api-release-20260925` HEAD `9ba6026`, pending merge of `18d9a24`, 58 staged and 7 unstaged files overlapping into 60 distinct entries | Merge unfinished; not ready to deploy |
| Server cached Git mirror | Cached main `35ada5c`, while fresh GitHub main is `be3bdc3` | Stale cache; ordinary deploy fetches it first |
| Installed deployment command | SHA-256 matches script at `35ada5c`, differs from current main's script | Older installed helper |
| Forum tracked source | Running Rails bind mount `/app/api_shopandforum`, tracked HEAD = fresh remote main `04fd8234d127e984fa10eaac22b77266377fc85c`; no tracked changes | Tracked source synchronized; 10 untracked entries are upload assets |
| Forum client origin | Default `http://103.210.69.43:3000` times out externally; port 80 proxy responds | Client/network mismatch |
| Legacy Json | Local and remote Json commit `1ab338b` equal; 48 local status entries | Committed tip matches; working files differ |
| Legacy primary checkout | Local and remote leaderboard commit `960d34c` equal; 444 local status entries | Committed tip matches; working files differ |
| Fullstack reference | Local and remote main `c9c24ff` equal; 4 local changes; embedded sports_migration gitlink `3b53e3b` is 32 commits behind and lacks submodule mapping | Historical/reference content not current app build |

Older `/app/api` on the VPS is not the active application source: the running container uses the immutable HYROX release mount. That old checkout has 23 tracked changes and 13 untracked entries; it was not changed or reset.

## Backend integration is not a simple fast-forward

Current main and HYROX have a common ancestor `240bc813`, with 10 commits exclusive to main and 44 exclusive to HYROX. Their source trees differ in 190 files, excluding tracked dependency/upload noise.

An isolated automatic merge produced **26 conflicting files**. Some overlapping changes in files without conflict markers also produced duplicate chat functions/schema keys. Therefore resolving only Git conflict markers would not establish correctness.

The existing manually edited integration was preserved. It merges an older main commit and does not yet include:

- HYROX `47df527`: legacy basketball/soccer tournament mode compatibility;
- main `9c1f206`: deployment command;
- main `35ada5c`: subsequent chat/profile changes;
- main `be3bdc3`: deployment helper/documentation changes.

Fourteen key files in this existing candidate parse successfully with local Node 25.2.1. This is limited syntax evidence for the unfinished candidate, not functional verification or a release pass.

Detailed conflict paths and semantic findings: [backend integration inventory](sync-backend-integration-2026-09-26.md).

## What passed in this check

- SSH access succeeded; active Node service remained running with zero automatic systemd restarts.
- Primary API `/health` and `/health/db` returned 200; `/sports` returned 200.
- Protected chat and workouts routes returned expected 401 without authentication. This does not prove successful authenticated journeys.
- Rails `/up` through port 80 returned 200 and `/forums` returned expected unauthenticated 401. The default public port 3000 timed out again.
- All **84 unique main-API method/path pairs** statically extracted from current frontend repositories exist in the deployed route declarations. The locally reviewed route file SHA-256 `784e861d714b971a4183de009f5ee14e57085dbfc553ec784647b8fee0882573` exactly matches the active VPS file. This checks route existence, not payloads, authorization, or behavior.
- All **17 forum method/path pairs** also have declarations in the Rails route file. The locally inspected file SHA-256 `be212559f0dcf7245055c42132147b25089a6642bc7250dc6db7d69493d21551` matches the active Rails file. Across the two services, 101 frontend method/path pairs were accounted for; this does not resolve the public port-3000 timeout or establish authenticated behavior.
- The exact live-source commit `47df527` was exported into an isolated directory and tested with **Node 24.14.0**, matching the VPS runtime. Exact lockfile dependencies were installed there with lifecycle scripts disabled; environment/network guards excluded live connections.
- **123/123 runtime JavaScript syntax checks passed.**
- **106/106 selected unit tests across 15 files passed**, covering selected authentication guards/registration, profile/discovery, chat push-request behavior, and HYROX controller/timer/contracts/results. These use fixtures and mocks, not the live database.

Detailed test scope and evidence: [live-source offline checks](sync-live-source-tests-2026-09-26.md). Frontend source/build evidence: [frontend inventory](sync-frontend-inventory-2026-09-26.md).

## What remains unresolved

1. **Release source divergence:** complete and review integration of current main and HYROX while preserving the existing unfinished work. A generic `sudo koplay-deploy` currently selects main, which lacks some active HYROX functionality.
2. **Client/server chat response contract:** existing-thread `/chats/start` returns only a message, while the current client requires a canonical chat object. Server message persistence and client error can diverge. Tournament-card rendering is also absent in the current client model.
3. **Forum origin:** select/configure the intended externally reachable origin and verify an authenticated request. The current default/release script leaves forum at port 3000.
4. **App build:** install the intended `.riverpod` build from a known source commit. Old installed bundles and synthetic UI tests cannot establish current-source live behavior.
5. **End-to-end proof:** fresh login, home/profile, controlled two-account request/accept/reply, direct/group messages, and read/unread persistence have not been demonstrated in this verification. No messages were sent to users.

Unit test success, matching route names, and a healthy server must not be used to mark these items complete. This report establishes where synchronization already exists and where it does not; it is not a deployment or a claim that all product flows work.

## Preserved state

No user branches were switched or reset, no existing merge was committed/aborted, no dirty changes were discarded, no remote branch was updated, and no VPS release/configuration/database was changed. The only new persistent workspace files are sanitized audit evidence under this directory; temporary snapshots/dependencies were isolated outside user source worktrees.
