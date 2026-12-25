# Dotfiles under contention

**The check to borrow:** when two individually valid edits interact, test the combined result against a requirement that spans both. You can try this with [a print proof](../../docs/decision-clinic.md) instead of software.

**The implementation here:** Git keeps separate proposals. Chezmoi copies configuration between a source directory and the files applications use. For writers sharing one live destination, this guide recommends one deployer at a time. Independent destinations do not need a shared deployment lock. A single writer can still make two incompatible edits.

An agent raises the minimum worker count from 1 to 8. Another lowers the maximum from 10 to 4. Each proposal is valid. Git merges them without a conflict. The resulting pool must run at least eight jobs and at most four. Neither a clean merge nor a successful TOML parse can tell you whether this is a usable configuration.

This note and offline exercise are for teams considering how to manage concurrent edits to plain files tracked with Git and chezmoi. They are not a deployment script or permission to change a managed machine. Use only approved software and synthetic inputs for a trial. No dotfiles repository, user identity or remote account is needed.

## See the failure before changing the workflow

Review `replay.py` first. From this directory, run `python -I replay.py` (or `python3 -I replay.py` with the same prerequisites). Requires Python 3.11+, Git with `merge-tree --write-tree` (2.38+) and chezmoi on PATH. No pip packages. The script has no input paths. It creates throwaway directories, overrides Git configuration and home paths for child processes, gives chezmoi an empty config and separate state, and permits only local file transport for Git. The pushes are to a temporary bare repository. It does not read or install your real configs. Use trusted executables; this is not a security sandbox.

Tested on Windows with Python 3.12.9, Git 2.56.1.windows.2 and chezmoi 2.75.0. The [Linux workflow](../../.github/workflows/check.yml) also runs this example with chezmoi 2.75.0. Do not assume other versions behave identically. Expect two version lines, then:

```text
REPRODUCED: verify passes after the uncommitted source change disappears
PASS: overlapping edits give a reviewable conflict; all three originals survive
PASS: clean TOML merges distinguish invalid 8..4 from valid 3..4
PASS: second non-fast-forward push refused; both commits still available
PASS: merge-tree previews the same invalid result before changing either checkout
```

The first line describes a loss in disposable data. A nonzero exit is a failed expectation or setup error, not proof of data loss. If a newer version protects against the overwrite, inspect the changed behavior before updating the expectation. The exercise forces specific orderings; it does not measure incident frequency or prove race freedom.

## Diagnose before choosing a merge tool

| Symptom | What happened | First response |
|---|---|---|
| An edit vanished, yet `chezmoi verify` passes | Current live bytes agree with current target; previous intent is not checked. | Stop writing. Preserve versions and consult commits, local editor history or backups. Git cannot restore bytes it never saw. |
| My commit contains someone else's files | Writers shared an index. | Give each independent proposal its own Git worktree and branch. |
| A push failed after someone else landed | The proposal was based on an older remote tip. | Keep both commits. Fetch, compare and retest the combined candidate. Do not force. |
| Conflict markers appear | Changes overlap textually. | Compare both sides with the common ancestor; keep the reason for each change. |
| The merge is clean but a tool behaves differently | Order, precedence, defaults or constraints interact. | Test effective behavior, not just syntax. |
| Only a particular machine keeps producing conflicts | Local paths, secrets, generated output or policy overrides may be mixed into shared state. | Identify which values should vary. Use native overrides first, then explicit templates when justified. |

## Minimal working agreement

1. **Choose a direction.** For ordinary managed files, write proposals in the source repository. `chezmoi source-path <live-file>` identifies the mapping. `apply` writes toward the live home. `re-add` writes back toward source. `re-add` is not a merge. Keep unattended bulk synchronization away from shared work. If a program rewrites its own config, decide explicitly whether the program or the repository owns it.
2. **Give each independent proposal its own branch and index.** Start from a known reviewed commit. `git worktree add --no-track -b <unique-branch> <absent-sibling> <base-sha>` creates a separate working directory. Worktrees still share refs, Git configuration and the same real home. A worktree lock prevents ordinary removal, not simultaneous edits. When two proposals require a decision about the same rule, agree on one owner instead of writing competing policies.
3. **Test away from home.** Commands in a linked worktree can still select the default chezmoi source. Use explicit source, destination, configuration, cache and state paths. Inspect scripts, externals, hooks, templates and secret integrations before rendering; a temporary destination is not isolation for executable content. Do not point the exercise at a real repository.
4. **Integrate without changing live files.** Preserve both commits. `git merge-tree --write-tree <latest> <proposal>` previews integration with a real common ancestor. Capture the exit status: 0 means textual success, 1 means conflict, other errors require diagnosis. Preview writes Git objects but not the index or working tree. Review the actual proposed merge too. Check a behavior that crosses the changed settings, such as `minimum <= maximum`. In the example no unique correct repair follows from the files; determine which requirement is binding. A valid 3..4 control is not automatically the desired policy.
5. **Publish only the reviewed revision** through the authorized integration path. A normal non-force push protects branch history against a divergent update, not against bad semantics. A moved base invalidates affected checks. A remote branch update is not a deployment.
6. **One deployer per shared home.** Use an existing single-writer mechanism or a short exclusive OS lock shared by all cooperating deployers. Under it, recheck the old and new commit IDs, clean source/index, and each affected destination against the last deployed bytes. Stop on unexpected changes. Advance only to the reviewed revision. Check again before applying exact paths. Verify the result, then release. Keep unrelated edits untouched. Two clones using different locks do not coordinate. A lock cannot protect against an application or editor that ignores it; stop those writers during a sensitive update. Multi-file apply is not a transaction.

## If both live and source changed

Preserve both privately **before** any pull, apply, re-add, checkout or reset. For a plain one-to-one text file, identify the actual last deployed version. It is not necessarily the current local or remote branch. For templates use the old rendered output as a comparison point and port the intended change into the template. Never commit decrypted content or secrets.

For plain text, work only on copies in a private scratch location. With a known common ancestor, `git merge-file -p --diff3 proposed-copy last-deployed-copy live-copy` emits a proposed result without altering its inputs. Output can contain secrets; do not send it to shared logs. The exercise captures raw bytes directly instead of relying on shell redirection. Check the exit code and inspect the result; **without `-p` the command edits the first file**. If the base is unknown, do not invent one. Reconstruct intent from evidence.

After an interrupted deployment, classify each destination as old, new or neither. Leave new files alone, finish only verified old files during exclusive access, and preserve any third version for reconciliation. On failure, do not roll back unrelated work.

## Small pilot, not a new platform

Try the exercise first, then use one low-risk approved configuration category. Record whether both intentions survived, unrelated state stayed intact and an operator had to intervene. Separate textual conflicts, silent overwrites, rejected stale pushes and invalid combined behavior. A reduction in conflict markers alone could mean more lost edits. Add a structural merge tool only if repeated incidents involve the same syntax problem and a replay shows it preserves intent. Keep intentional policy disagreements visible.

References: [chezmoi daily operations](https://www.chezmoi.io/user-guide/daily-operations/), [re-add](https://www.chezmoi.io/reference/commands/re-add/), [verify](https://www.chezmoi.io/reference/commands/verify/), [Git worktrees](https://git-scm.com/docs/git-worktree), [merge-tree](https://git-scm.com/docs/git-merge-tree), [merge-file](https://git-scm.com/docs/git-merge-file).
