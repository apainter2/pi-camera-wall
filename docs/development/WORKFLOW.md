# Development workflow

Update the [deployment log](DEPLOYMENT_LOG.md) after each pilot session. Include the action, evidence, outcome, any failure and the recovery decision. Remove deployment identifiers and use only synthetic examples. Mark pending physical checks explicitly. Do not paste unfiltered command output.

Make small branches from main. Use synthetic fixtures and mocked package and service operations. Run checks before staging and again from a clean checkout. CI runs Python tests and the publication scanner. Review new file types explicitly. A green pipeline does not authorize deployment.

Separate installer changes from package upgrades so regressions can be isolated. Record the upstream tag, test conditions and any missing hardware evidence. Preserve project-only attribution in exported history.
