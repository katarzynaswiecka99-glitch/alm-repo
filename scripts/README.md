# Scripts

## Sync a Markdown Backlog Item to Azure Boards

Create a User Story from a local Markdown file:

```bash
python3 scripts/sync_ado_work_item.py backlog/user-stories/US-001-test-backlog-synchronization.md --type "User Story"
```

Preview the payload without creating a work item:

```bash
python3 scripts/sync_ado_work_item.py backlog/user-stories/US-001-test-backlog-synchronization.md --type "User Story" --dry-run
```

The script reads the token from `AZURE_DEVOPS_PAT` or from `~/.alm-repo/azure-devops-pat`.

The token must have Azure DevOps Work Items read/write access. Do not commit tokens or paste them into project files.
