# Project Instructions

This file is used to collect instructions, decisions, and notes that will be added throughout the project.

## Working Rules

- Do not store secrets, passwords, or Personal Access Tokens in project files.
- Backlog items should be created in English.
- Backlog items should be created locally as Markdown files before synchronization with GitHub.
- Azure Boards synchronization should read the token from `AZURE_DEVOPS_PAT` or `~/.alm-repo/azure-devops-pat`.
- Use stable backlog IDs in file names: `EPIC-XXX`, `FEATURE-XXX`, and `US-XXX`.

## Important Decisions

- The project repository will be hosted on GitHub instead of Azure DevOps.
- The first project phase focuses on backlog creation.
- Backlog hierarchy: Epic -> Feature -> User Story.

## Tasks

- Create Epics, Features, and User Stories locally in Markdown format.
- Synchronize approved backlog items with GitHub.
- Create Azure Boards work items from local Markdown files when requested.
- Create or verify the GitHub repository before adding a remote.

## Notes

- Personal Access Tokens should be entered only in the terminal or credential prompt when required.
- Tokens must not be pasted into files, commits, logs, or documentation.
