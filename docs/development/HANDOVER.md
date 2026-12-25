# Maintainer handover

Start with the [design decisions](../design.md). Follow the flow in install.py from config and system_check through fetch and deploy. The package owns service definition and media handling. The project owns package pins, local validation and acceptance criteria.

The pilot has reached live playback. Consult the [deployment log](DEPLOYMENT_LOG.md) before scheduling any downtime. Prioritize cooling and frame presentation measurements. Keep site inputs external. Reproduce faults with synthetic media and document package versions, board generation and observed behavior without exporting local identifiers.
