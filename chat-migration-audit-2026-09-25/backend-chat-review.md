# Backend chat review — 2026-09-25

## Scope and evidence boundaries

This review is limited to chat and its identity, tournament membership, uploads, notification, and push dependencies. It inspected the chat controllers, services, models, routes, supporting middleware, relevant tournament join/removal code, chat documentation, and available chat tests in two checkouts:

| Checkout | Commit | Interpretation |
| --- | --- | --- |
| `/Users/zoemohamed/project/api` | `094bc46403191dd260a0c9fa73433e28e791921b` | Older canonical local checkout. Dirty working tree: 38 modified entries, 16 untracked entries, 1 deleted entry when inspected. Chat source itself was unchanged from this HEAD. |
| `/Users/zoemohamed/project/api-reconcile-20260924` | `0c8f6c55553b2c685e5073201e4c10fe687ef0ae` | Clean reconciled checkout identified by the VPS inspection as matching deployed chat source. Use this for the current backend behavior below. |

VPS access, production data counts, and deployment hash verification belong to the accompanying main audit. This reviewer did not send messages, mark production messages read, create conversations, unlock phones, change deployed code, or query production message contents. Defect demonstrations used isolated in-memory stubs against local source. No repository code was changed.

This is an Express/CommonJS/Mongoose backend, not NestJS. Routes mount directly at `/`. Mongo authentication matches `User.sessions.token`; it is an opaque stored session token, not JWT verification (`src/middleware/auth.js:8`). HTTP Bearer/raw authorization and query `token` are accepted.

## File and folder map

All paths in this section are relative to the reconciled checkout unless specified otherwise.

| Files/folders | Responsibility and migration relevance |
| --- | --- |
| `src/routes/index.js:132` | Twelve direct-chat routes, followed by seven shop-chat routes at line 502 and six group-chat routes at line 511. All require authentication. |
| `src/controllers/chatController.js` | Thin request/response handlers. Multipart field `image`; optional text. Converts page/limit with `+value || default`. |
| `src/services/chatService.js` | Direct request state machine, mutual follow gating, direct inbox, messages, read receipts, unread totals, per-viewer hiding, tournament join cards, request push. |
| `src/models/Chat.js` | Shared direct/group/listing container with membership, request state, context, last-message cache and `hiddenBy`. |
| `src/models/ChatMessage.js` | Direct/group messages with text/image/tournament types, tournament reference and `readBy`. |
| `src/controllers/groupChatController.js`, `src/services/groupChatService.js` | Tournament-group creation, membership checks and auto-join, information/inbox, text sending, read state and unread counts. |
| `src/controllers/shopChatController.js`, `src/services/shopChatService.js` | Buyer/seller listing conversation, snapshot and product card, text/image send, unread state, phone mask/unlock. |
| `src/models/ShopConversation.js`, `src/models/ShopMessage.js` | Separate shop collections. Listing IDs are strings from Rails; participant IDs are Mongo ObjectIds. |
| `src/middleware/auth.js`, `src/models/User.js` | API identity and profile field population. Chat generally selects `name username picture`; `fullname` also exists in User but is not selected by chat. |
| `src/middleware/upload.js`, `app.js:66` | Five MiB JPEG/PNG/WebP multipart storage under `uploads/chat`; random filenames; images served publicly under `/uploads`. |
| `src/middleware/rateLimit.js`, `app.js` | Global in-memory per-IP limit of 600 requests/minute; health and static files excluded. Proxy trust and CORS depend on environment. |
| `src/services/notificationService.js`, `src/models/Notification.js` | Chat notification rows and chat-tab unread counts. Chat types remain subject to the cap of three unread notifications of the same type in 24 hours. |
| `src/jobs/notificationReminder.js` | Daily reminders for unread chat requests older than three days. Does not verify whether the request was subsequently accepted/rejected. |
| `src/services/pushDeliveryService.js`, `src/services/firebaseMessagingService.js`, `src/models/PushDelivery.js` | `chat.request` native push, with `destination: chatRequests`. No ordinary direct/group/shop chat-message push event is wired. |
| `src/services/tournamentService.js:5598` | Join-request eligibility and state; accepted join auto-adds the player to group chat at line 5767. Removal/kick paths do not remove stored chat membership. |
| `src/services/liveScoreSocket.js` | Existing `/ws/live` transport carries score events, not chat messages/typing/presence. Do not assume this provides chat realtime. |
| `docs/group-chat-discover-api.md` | Group endpoint narrative and examples. Claims of impossible duplicates exceed what the schema enforces. |
| `docs/shop-chat-integration.md`, `docs/shop-chat-phone-unlock.md` | Shop contract; the integration document still says personal chat stays in Firestore, which must be reconciled with current Flutter use and current Mongo DM implementation. |
| `postman_collection/*chat*`, `postman_collection/GroupChat_Discover.postman_collection.json` | Manual API examples; not automated regression coverage or sufficient proof of deployed behavior. |
| `test/chatRequestPush.test.js` | Two tests for chat-request push enqueue data/validation. No comprehensive direct/group/shop service or route suite was found. |
| `seeder/seed-group-chat.js` | Local/manual group test setup. Do not run on production as part of analysis. |

## Current REST contract

### Direct chat — 12 routes

| Method/path | Input | Actual response/behavior |
| --- | --- | --- |
| `GET /chats` | None | Active direct chats visible to viewer. Raw chat fields plus populated `members`, `other`, `unread`, `lastMessageMine`, `lastMessageSeen`. Sorted by `updatedAt`, unpaginated. |
| `GET /chats/unread-count` | None | `{ direct, group, requests, total }`. Direct/group count unread messages; requests counts pending incoming conversations. Shop is excluded. |
| `GET /chats/requests` | None | Incoming pending chats; populated members and initiator. |
| `GET /chats/requests/sent` | None | Outgoing pending **and rejected** chats. |
| `POST /chats/start` | `targetUserId`, text and/or multipart `image` | New chat: `{ chat, message }`; existing chat: `{ message }`. Mutual follow creates active; otherwise pending. |
| `POST /chats/start-join` | `tournamentId`, optional text | Calls actual tournament join request, opens/promotes host DM to active, inserts/reuses tournament card. `{ chat, message, joinStatus, card, reused }`. |
| `GET /chats/:chatId/messages` | `page=1`, `limit=30` | `{ messages, chat }`, newest page returned in ascending order. Also marks all incoming thread messages read. Populated sender, `readByOther`, dynamic `tournamentCard`. |
| `POST /chats/:chatId/messages` | Text and/or multipart `image` | `{ message }`. Pending initiator may continue sending; pending recipient must accept. Rejected thread cannot send. Clears `hiddenBy` for all viewers. |
| `POST /chats/:chatId/read` | None | `{ success: true }`, marks all incoming messages read. |
| `POST /chats/:chatId/accept` | None | Recipient-only pending transition to active. `{ message: "request accepted" }`. |
| `POST /chats/:chatId/reject` | None | Recipient-only pending transition to rejected. `{ message: "request rejected" }`. |
| `DELETE /chats/:chatId` | None | Adds caller to `hiddenBy`, preserves messages. `{ message: "chat deleted" }`. |

State is selected at creation from mutual follows. Later mutual follow does not automatically promote an existing pending chat. A rejected chat is normally closed to send, but `start-join` intentionally reactivates an existing direct chat regardless of prior state; the target product must explicitly accept or change that exception.

Tournament cards are materialized on read from current Tournament/JoinRequest state. Fields include tournament ID/name/place/city/date/start/end/visibility/source/joinStatus, requester ID, host-view flag, request ID, and `canRespond`. Host response uses the separate tournament join-request response endpoint. Preserve references, not only the rendered card text, if importing history.

### Tournament group chat — 6 routes

| Method/path | Behavior |
| --- | --- |
| `GET /group-chat` | Existing joined active groups; `chatId`, `title`, `source`, tournament, admin, memberCount, lastMessage, unread, updatedAt. |
| `GET /group-chat/tournament/:tournamentId` | Creates group if absent and adds caller if eligible. A GET performs writes. |
| `GET /group-chat/:chatId` | Group metadata and populated members; may auto-add an eligible caller. |
| `GET /group-chat/:chatId/messages` | Page/limit history; `{ messages, pagination: { page, limit, total, pages } }`; marks all incoming messages read and may auto-join. |
| `POST /group-chat/:chatId/messages` | Text only; `{ message }`; in-app group notification to each stored other member. |
| `POST /group-chat/:chatId/read` | `{ success: true }`; may auto-join. |

Eligibility for initial entry: tournament owner OR accepted `TournamentParticipant` OR embedded `tournament.players[].userId`. Stored chat membership subsequently bypasses these checks. Group source is `discover` for public tournaments and `tournament` otherwise. Group titles come from the tournament name. Host/admin is `initiatorId`; no group role-management, membership-removal, or delete endpoint is present in this service.

### Shop chat — 7 routes

| Method/path | Behavior |
| --- | --- |
| `POST /shop/chat/start` | Client sends `listingId`, Mongo `sellerId`, listing snapshot. Buyer is authenticated caller. Returns conversation directly, 201 new / 200 existing. New conversation automatically sends product card. |
| `GET /shop/chat` | `page=1`, `limit=20`; `{ items, total, page, limit, totalPages }`, each with `myUnread`. |
| `GET /shop/chat/:id/messages` | `before=<message ObjectId>`, `limit=30`; ascending array from newest matching page. Does not mark read. |
| `POST /shop/chat/:id/message` | Text and/or multipart image, singular `message` path. Returns populated message directly, HTTP 201. |
| `POST /shop/chat/:id/read` | Resets viewer counter and adds viewer to message `readBy`; `{ message: "marked as read" }`. |
| `GET /shop/chat/:id/seller-phone` | Buyer-only; masked phone unless conversation permanently unlocked. |
| `POST /shop/chat/:id/unlock-phone` | Buyer-only; immediate unlock with no payment check. Idempotent return includes `alreadyUnlocked` when applicable. |

Shop uses its own message/conversation schema and does not participate in `/chats/unread-count`. No shop push or in-app notification creation is wired. A future unified inbox must aggregate distinct contracts deliberately.

## Persistence that must survive migration

| Collection | Fields and constraints |
| --- | --- |
| `chats` | `type` direct/group/listing; `contextType` none/tournament/listing; context ObjectId; members; initiator; active/pending/rejected; lastMessage; hiddenBy; timestamps. Nonunique indexes on members and contextType/contextId. |
| `chat_messages` | chatId; senderId; text/image/tournament type; text; imageUrl; tournamentId; readBy; timestamps. Index on chatId and compound chatId/createdAt descending. |
| `shop_conversations` | String listingId; buyer/seller ObjectIds; productSnapshot; lastMessage; Map unreadCounts; active/archived; permanent phoneUnlocked; timestamps. Unique listingId+buyerId; buyer/seller updatedAt indexes. |
| `shop_messages` | conversationId; senderId; text/product_card/image; text; productCard including orderNumber; imageUrl; readBy; timestamps. conversationId/createdAt index. |

Keep explicit source IDs or a deterministic source-to-target ID mapping for users, chats, messages, tournaments, and listings. Preserve read receipts and hidden state. Preserve pending/rejected request states separately from message history. Copy image binaries or keep compatible source URLs until the target storage migration verifies every reference. Rails listing IDs, Mongo IDs, and any Firestore IDs must not be treated as interchangeable identifiers.

## Differences between older local API and deployed mirror

| Area | Older `/api` checkout | Reconciled/deployed mirror |
| --- | --- | --- |
| Direct send/accept notification | Undefined `Notification.create` at chatService lines 98/189; writes succeed before runtime failure. | Uses imported `safeCreate`; that specific bug is fixed. |
| Delete | Any member permanently deletes chat and all messages, including group IDs via generic route. | Per-viewer hiddenBy; no hard-delete. |
| Direct inbox | Active chats of any type; no unread/seen enrichment. | Direct-only, hidden filtering, unread and receipt flags via batched aggregates. |
| API surface | 22 chat routes. | 25, adding unread-count, start-join, and explicit direct read. |
| Message types | Text/image. | Adds tournament reference/cards. |
| Native chat push | None. | New request `chat.request` push only. |
| Group onboarding | Adds eligible player upon access. | Also adds player after accepted join; exposes title/source. |
| Upload naming | User ID + timestamp + client extension. | Random hex + allowed MIME-derived extension. |
| Realtime infrastructure | No socket transport in app. | Score-only WS/SSE exists; chat remains REST. |

Do not migrate by copying the older `/api` checkout wholesale. The missing-Notification and destructive-delete defects are **not findings about current deployed chat**. Conversely, deployed improvements are not necessarily implemented in the target migration app until target code/spec proves them.

## Prioritized findings in current deployed-matching source

### High: removed tournament members retain chat access

`src/services/groupChatService.js:38` returns immediately for an ID already in `chat.members`. Read, send, mark-read and info use this helper. `tournamentService.js:593` removePlayer updates the roster/participant status but not chat members; kick at line 5777 also leaves chat members. Therefore access persists after removal and can persist after tournament deletion. Generic `/chats/:chatId` routes also only check stored membership and do not enforce direct type.

An isolated call to group `markRead` for a stored removed player returned success with zero tournament lookups. This proves the code path; no production exploit was attempted. Target acceptance tests must cover revocation across both route families and ensure current tournament permissions govern access.

### High: shop phone exposure relies on unverified listing/seller input

`src/services/shopChatService.js:40` verifies only that the supplied seller is an existing User. It trusts the caller's listing ID and snapshot and never verifies Rails listing ownership. Buyer-only `unlockPhone` at line 293 permanently unlocks the selected seller's phone without payment or seller consent check. Taken together, an authenticated caller can construct a conversation naming an arbitrary existing user as seller and use the buyer unlock flow.

This is a static authorization finding; no real user phone was requested. The target must validate the actual listing-to-seller relationship server-side, and explicitly define phone visibility/unlock entitlement. Do not carry an unverified client snapshot into an authorization decision.

### Medium: duplicate direct/group creation under concurrency

`chatService.js:29` and `groupChatService.js:97` do find-then-create without a unique pair/tournament key. `Chat.js:22` declares only nonunique indexes. `addMemberByTournament` repeats the same pattern. The group documentation's one-group guarantee is not enforced by storage. Parallel direct start was reproduced with stubs: both requests create a record.

Before import, profile duplicate direct pairs and tournament contexts; select merge policy before adding target uniqueness. Target creation should enforce unique identity atomically and retry collision outcomes. Merely sorting members in application code is insufficient.

### Medium: shop unread counters lose updates

`shopChatService.js:211` reads the full unread map, increments locally, then overwrites it; `markRead` at line 238 similarly overwrites the whole map. Two simultaneous sends reproduced recipient unread 1 after two messages. Read/send races can also overwrite the other party's counter. Use atomic increments or derive unread from authoritative read positions; tests must cover concurrency.

### Medium: read semantics can acknowledge unseen messages

Direct history at `chatService.js:377` and group history at `groupChatService.js:206` mark all incoming messages in the thread, although only one page was fetched. A message inserted after the fetch and before update is also marked read. The group comment says fetched messages, but the filter is the entire chat. Returned message documents precede the update and can show stale `readBy`.

Choose the target read rule explicitly: whole thread, fetched IDs, or a monotonic last-read message/time. Preserve compatibility only if whole-thread acknowledgement is intentional. Read-only production audits must avoid these GET history endpoints.

### Medium: direct start response shape changes when a chat already exists

`chatService.js:31` returns `sendMessage`, which only returns `{ message }`; new-chat path returns `{ chat, message }` at line 85. A caller that always expects `chat._id` will fail when reopening a thread. Target adapters/spec must normalize this or clients must recover chatId from message.chatId. Also, creation returns the original chat object before its lastMessage update.

### Medium: hide state is inconsistent across entry points

`deleteChat` at line 535 sets hiddenBy, but incoming/outgoing request lists at lines 337/351 do not filter it. Deleting a pending/rejected request therefore does not remove it from those lists. `startJoinChat` updates/inserts a tournament card without clearing hiddenBy (line 200), while ordinary send does clear it (line 112). A new join card or reused card without extra note can leave the host DM hidden. Applying generic delete to a group affects unread totals but group inbox does not filter hiddenBy, creating badge/list inconsistency.

### Medium: shop read cursor and sort are not a stable pair

`shopChatService.js:169` filters `_id < before` but sorts solely by `createdAt`. This assumes ObjectId and timestamps have identical order and has no tie-breaker. Imported records, multiple writer clocks, or matching millisecond timestamps can violate that assumption. Direct/group offset pagination likewise shifts when new messages arrive. A migrated history needs deterministic ordering and a cursor containing the chosen sort keys.

### Medium: chat notification delivery is partial and nontransactional

Chat request/message/group notifications are capped at three currently unread notifications per type per 24 hours (`notificationService.js:24`). Ordinary messages have no native push. Initial active direct creation does not send a chatMessage notification; subsequent sends do. `safeCreate` is not an exception-swallowing function: a notification write failure can make a send API fail after the message has committed, encouraging duplicate client retries.

Request push enqueue is best-effort (`chatService.js:69`), but the notification reconciliation worker only recovers follow/tournament push event types (`pushDeliveryService.js:240`); failed chat-request enqueue is not recovered through that path. These behaviors need explicit target expectations, durable event intent, and idempotent send handling.

### Additional contract and operational gaps

- Paging and body types lack consistent bounds/type validation: page/limit accept negative, fractional, and very large values; nonstring text can throw `.trim` errors. No message length contract is enforced here.
- Direct start checks target ID shape, not target user existence. Dangling users can become chat members; populated inbox code assumes member objects are non-null.
- Shop unique listing+buyer prevents duplicates but find-then-create has no duplicate-key recovery, so concurrent new starts can return an error. Creation and initial product card are not one atomic operation; the returned conversation's lastMessage can be stale.
- Files are written by upload middleware before chat membership/body validation. Failed sends can leave orphan files. Public static media is accessible to anyone who has the URL; group endpoints themselves accept only text.
- The group list counts unread with one query per chat, and group send writes one notification per stored other member. Direct inbox aggregates are batched but its list is unbounded. Expected scale should drive target pagination/fanout design.
- The tournament card helper reads accepted JoinRequest as joined even if a different removal path leaves that request accepted. Host permissions and roster status should come from a consistent source.
- Current chat profile projections select `name`, whereas newer User also has `fullname`; define display-name fallback in the target mapper.
- Shop phone unlock is free today, and product-card `orderNumber` is generated from timestamp/listing suffix. Neither represents verified payment/order authority.
- No edit, recall/delete-message, block/report, mute, typing, presence, full-history search, arbitrary user-created group, or chat-specific realtime API is implemented in these services. Treat any target UI exposing these as additional product scope until a spec defines them.

## Validation performed

1. Inspected both Git identities/status and compared chat services/models/controllers plus shared auth/upload/notification code. Reconciled checkout remained clean.
2. Ran `node --test test/chatRequestPush.test.js` in the reconciled checkout. The first run could not load `firebase-admin/app` because its local dependency installation was incomplete.
3. Re-ran with `NODE_PATH=/Users/zoemohamed/project/api/node_modules`; both existing tests passed. This validates the enqueue unit tests against borrowed local dependencies, not the complete production installation or end-to-end push delivery.
4. Ran no-file-write VM/stub demonstrations confirming stored-member authorization bypass, non-atomic direct creation, and lost shop unread update. They exercise actual local service source while replacing persistence with controlled stubs; they are not Mongo integration tests.
5. No production mutation, full suite, live chat send, or migration was performed.

## Recommended chat migration gates

Before implementing/importing, update the chat domain spec from verified deployed behavior and choose intentional changes. At minimum specify direct request state transitions; start-join exception; direct/group/shop identity and response contracts; request versus message versus shop badge counts; per-viewer hiding; read semantics; image access; tournament membership revocation; listing/seller authority; phone entitlement; message idempotency; and realtime/push expectations.

Then capture non-content production counts and structural integrity checks: chats by type/status, duplicate direct pairs/group contexts, dangling participant/message references, missing images, tournament cards/references, hiddenBy/readBy completeness, shop unread divergence, and unlocked conversations. Reconcile IDs and duplicates before applying target constraints. Define export/import verification counts, a history-order check, a cutover watermark, rollback, and the treatment of older Firestore history if the Flutter investigation shows it remains relevant.

Minimum acceptance scenarios: mutual/nonmutual request flows; accept/reject and retries; reopening existing chats; simultaneous starts/sends/read operations; removed group members denied on every endpoint; accepted join adds group; hidden threads reappear consistently; newest/older history has no duplicates/gaps; image-only/image+caption; deleted user/listing/tournament references; request/group/shop notification and badge behavior; invalid IDs/body/limits; cross-user conversation access; and server-verified phone unlock authority.
