# Release checklist

- Review upstream release notes, dependencies and any security advisories. Match each armhf and arm64 asset to its published SHA-256 and inspect package metadata before updating the pin.
- Run the tests and publication checks in a fresh Linux checkout. Review staged diffs, commit identity, all history intended for export, generated archives and image metadata. Run Gitleaks with redaction. Treat any hit as a blocker until investigated.
- Test a clean install, repeat installation, existing custom file refusal, failed startup and recovery. Record the [hardware gates](acceptance.md) separately.
- Update changelog and status. Include known regressions and rollback requirements. Build an archive from tracked files only. Publish only after a separate visibility and licensing decision.
