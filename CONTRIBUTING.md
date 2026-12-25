# Contributing

Start from a clean branch. Keep deployment data outside the checkout. Use only the fictional endpoints in examples. Do not introduce dependencies, device permissions or inbound services without an explicit design review.

~~~sh
python3 -B scripts/check.py
python3 -B -m unittest discover -s tests -v
git diff --cached --check
~~~

Use Linux for the permissions test. Explain the user-visible change, alternatives, test evidence and rollback in the merge request. Follow [the workflow](docs/development/WORKFLOW.md).
