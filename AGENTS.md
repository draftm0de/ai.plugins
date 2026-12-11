# Development rules

Read SCOPE.md before changing anything. Clarify missing or contradictory requirements; never infer them from existing
files. Preserve unrelated edits.

Use `make check` and `make verify` for read-only checks. Do not change scope to hide implementation gaps. Never read
private workspaces, credentials or ignored personal data. Do not install tools, commit, push or publish without the
corresponding authorization.

`.plugins/plugin-manager/make.mk` and `.plugins/plugin-manager/tools/` come from the Plugin Manager, which replaces
them: change nothing there.

Imports for Claude Code (other hosts read the files named above as text):

@SCOPE.md
