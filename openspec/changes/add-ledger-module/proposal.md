# Add the ledger module

## Why

Organisations account for time and work in their own numbered accounts, which do not follow the way a vault is organised. A Product Owner or System Architect wants to see how much went to each account, and whether that stays within the agreed bounds, without reorganising folders around the accounts.

## What Changes

- New optional plugin `asb-ledger`, which needs only the minimal vault. Three skills:
  - `setup` adds the module and the `Ledger` note with the account tree;
  - `assign` gives a project or area its account, after consent;
  - `overview` shows the tree, what is linked to it, and what is not.
- The account tree is one table in the `Ledger` note: number, name, parent, and optionally a smallest and largest share.
- A project or area has one account in the field `ledger`. Folders below inherit it.
- With `asb-time`: a booking line carries its account in `[ledger:: …]`, the report gets a table per account with the guardrails, and the export gets a last column.

### Out of scope

- Importing an account tree from a financial or timesheet tool.
- Money, rates and budgets.
- Colours per account and a picture per account.
- Changing bookings that already exist.

## Capabilities

### New Capabilities

- `ledger`: accounts over the projects and areas of the vault.

### Modified Capabilities

- `time`: the account on a booking, in the report and in the export.

## Impact

- New: `plugins/asb-ledger/`, `shared/scripts/ledger.py`, `shared/scripts/targets.py`.
- Changed: the list of available modules, and with it a patch version of every plugin; the conventions note of `asb-core`; `asb-time`.
- Existing vaults: no change until the module is set up.
