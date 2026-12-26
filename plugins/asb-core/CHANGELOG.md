# Changelog

## 0.2.17 (2026-12-25)

- In GitHub Copilot the skills now take the folder you opened as the vault, not the assistant's own session folder.
- Shared code for reading bookings added; no change in behaviour.

## 0.2.16 (2026-12-25)

- Works in GitHub Copilot: each skill says how to find its folders when the plugin variables are not filled in.
- The Obsidian CLI guard answers with a JSON refusal, so that Copilot shows the reason too.
- `setup` names the Copilot command to install another module.

## 0.2.15 (2026-12-25)

- Shared code of the connectors added; no change in behaviour.

## 0.2.14 (2026-12-25)

- Shared scripts: the Confluence connector is a known module, with the write rule and the write log of the connectors.

## 0.2.13 (2026-12-25)

- Updated shared files (calendar connector).

## 0.2.12 (2026-12-25)

- Updated shared scripts: switching a module or role on also sets `updated` in Kit-Config.

## 0.2.11 (2026-12-25)

- The `ledger` field in the conventions, with the ledger module.
- Updated shared scripts.

## 0.2.10 (2026-12-24)

- Naming row for the PI note in the conventions, with the pi-cadence module.
- Updated shared scripts.

## 0.2.9 (2026-12-24)

- `setup` names Folder Notes also when there is nothing to create.

## 0.2.8 (2026-12-24)

- `setup` recommends the Obsidian community plugin Folder Notes, which stays optional.

## 0.2.7 (2026-12-24)

- A skill asks for consent in plain text below its full proposal, not with a question dialog that can hide it.

## 0.2.6 (2026-12-24)

- `new-note` no longer creates an empty meeting note: it points to `/asb-meetings:process`.

## 0.2.5 (2026-12-24)

- The Conventions row for booking fields includes `about`.

## 0.2.4 (2026-12-24)

- Workflow: says which skills write without asking.
- `new-note` points meeting notes to the meetings module.

## 0.2.3 (2026-12-24)

- Time module support: a Conventions row for the booking fields when that module is on.

## 0.2.2 (2026-12-24)

- Meetings module support: `meeting` type value, and Conventions rows when that module is on.

## 0.2.1 (2026-12-24)

- Setup shows the plan before it writes anything, `Kit-Config.md` included.
- `scaffold.py plan` previews roles, a module or a new configuration without writing.

## 0.2.0 (2026-12-24)

- Journal module support: `journal` type values, and Home/Conventions rows when the journal is on.
- Optional `markers` in the configuration and a `{{kit:marker:…}}` placeholder.

## 0.1.0 (2026-11-22)

- First version.
