# Git Identity Migration ? Completed

Date:2026-12-08 (Asia/Bangkok). Owner explicitly approved the prepared history
rewrite after reviewing its impact. Target author/committer/tagger identity:
`ngotuna23a <235090213+ngotuna23a@users.noreply.github.com>`.
Repository-local name/email already configured accordingly for future commits.

## Result

PASS:12 existing commits rewritten in an isolated mirror; author/committer/tagger
normalized. All trees, messages, dates and parent topology preserved. No source,
application behavior, database schema/data, provider config or feature changes.
No new feature/documentation commit was created. Publication used an atomic,
three-ref push with an exact old-SHA force-with-lease for each ref; remote values
were checked before and after. No unconditional force or mirror push.

| Ref | Previous object | Current object |
|---|---|---|
| refs/heads/fix/v1.0.0-portfolio-hardening | `d130a6c533a66c7b26de1eda374ab5a7fabda23c` | `85ab3bacabc98202a34436449562c3303cd4d5a5` |
| refs/heads/main | `8d938195124659a2d8973aa86c96fce7abdf4925` | `26d650634441e91869551ad0a3845cab8bf63f91` |
| refs/tags/v1.0.0 | `f59ecc33f023a89d4399d53c6a48c7d71c06c82d` | `709fb051672dc79ca7388f87026961d8bbb09a0e` |

Annotated tag v1.0.0 peels to26d650634441e91869551ad0a3845cab8bf63f91.
GitHub release name/tag remain v1.0.0; the release page commit link now points
to that exact main SHA. No release deletion/recreation or note rewrite occurred.

## Verification

| Check | Actual result |
|---|---|
| Remote branches/tag/peeled tag |PASS, exact objects match prepared map |
| All12 commit identities and tagger |PASS, current name/noreply |
| Current GitHub main list |PASS,12 mapped commits, current account links;0 retired-account profile links |
| Commit trees/messages/dates/topology |PASS for all12 pairs; Git fsck PASS |
| Main hosted CI |[PASS47989883986](https://github.com/ngotuna23a/AiTicketManager/actions/runs/47989883986), exact26d6506, backend/frontend jobs |
| Feature hosted CI |[PASS47989884396](https://github.com/ngotuna23a/AiTicketManager/actions/runs/47989884396), exact85ab3ba, backend/frontend jobs |
| Push actor |ngotuna23a on both new run pages |
| Local synchronization |main/origin main/current v2 baseline match new main; fix local/origin match new feature; local tag agrees |
| Dirty v2 preservation |All76 safe original dirty-file hashes and index byte-identical across ref transaction; Owner template size/mtime unchanged |
| Secrets/Owner data |No private env/key/Owner DB read or modification, no Live request |
| Backups |Original remote and local bundles created/verified; full SHA map retained |

Public API quota returned403 (remaining0), and browser helper could not start.
CI and account attribution were instead verified from fresh public GitHub HTML
including exact commit hyperlinks and Status Success on each new run page;
no token/key was read. These hosted checks cover unchanged published v1 content,
not the uncommitted v2 implementation. No local app tests were rerun for this
metadata-only operation; previous v2 results remain historical evidence for the
same working source. PROGRESS/HANDOFF and this report were updated locally after
preservation verification and are not included in the rewritten published trees.

## Baseline compatibility and limits

Older baseline SHA in reports is intentionally retained. Resolve through the
mapping below; source content remains identical for each old/new pair. This
prevents silently relabeling old CI/review evidence as runs at a new SHA.
External clones/review references need this map when switching to current history.
GitHub read-only refs/pull/1/head, historic Actions, cached or direct old-commit
links and local backup/reflog objects can still retain old identities. Current
branch/tag history is normalized; this is not erasure of historical records.
No old PR or workflow run was deleted. No v2 code was pushed.

## Full commit map

| Previous SHA | Current SHA | Subject |
|---|---|---|
| `66d0394bd8db25249fbc54f953a5e8d2dcc6d668` | `f070a606a481be2a2af5b7992becb9612eef6024` | docs: define project scope, requirements, and system design |
| `be7b4d18ba72c5d0f0e11aced0bcc9dd7448d312` | `fc384dc53d5174d1daf7702f3141266b1bd98b48` | feat(backend): implement ticket APIs and AI classification adapters |
| `23273fb9035827d8c0f83398e7317c34670fbdc8` | `cff2a9eac2f9f0ed19ba8a2bcaadd6f83bf17eb4` | feat(frontend): add support workspace, dashboard, and ticket controls |
| `8681778e6cb3040b9d4cc4b7747bb0850889dd32` | `b7df03fd591ddf19a698af3dcfa635888a672bc9` | test: cover API contracts, AI safeguards, and browser workflows |
| `ba76921532ff88c00f4222eb5d84ea959dff24c8` | `a1bb24bba895cb67b685838f093e220a262123b7` | docs: publish enhancement reviews, test evidence, and portfolio handoff |
| `3785a23d89017122ba52dcf525c1989dff0f6f07` | `bd79e4b27a5ec48529cb71a0475740fa7264e193` | docs: record verified GitHub delivery |
| `2b61ce154a3fc047a4d46440845447e31bbe6b2b` | `acc11fc240edb871f05a8a41a11c63e5c9ae6bea` | fix: preserve signed-64 ticket identifiers and prevent new-db ID reuse |
| `1fbe6e6ec1bf2cba23404428c3cb56b9dd3ebb98` | `4176fa8e3c130dc5bdd1ce18d293cdfc9b18edc7` | ci: add offline checks and reproducible portfolio tooling |
| `13b91d1f18a3b5ca07e3a8338fb4787ad78ba3e4` | `07b01300a4ddcdc5b9a9f460327183ac81e6d14f` | docs: prepare portfolio review packet and add MIT license |
| `735e3cf59a9c93a77e0f94984d969ed7a4bab204` | `1429386be0e8716f3083acd9da1aad7e9be9ad13` | fix: remediate mock quality and evaluation report safeguards |
| `d130a6c533a66c7b26de1eda374ab5a7fabda23c` | `85ab3bacabc98202a34436449562c3303cd4d5a5` | docs: finalize v1 offline release evidence and handoff |
| `8d938195124659a2d8973aa86c96fce7abdf4925` | `26d650634441e91869551ad0a3845cab8bf63f91` | Merge reviewed v1.0.0 Offline MVP release (#1) |

## Recovery evidence / current gate

Ignored directory: artifacts/git-identity-remap-20261208-owner1/.
remote-before.bundle and local-before.bundle retain original references; the
rewrite-plan.json includes the remote backup SHA256 and per-commit proofs.
local-before.json retains safe file hashes/index and only metadata for the
excluded Owner template. push-result.json, remote-refs-after.txt,
local-sync-result.json, hosted-ci-evidence.json and public-pages-evidence.json
record the execution. No sensitive runtime/database/browser artifacts are for Git.

No further history rollback/rewrite or publication is implied. Current project
stage remains **V2.0 Final Implementation Review Gate**; separate approval is
needed for v2 commit/push or any Live verification.
