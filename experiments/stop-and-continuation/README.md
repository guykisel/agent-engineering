# Does Stop cancel an automatic continuation?

An isolated Pi Durable and Pi Roam 1.10.0 reproduction. The assertions describe observed behavior, including the unwanted cases. Passing the tests does **not** mean every design is safe.

## Read the result without Pi

Imagine asking an assistant to stop drafting. The assistant cancels everything on its list. A timer that was about to put “continue drafting” on the list fires a moment later. Can that old task restart without a new request?

In the [first trace](boundary.jsonl), each `seen` entry corresponds to a model request. The final `true` in both `late` rows means the reminder reached a third request, even when queued reminders would have been withdrawn. In the [second trace](held.jsonl), `person` means the next input came from the simulated user rather than the automatic reminder.

**Try the question elsewhere:** pause a discretionary retry just before it joins the queue. Cancel the task, then release the retry. Observe whether work starts, not just whether the queue looked empty at cancellation. Use a harmless test double. If the system has no delayed producer or checks a cancellation token before admission, this particular failure may not apply.

## Question

An extension wants to give a task one more chance to finish. If a person intervenes, can the automated reminder still reach the model? In particular, is it sufficient to set `onAbort: "withdraw"`?

## Run

Use Node 26.15.1 and a matching local build containing `@earendil-works/{pi-durable,pi-roam,pi-ai,chord}` 1.10.0 with their dependencies. No plugin install, API key, model subscription or live session is needed. From this directory in PowerShell 7, with `$modules` set to the absolute `node_modules` directory containing `@earendil-works`:

```powershell
foreach ($name in 'boundary','held') {
    $file = (Resolve-Path "./$name.mjs").Path
    node --permission "--allow-fs-read=$modules" "--allow-fs-read=$file" $file (Join-Path $modules '@earendil-works')
    if ($LASTEXITCODE -ne 0) { throw "$name failed" }
}
```

These scripts use in-memory storage, a scripted faux provider, and the installed dist layout, not a stable package interface. Node runs with no network grant. Expected output is beside each file in JSON Lines format. Tested on Windows. Only run against trusted local packages.

## What the two scripts isolate

`boundary.mjs`: an `afterResponse` handler starts a delayed dispatch on the first normal finish. The next request is already running when the person presses Stop. A controlled gate admits a plugin-authored reminder either just before or just after Stop. In the queued case only, a fresh request follows Stop. The `seen` array records whether each model request contained the reminder.

| Admission | Stop policy | Observation |
|---|---|---|
| Already queued | Roam plugin draft default (`keep`) | Reminder was delivered alongside the fresh request. |
| Already queued | Explicit `withdraw` | Reminder was withdrawn. |
| Delayed until after Stop | Either | Reminder started a third request without fresh input. |

`held.mjs`: a different design holds the decision inside `onYield` of the originating run. A single continuation is offered, even when cancellation races the decision. With no intervention it reaches the model. A queued follow-up or steer wins instead. Aborting during the decision leaves the original input unanswered and the next request receives no reminder. The sender label here is model-visible context, not proof of a person's authority.

## Implication

Distinguish an event notification that should survive Stop from a discretionary continuation that should not. Prefer deciding within the originating run where possible. A detached dispatcher needs both withdrawal of pending reminders **and** a way to invalidate outstanding decisions before admission. A normal model response is not evidence that the same goal is still current. Neither example is a production goal manager: the one-shot check is process-local. A real implementation must handle identity, replay after restart, explicit budget and cancellation independently of the model.

The interleavings are deliberately forced. This is a mechanism test, not a frequency estimate, a test of the UI, or a claim about a particular installed third-party plugin. No permission checks, model switches or real tool calls are part of this reproduction.
