# Design: ledger module

## Context

Accounts overlay the projects and areas. Time booked before the module existed must keep counting, and time already accounted for must not move when the vault is reorganised.

## Goals / Non-Goals

**Goals:** one readable account tree, and an account for every booking without typing it.

**Non-Goals:** bookkeeping, and any numbering scheme of an organisation.

## Decisions

- **The tree is a table in its own note, `Ledger`, in the meta folder**, with an explicit parent column, so no numbering scheme is assumed. Rejected: the tree in `Kit-Config.md`, which `docs/modules.md` named, because a table is easier to edit.
- **The default account is frontmatter (`ledger`) on a project or area note.** It is inherited from the nearest hub note above.
- **A booking stores its account on the line.** Later changes of a default then leave old time where it was. A line without one counts on the default of today.
- **A guardrail is a share of the time worked**, and an account includes the accounts below it.
- **Name resolution moves to a shared script** (`targets.py`), used by time and ledger.

## Risks / Trade-offs

- [Lines without an account move when a default changes] → `assign` says so before consent.
- [An account number on a line is not in the tree] → the report names the line.
