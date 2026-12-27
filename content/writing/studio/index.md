+++
title = "Studio: A Workshop for Coding Agents"
description = "Six tools for deciding, editing, executing, explaining, and publishing agent work without losing ownership."
date = 2026-11-25T12:00:00-08:00
draft = false
essay_visual = "studio"
+++

Suppose an agent sends a merge request to GitHub and loses its connection before receiving the response. A failed request and a successful merge with a lost response can look identical from the terminal. Starting the operation again is not a sound recovery strategy.

The same problem appears in less dramatic forms. I have a specification open in Neovim while an agent makes another revision. Two workers need separate checkouts. A patch passes its tests, but a reviewer can't tell why the author chose that implementation. In each case, a new conversation is a poor place to reconstruct the state.

> A patch is only one artifact. The decision behind it, the evidence that it works, and the feedback that follows still need owners.

[Studio](https://github.com/lanej/studio) has grown from my coding-agent customizations into six tools in one repository. Indie is the agent I work with. Copydesk, Producer, Stagehand, OneSheet, and Publisher address different parts of the work around it.

## One repository, separate responsibilities

Studio now ships as one collection rather than a set of separately maintained repositories. The [collection architecture](https://github.com/lanej/studio/blob/f24402aebe3d8c20bc396ec99d0bec5846ae48f1/docs/architecture.md) preserves independent component commands and explicit contracts. I can use Indie without running Producer, or allocate a worktree with Stagehand without involving a coding agent.

The distinction is about authority as much as implementation. A worktree manager shouldn't choose what deserves to run. An editor adapter shouldn't approve its own specification. A tool that publishes a PR shouldn't quietly decide its result has been accepted.

{{< studio-system >}}

The components share a repository and release process, not an undifferentiated runtime. Indie submits managed work over Producer's private control socket; Stagehand exposes a CLI with structured output; Copydesk uses a versioned editor protocol. Publisher has its own delivery API. OneSheet is an optional command-line tool.

## Indie: from conversation to approved work {data-studio-role="Indie"}

[Indie](https://github.com/lanej/studio/tree/main/indie) is the interactive coding agent, built on Pi. Ordinary coding can happen in the session itself. For work that needs more durable decisions, Morris brings [Socrates](/writing/socrates/) into the session so that an investigation can become a specification with assessed properties, a work graph and explicit delivery choices.

The specification stays inspectable as the conversation changes. An unanswered scope question doesn't have to survive by being repeated in a prompt. I can revise the document directly and inspect the proposed tasks before approving anything.

{{< ui-capture id="studio-specification" file="studio-specification.png" mobile="studio-specification-mobile.webp" number="01 / Indie" title="Specification, in context" alt="An earlier Studio terminal lists open scope and harmony questions, partial verification and risk assessments, and the dependency graph for proposed work." caption="An earlier native terminal capture of the planning surface, now part of Indie. Open properties and the work graph stay visible beside the conversation." >}}

Approval is a separate operation. Morris records the revision and delivery policy a person approved; Producer admits the corresponding work through its control API. [Beads](https://github.com/steveyegge/beads) preserves task identities and dependencies. It does not decide whether a specification is good.

{{< ui-capture id="studio-approval" file="studio-plan.png" mobile="studio-plan-mobile.webp" number="02 / Indie" title="Review before dispatch" alt="An earlier Studio approval view shows an event-export task graph, local notes on hold, and two proposed pull requests sharing the event schema." caption="An earlier representative planning fixture shows where dependencies and delivery choices become explicit before execution." >}}

## Producer and Stagehand: follow one change {data-studio-role="Producer"}

Return to the interrupted-operation example. Once the plan is approved, [Producer](https://github.com/lanej/studio/tree/main/producer) can select ready tasks, start an attempt, and retain implementation, verification and reviewer evidence. The execution control API can remain available independently of the scheduler.

[Stagehand](https://github.com/lanej/studio/tree/main/stagehand) owns the checkout rather than the task. It allocates, protects and inventories isolated Git worktrees and handles explicit cleanup. A second attempt shouldn't silently inherit the first attempt's files. Keeping workspace ownership separate from scheduling also makes Stagehand useful outside the managed workflow.

The worker can implement a recovery path and produce passing tests. A review still needs to establish whether the tests actually exercise the ambiguous case, whether the implementation matches the approved decision, and whether the code is understandable.

## OneSheet: make the change inspectable {data-studio-role="OneSheet"}

The artifact a reviewer needs is not always another summary. For the recovery example, a compact diagram showing a request, the unknown outcome, and reconciliation against the external record would make the important behavior easier to inspect than a list of edited files.

[OneSheet](https://github.com/lanej/studio/tree/main/one-sheet) is Studio's optional static change-evidence and diagram tool. It lets an agent author a focused, source-linked explanation and render it for review. The explanation comes from the agent; the tool makes the evidence inspectable. It does not establish that the implementation is correct or replace verification. Publication still belongs to Publisher.

## Publisher: review has a return address {data-studio-role="Publisher"}

[Publisher](https://github.com/lanej/studio/tree/main/publisher) owns GitHub PR delivery, observations of checks and reviews, and guarded operations. The dashboard puts deliveries needing intervention ahead of routine progress. A selected delivery exposes what is known, what needs attention and the next safe action. A plan that requires manual merge should still require manual merge.

{{< ui-capture id="publisher-attention" file="publisher-attention.png" mobile="publisher-attention-mobile.webp" number="03 / Publisher" title="The Attention dashboard" alt="Publisher’s Attention view shows an unconfirmed merge and directs the operator to reconcile the saved operation in Activity." caption="The selected delivery explains what needs attention and what evidence is already known. Earlier native dashboard capture in the palette now called Headland, using illustrative records." >}}

The activity view makes the distinction in the opening example visible: requesting an operation is not the same as knowing its result. When GitHub's answer is uncertain, Publisher retains the saved request and its evidence. The next action is reconciliation, not another unqualified merge attempt.

{{< ui-capture id="publisher-activity" file="publisher-activity.png" mobile="publisher-activity-mobile.webp" number="04 / Publisher" title="An inspectable activity trail" alt="Publisher’s Activity view shows the saved merge request, the time of the last evidence, and the shortcut for reconciling GitHub’s uncertain response." caption="Publisher retains the requested merge and the latest evidence from GitHub. Reconcile checks the saved operation before another attempt. Earlier native capture." >}}

GitHub is the external record. Results and review feedback can return to the owning Indie conversation instead of requiring me to remember which session produced a change.

## Copydesk keeps editing in Neovim {#neovim-stays-where-editing-happens data-studio-role="Copydesk"}

[Copydesk](https://github.com/lanej/studio/tree/main/copydesk) came from a specific friction: I wanted to discuss a specification in the agent session but edit the document in Neovim. A chat transcript is useful for decisions; it is a poor substitute for text objects, selections, buffers and diffs.

With the editor bridge, Indie keeps authority over the planning document while Neovim handles editing. Saving a buffer submits a revision-checked change. Selecting lines and adding a comment sends feedback to the owning conversation, even if the selection contains unsaved edits. When revisions diverge, the local text must remain available for comparison rather than being overwritten.

That boundary is useful beyond Indie. The editor integration doesn't need to know how its host schedules tasks, stores approvals or runs its model.

{{< ui-capture id="copydesk-neovim" file="copydesk-neovim.png" mobile="copydesk-neovim-mobile.webp" number="05 / Copydesk" title="Comment directly on a selection" alt="Copydesk shows two selected lines in an unsaved Neovim specification and a comment ready to send with Enter or cancel with Escape." caption="Selection feedback, including unsaved text, can be composed beside the relevant lines and sent back to the owning session. Earlier native editor capture." >}}

## Passing is not the final pass

Coding agents have become good at reaching a working result. A passing check still tells me relatively little about whether another person will want to maintain the code.

I want to separate three questions: does the change work, can someone understand it, and is it fast enough? A deliberate readability review should examine names, control flow, abstractions and whether the implementation is larger than the problem. Performance comes after we know which behavior and structure we intend to keep. Studio supports independent review and retains its evidence; the appropriate checks and delivery policy still depend on the task.

The aim is to make substantial agent work easier to start, inspect, interrupt, revise and finish without losing who decided what or why. The [Studio documentation](https://github.com/lanej/studio#readme) covers installation and the independently usable components.
