# Tasks: Azure DevOps connector

## 1. Plugin

- [x] 1.1 `asb-connector-ado` manifest and marketplace entry; module added to `kit_contract.py`
- [x] 1.2 Script that reads a CSV export
- [x] 1.3 Hook that asks before a write tool
- [x] 1.4 Skills `setup`, `fetch`, `post`
- [x] 1.5 `backlog-note` reads the export and the connector

## 2. Documentation

- [x] 2.1 README, module list, module graph, changelogs

## 3. Checks

- [x] 3.1 Unit tests for the script and the hook; a stand-in server with invented data
- [ ] 3.2 lint-leaks, build check, OpenSpec and plugin validation
- [ ] 3.3 Trial run of the skills in a session against the stand-in
