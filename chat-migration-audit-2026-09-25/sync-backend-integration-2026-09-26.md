# Backend synchronization and merge inventory — 26 September 2026

This is a read-only source comparison and an isolated `git merge-tree` feasibility check. No application worktree, GitHub branch, or deployment was changed. Merge-tree only wrote Git objects in the existing temporary bare repository.

## Fresh remote state

Both SSH remote URLs were queried directly with `git ls-remote`:

| Remote/ref | SHA |
|---|---|
| `koplaysport/backend_dev.git`, `main` | `be3bdc34e72b6e0a83026798da2c280b53a7f283` |
| `koplaysport/api.git`, `main` | `be3bdc34e72b6e0a83026798da2c280b53a7f283` |
| `koplaysport/backend_dev.git`, `feat/hyrox-runtime-staging` | `47df527fd561de4120428e3a997b06f2a5d87790` |

Identical main SHAs establish identical code at that ref. They do not by themselves establish whether the two remote URLs are independent repositories or an old URL redirect.

The main/HYROX common ancestor is `240bc813bb87f85084da3d5de38b314a25d43c5f`. There are 10 commits exclusive to main and 44 exclusive to HYROX. The tip-to-tip source comparison, excluding tracked node_modules and uploads, changes 190 files (17,249 insertions, 7,533 deletions).

## Existing local work must be preserved

- `/Users/zoemohamed/project/api`: `main` at `094bc46403191dd260a0c9fa73433e28e791921b`, many tracked and untracked local changes. Its origin still uses the `api.git` URL. Do not pull/reset over it.
- `/Users/zoemohamed/project/api-reconcile-20260924`: clean `integration/reconcile-20260924` at `0c8f6c55553b2c685e5073201e4c10fe687ef0ae`; this is an older integration baseline, not latest main.
- `/Users/zoemohamed/project/api-release-20260925`: **existing unfinished merge**. HEAD `9ba602610b20fe6902e68a11215eea26563ac528`, branch `integration/release-20260925`, `MERGE_HEAD` `18d9a24ebf91f4801d5c65aadc921ac03b553e13`. No unmerged index entries remain, but the merge is not committed. There are 58 staged non-node_modules files and 7 unstaged files, overlapping into 60 distinct status entries, plus tracked dependency changes.

The unfinished integration predates these changes:

1. `47df527` — HYROX-side legacy basketball/soccer mode compatibility. Its actual Tournament schema lacks the five legacy values, and `test/tournamentLegacyModeCompatibility.test.js` is absent.
2. `9c1f206` — main-only deployment command. `deploy/koplay-deploy.sh` is absent from this candidate.
3. `35ada5c` — main chat/profile changes.
4. `be3bdc3` — additional main changes titled `working tree`.

This candidate may contain useful manual reconciliation work. It needs review and completion rather than replacement or an assumption that it already matches both current tips.

## Isolated merge feasibility

`git merge-tree --write-tree backend-main hyrox` produced 26 conflicting files: 20 content conflicts and 6 add/add conflicts. The result is not executable or suitable for deployment.

```text
app.js
docs/assessment-api.md
docs/homepage.md
src/config/authConfig.js                  [add/add]
src/controllers/adminController.js
src/controllers/authController.js
src/controllers/notificationController.js
src/jobs/notificationReminder.js
src/middleware/rateLimit.js               [add/add]
src/models/PushDelivery.js
src/models/User.js
src/routes/index.js
src/services/authService.js
src/services/chatService.js
src/services/discoveryService.js
src/services/emailService.js              [add/add]
src/services/firebaseMessagingService.js
src/services/googleAuthService.js         [add/add]
src/services/inviteService.js
src/services/leaderboardService.js
src/services/notificationService.js
src/services/pushDeliveryService.js
src/services/userService.js
test/chatRequestPush.test.js              [add/add]
test/discoveryService.test.js
test/profileOnboarding.test.js            [add/add]
```

The temporary merge output is `/tmp/koplay-backend-merge-tree-20260926.txt`. Its tree object is `7ca9dee899dc64909679a151017745109d003cfd` in `/var/folders/8_/h07qrr4n4sz36c4tvvdtj2lh0000gn/T/koplay-remote-verify-20260926-m3_mui4w`.

## Semantic review needed beyond conflict markers

- **Chat auto-merges are not clean semantically:** the generated `chatController.js` has duplicate `markRead`/`getUnreadCount` declarations and export keys, while the Chat schema has duplicate `hiddenBy` keys. These files did not receive conflict markers. Both sides implemented overlapping features independently.
- **Chat behavior:** HYROX includes join-to-host chat, tournament cards, automatic group membership, and title/source metadata. Main has independently rewritten unread/read/delete behavior. Resolving chatService conflicts must preserve intended behavior, avoid duplicate definitions, and validate the Flutter response contract.
- **Authentication:** main has login lockout, explicit new-account onboarding state, and an independent password reset service. HYROX has email OTP registration, email-change confirmation, and production OTP hardening. Picking one entire auth/config file would lose behavior from the other side; config keys and caller/service pairing must be reconciled.
- **Server bootstrap:** both sides changed body normalization, proxy settings, middleware, and job startup. The merge conflict includes the `globalLimiter` import; accepting only one side blindly can leave usage without its import or drop health/CORS/proxy handling.
- **Deploy:** main contains `koplay-deploy`, which only accepts commits in main ancestry; HYROX currently is not in main ancestry. It is not a command for integrating branches. The deployment script's private test start uses the live API settings; application startup launches database-connected background workers. Therefore `--dry-run` is a server-side startup/build rehearsal, not a purely read-only source verification. It was not executed during this check.

Read-only `node --check` passed for 14 existing candidate files: app.js, routes/index, authConfig, authController, chatController, rateLimit, Chat, User, Tournament, authService, chatService, notificationService, discoveryService, and userService. The locally available Node version was **25.2.1**, not the server's Node 24. This establishes parseability only. No application was started and no full suite was run on the dirty candidate. No duplicate chat read/unread function declarations were found in the existing candidate; the duplicate examples above belong to the fresh automatic merge tree, not this manually edited candidate.

No integration tests were run on the conflict tree, and no claim of synchronized or deployable code is made. A completed candidate must first incorporate the missing current-tip changes, resolve behavioral overlaps, pass Node 24 checks/tests, and be reviewed against the actual Flutter build and VPS configuration.
