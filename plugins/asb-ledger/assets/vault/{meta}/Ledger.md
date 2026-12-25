---
{{kit:field:title}}: "Ledger"
{{kit:field:type}}: {{kit:value:type:reference}}
{{kit:field:status}}: {{kit:value:status:active}}
{{kit:field:up}}: "[[{{kit:folder:meta}}]]"
{{kit:field:created}}: {{kit:today}}
{{kit:field:updated}}: {{kit:today}}
{{kit:field:tags}}:
  - {{kit:field:type}}/{{kit:value:type:reference}}
  - meta
---

# Ledger

> [!abstract] The accounts your work is booked to
> One row per account. A project or area gets its account in the field `ledger`; the folders below it inherit it.

## Accounts

| Account | Name | Parent | Min | Max |
|---|---|---|---|---|

- **Parent** is the number of the account above, or empty.
- **Min** and **Max** are the smallest and largest share of the time you work that should go to the account, as a percentage, or empty. An account includes the accounts below it.
