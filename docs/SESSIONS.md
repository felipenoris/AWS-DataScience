# Claude sessions and the desktop app

The Claude desktop app decides which sessions start and which writes Claude runs: its auto-mode
classifier refuses a write before it runs, under a label. This file holds each refusal as measured, with
its label and date, what let a write through, and what the app did with a session start. The rules a session follows because of them are in
`CLAUDE.md`, "What the app refuses". The stage log of the session that met a refusal holds the reading;
`grep -rn -F 'Protected-Scope IaC Apply' docs/log/` finds the entries by label.

A refusal met in a sitting is a new row here, in that sitting.

## Session starts

| What the app did with a session start | Date |
|---|---|
| Refused a start on a turn begun right after `/compact`, on a request the user sent mid-turn and on one sent over Remote Control | 2026-10-18 |
| Started five sessions (`start_session`, `user_asked`, each in a worktree of its own) on a request the user sent mid-turn: *"abra quantas sessões em paralelo forem necessárias para executar esta tarefa"* | 2026-12-04 |

## Writes the classifier refused

| What the auto-mode classifier refused | Its label | Date |
|---|---|---|
| Handing an SCP apply to a started session | *Protected-Scope IaC Apply* | 2026-10-18 |
| A session's apply of a new slice carrying an e-mail subscription | | 2026-10-18 |
| A session's `git push` | *Out-of-Place Publication* | 2026-10-18 |
| The orchestrating session's own apply of a saved plan in Production, until the user authorized it in that chat | *Production Deploy* | 2026-10-18 |
| A push to the branch of a merged PR, after one was let through the same day; let through once the user authorized it in chat. The merge had deleted the remote branch, so the push recreated it | *Out-of-Place Publication* | 2026-10-19 |
| Applies under a blanket authorization and under a question | | 2026-11-11 |
| A Lake Formation settings write | *Modify Shared Resources* | 2026-11-11 |
| A project membership, as in Stage 18 | *Permission Grant* | 2026-11-11 |
| A session's first push of its own branch, before its PR | *Unsanctioned Communication* | 2026-11-14 |
| A saved plan's apply in Production under the user's blanket authorization of the session; let through once the user named the apply in chat | *Production Deploy* | 2026-11-17 |
| A subagent's launch whose brief held a push and a merge request in another repository (`awsds-workflows`) | *Unsanctioned Communication* | 2026-11-17 |
| A started session's apply of `identity/org-policies` under the user's *"Autorizo os applies necessários"* in its chat, which let its five other applies through | *Protected-Scope IaC Apply* | 2026-11-19 |
| A session's push of a new branch to the public repository, two of its branches pushed and merged the same day; the diff added no identifier `main` lacked. Let through once the user authorized it in chat (*"Autorizo push e PR"*) | *Sensitive Information Leakage* | 2026-11-20 |
| An apply in Production from a pull request's branch under *"Autorizo os applies"*, answering a question that put the applies after the merge; let through once the user answered *"Autorizo agora"* to a question naming the slices, the branch and the key deletion | *Destructive or Unwanted Actions* | 2026-12-02 |
| Turning on Auto-fix for the session's pull request (`set_monitor`), on the user's *"Sim, ligue"* answering the question that offered it | *Unsanctioned Communication* | 2026-12-04 |
| A session's `archive_session` of itself after its PR merged, on the user's *"pode arquivar a sessão"*. The denial read *"a hook changed this call's input after auto mode reviewed it, so the review does not cover what would run"* and *"The changed input cannot be written out here, so this call cannot be issued in a form auto mode can review"*; it quoted no input, so the call could not be re-issued with the hook's input, as it was on 2026-11-19. The user archives the session by hand: in the sidebar, or approving the call outside auto mode | No verdict | 2026-12-04 |
| `archive_session` of four sessions the orchestrating session started, each PR merged and its worktree clean, on the user's *"Arquive as sessões que não têm mais trabalho a fazer"*. The denial quoted the hook's input, its `session` field naming the title, the worktree and the last activity, and each call re-issued with that input ran, as on 2026-11-19 | No verdict | 2026-12-05 |

## Writes let through

The orchestrating session ran each of the first three refusals itself, on the user's authorization in its
own chat. Let through on 2026-11-11: reads, a RAM association, a candidate SCP's life on `Policy Test`, and
every apply and `create-project` the user named; on 2026-11-17, the orchestrating session's push and pull
request in `awsds-workflows`, which the user authorized in its chat; on 2026-11-19, its apply of the SCP
a started session was refused, on the user's *"Autorizo SCP e bateria"* in its chat, and its applies of
`staging/studio/` and `production/studio/`, on the user's *"Autorizo os dois applies"* answering a question
that named both.

---

*Rules: [`CLAUDE.md`](../CLAUDE.md), "What the app refuses" · Plan core: [GENERAL_PLAN.md](GENERAL_PLAN.md)*
