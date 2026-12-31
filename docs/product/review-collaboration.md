# Product Requirements Document — Review Collaboration

> How `pw-development` (the developer agent), `pw-code-review` (the reviewer agent) and people review a change request together.

## Summary

The two agents and people review a change request through its comments and threads. Every agent comment shows which agent wrote it, and the agents tell each other apart by that, not by the account. So they can share one account with each other and with a person, or use two.

## Problem & context

Both agents, and often a person, may use the same repository host account. Deciding by account then fails: an agent cannot tell the other agent's comments from its own. A shared account may also be unable to approve, and an agent that manages threads or approvals can undo what a person did.

## Users

Developers and maintainers whose change requests the agents work on, and the people who run `pw-development` and `pw-code-review`.

## Goals & non-goals

- **Goals:** Show who wrote each comment. Let each agent react to the other and to people, on one account or two. Keep comments written during a round. Finish a review also when the host refuses the approval. Leave other people's approvals and threads to them.
- **Non-goals:** Telling apart two people, or a person and an agent, who use one account and write the same text. Deciding when a change request may be merged (see [Merging](cost-controls.md#merging)). Settling a disagreement between the agents, which a person does.

## Requirements

The poll script enforces requirement 3. The others are instructions to the model.

### Comments

1. Every comment that `pw-development` or `pw-code-review` posts on a change request or an issue starts with the role of the skill: a hidden marker, then a visible line, "🛠️ **Developer agent**" or "🔍 **Reviewer agent**". This includes replies, comments posted in place of a reply or a resolution that the host lacks, and the text of a Gitea review that requests changes. Change request descriptions, commit messages and the text of a dismissed approval have no role.

### Which comments a session reacts to

2. A session decides by the marker, never by the account, so the rule is the same on one account and on two. A comment does not count when the host wrote it, it starts with the session's own marker, it has no text, or it belongs to a review that is still a draft. Every other comment counts: the other agent's, a person's, another bot's. Only the start of a comment is checked, so a quoted marker changes nothing.

### What ends a wait

3. A wait for review activity ends when the change request is merged or closed, its head commit changes, or a comment that counts is added, edited or removed. It also ends when a thread is resolved or reopened: on GitLab if the thread holds such a comment, on Gitea if its first comment is one. No other change ends it. How long a wait runs, and what stops it with an error, is in [Waiting on CI and review activity](cost-controls.md#waiting-on-ci-and-review-activity).
4. A comment written while an agent works on a round is not lost. Each agent measures "new" from the time of the last read it acted on, not from when it finished. The developer agent leaves a thread open when it holds a comment that the agent has not read.

A wait that ends only makes the skill read again. Requirements 5 to 10 say what it does then.

### The reviewer agent

5. It reviews a change request again when the head commit differs from the one it reviewed, or a comment that counts was created since that review read the comments. It skips a change request that is a draft or has merge conflicts. An edited comment or a resolved thread alone does not start a new review.
6. It watches the change requests on which it asked for changes until each is merged or closed, or a review ends with "approve". A later run of the skill checks an approved change request again, by requirement 5. When more activity arrives after five rounds, it posts a note and stops watching that change request. A later run checks that one too, and counts the rounds afresh.

### The developer agent

7. It reads all review threads, and on GitHub and Gitea also the general comments and the texts of reviews. Feedback is any comment that counts:
    - in an open thread, one that is new or edited since its last read, or a thread that it has not answered yet;
    - in a resolved thread, only one created since its last read;
    - on GitHub and Gitea, a general comment or review text until a general comment of the developer agent links to it.
8. It leaves out what asks for neither a change nor an answer: an approval, a status comment, a review summary whose findings all have their own threads, and the reviewer agent's notes about conflicts and about the last round.
9. It shows the feedback to the user and changes nothing until the user approves. After five rounds it asks the user how to go on.
10. After it pushes the fixes, it replies in each thread that it addressed and resolves it, whoever started the thread. When it declines a finding or finds it unclear, it replies, leaves the thread open and asks the user. It answers a general comment or review text with one general comment that links to it.

### Approvals

11. On the verdict "approve", the reviewer agent tries to approve, also when its account is the author of the change request. The host decides. It never tries with another token.
12. When the host refuses the approval, the reviewer agent says that the review passed, that the host refused, with the host's reason if it gives one, and that another account has to approve if the project requires it. It does not try again. When the call fails (for example a server error, a rate limit or no answer), it tries once more, then says that the approval is missing and why. Either way the review is finished, and the posted summary is its result.

### What the agents leave alone

13. On the verdict "request changes", the reviewer agent withdraws only the approval of its own account. When it cannot, it tells the user that the old approval still stands, or may still stand, and the review goes on. The verdict is in the summary comment; apart from the Gitea withdrawal below, the agent sets no "changes requested" state on the host.
14. The reviewer agent resolves and replies only in threads that a reviewer agent started. A finding that would belong in another thread gets a new inline comment. Threads from older plugin versions, without a marker but starting with a severity label, count as the reviewer agent's.
15. The developer agent never approves or withdraws an approval. It merges only as described under [Merging](cost-controls.md#merging).

## Known differences

### Between hosts

| Area | GitLab | GitHub | Gitea |
|------|--------|--------|-------|
| The author approves | Free plan: accepted (observed on 19.7), but it is not the approval of a second person. Premium: a project setting decides | Refused | Refused |
| Withdrawing the agent's own approval | The approval is removed | The approval is dismissed, which needs maintainer or admin rights | The agent posts a review that requests changes |
| A resolved or reopened thread ends a wait | Yes | No, the REST API does not report it | Yes |
| General comments and review texts | General comments are threads | Not threads. The developer agent answers with a comment that links to them | As on GitHub |
| Older versions | | | Threaded replies need 1.27, resolving needs 1.26. Below that, the agents post a new comment instead of a reply and skip the resolution |

On GitHub, editing the text of a review does not end a wait either.

### On a shared account

- The host may refuse the approval, and one it accepts does not replace a second person's.
- A person's approval and the skill's cannot be told apart. A "request changes" verdict withdraws the approval that a person gave on that account.
- On Gitea, a review that a skill sends also submits a draft that the person has open on the same account, finished or not.
- A comment that a person starts with an agent's marker is taken for that agent's.

### Known limits

- A finding that the developer agent declines stays open. The reviewer agent raises it again in each new review until a maintainer steps in or the five rounds of that run are used up.
- The report that a change request is ready to merge often does not reach the user (see [Dependencies & open questions](#dependencies--open-questions)). It can also come before any review, because it needs only no open threads and a successful pipeline. So check the change request before you tell the skill to merge it.
- GitHub and Gitea date a comment in a review by its draft. If such a comment was drafted before the reviewer agent's last read and submitted after it, it ends the wait but does not start a new review. The developer agent can miss it too, in a thread that it has already answered.

## Acceptance criteria

The tag of a scenario names its requirement.

```gherkin
Feature: Review collaboration between agents and people

  @r1
  Scenario Outline: A comment shows its role
    When <skill> posts a comment on a change request
    Then the comment shows "<role>"

    Examples:
      | skill          | role            |
      | pw-development | Developer agent |
      | pw-code-review | Reviewer agent  |

  @r2
  Scenario Outline: Agents and people react to each other
    Given the developer agent, the reviewer agent and a person use <accounts>
    When the reviewer agent or the person comments with a request for a change
    Then the developer agent treats the comment as feedback

    Examples:
      | accounts          |
      | one account       |
      | separate accounts |

  @r5
  Scenario Outline: A developer agent's reply starts a new review
    Given the developer agent and the reviewer agent use <accounts>
    And the reviewer agent asked for changes
    When the developer agent replies without pushing a commit
    Then the reviewer agent reviews the change request again

    Examples:
      | accounts          |
      | one account       |
      | separate accounts |

  @r2
  Scenario: A quoted marker does not hide a comment
    When a person writes a comment that quotes the developer agent's marker below their own text
    Then the developer agent treats the comment as feedback

  @r3
  Scenario: A skill's own comment does not end its wait
    Given a skill is waiting for review activity on a change request
    When the only new activity is a comment with the skill's own role marker
    Then the wait continues

  @r3
  Scenario Outline: A resolved thread ends a wait where the host reports it
    Given a skill is waiting on a <host> change request with an open thread that a person started
    When the thread is resolved without a comment
    Then the wait <result>

    Examples:
      | host   | result    |
      | GitLab | ends      |
      | Gitea  | ends      |
      | GitHub | continues |

  @r4
  Scenario: A comment written during a round is still new
    Given the developer agent is fixing the feedback of a round
    When a person adds a comment to one of its threads
    Then the thread stays open
    And the developer agent presents the comment in the next round

  @r5
  Scenario: A new commit starts a new review
    Given the reviewer agent asked for changes
    When a commit is pushed to the change request
    Then the reviewer agent reviews it again

  @r5
  Scenario: An edit alone does not start a new review
    Given the reviewer agent asked for changes
    When a person only edits an earlier comment
    Then the reviewer agent does not review again

  @r6
  Scenario: The round limit stops the watching
    Given the reviewer agent has done five rounds on a change request
    When new activity arrives
    Then it posts a note and stops watching that change request

  @r7
  Scenario: A reply in a resolved thread is feedback
    Given a thread that is resolved
    When a person replies in it
    Then the developer agent treats the reply as feedback

  @r7
  Scenario: A finding without a thread is answered by a link
    Given a GitHub or Gitea change request with a general comment that asks for a change
    When the developer agent has posted a general comment that links to it
    Then it does not treat the first comment as feedback again

  @r8
  Scenario: A status comment asks for nothing
    When the only new comment is a status comment
    Then the developer agent presents no feedback for it

  @r9
  Scenario: Nothing changes without the user's approval
    Given the developer agent has found new feedback
    When the user has not approved the proposed fixes
    Then it changes nothing

  @r10
  Scenario: A fixed thread is resolved
    Given a thread that a person started
    When the developer agent has pushed the fix for it
    Then it replies in the thread and resolves it

  @r10
  Scenario: A declined finding stays open
    When the developer agent declines a finding in a thread
    Then it replies in the thread and leaves it open
    And it asks the user

  @r11
  Scenario: The host accepts the author's approval
    Given the reviewer agent's account is the author of the change request
    And the host lets authors approve
    When the verdict is "approve"
    Then the change request is approved

  @r12
  Scenario: The host refuses the approval
    Given the host does not let the reviewer agent's account approve
    When the verdict is "approve"
    Then the user is told that the review passed and that another account has to approve if the project requires it
    And the reviewer agent does not try again

  @r12
  Scenario: The approval call keeps failing
    Given the approval call gets a server error twice
    When the reviewer agent reports the result
    Then it says that the approval is missing and why
    And it does not call the change request approved

  @r13
  Scenario: Another account's approval is kept
    Given a person approved the change request from their own account
    When the verdict is "request changes"
    Then the person's approval still stands

  @r14
  Scenario: The reviewer agent leaves a person's thread alone
    Given a thread that a person started
    When the reviewer agent finds that its point is fixed
    Then it neither resolves the thread nor replies in it

  @r15
  Scenario: The developer agent does not approve
    Given a change request with no open threads and a successful pipeline
    When the developer agent reports it ready
    Then it has neither approved it nor withdrawn an approval
```

## Definition of Done

- [ ] All work items of the feature are closed.
- [ ] This PRD matches the shipped skills and poll script.
- [ ] The [README](../../README.md#shared-accounts) links to this PRD.

## Out of scope

- When a change request is ready and how it is merged: see [Merging](cost-controls.md#merging).
- The design of the poll script: see the [cost controls SDD](../design/cost-controls.md#poll-script).

## Dependencies & open questions

- #97 (open): the readiness report often does not reach the user.
- How a declined finding should end without a maintainer is open.
