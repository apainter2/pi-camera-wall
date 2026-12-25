# Security review

Scope covers installer source, upstream Debian packaging, external configuration, example assets and publication checks. This is a source and design review. It does not certify runtime isolation, third-party code or a deployed network.

| Threat | Control | Residual risk and action |
|---|---|---|
| Privileged installation from a modified checkout | Use a trusted revision and isolated Python mode. Pinned archive hashes and package metadata are checked before APT. | A modified installer can replace its own pins. Review changes and upstream provenance independently. |
| Untrusted configuration | Reject final symlinks on input, unrestricted modes, wrong owner, oversize and placeholder files. Avoid shell interpolation. | Basic marker checks do not validate YAML or destination hosts. Review all destinations before use. |
| Credential disclosure | Keep real data outside Git. Restrict installed YAML to the service account. Pass paths only. | Local administrators, the player and backups can read secrets. Protect staging copies and inspect logs locally. |
| Camera traffic intercepted | Restrict source access to authorized viewers and use viewer-only accounts. | RTSP over TCP does not provide confidentiality. Use isolated networks or verified secure transport when required. |
| Malformed media or compromised viewer | Use supported distro libraries, dedicated service identity and upstream service hardening. | Decoder and DRM device access remain sensitive. Patch the OS and release regularly. |
| Playback failure hidden by a live process | Check PID stability and report decoder handles. | A frozen or black tile can pass. Observe actual motion, recovery and reboot. |
| Accidental release of private files | Separate deployment files, default-deny Git ignore patterns, local pattern scan, manual review. | Pattern checks miss arbitrary names, encoded values and images. Review every staged asset and run a separate secrets scanner. |

## Review results and limitations

The [pinned player](https://github.com/snoack/viewpie/blob/v0.1.1/src/main.rs) includes a full stream address in its first decoder announcement. The installer adds a systemd drop-in before deploying live feeds. Bash replaces itself with the player, passing standard error through unbuffered sed to redact RTSP and RTSPS addresses. A journal filter drops remaining messages containing either scheme. The main process remains the player. Review this override on every upgrade because it specifies the exact startup command.

This control cannot remove past records or hide labels, addresses printed without a scheme or credentials written separately. Keep the journal private. Verify the filter after startup using aggregate counts only. The override remains after package removal and must be reviewed before reuse.

The install path does not need inbound application ports, camera discovery or a persistent privileged daemon. Network administration and account policies are outside scope. The upstream package owns its configuration directory. Do not run maintenance on a suspected compromised host. Reimage from trusted media. APT actions and interrupted writes are not fully reversible. The temporary replacement file assumes the usual single filesystem under /etc.

Before production, inspect systemctl cat viewpie and systemd-analyze security viewpie locally. Verify user, group, device access, file permissions, logging and any local overrides. Review service restart limits, network egress and physical access. Repeat after changes. Never publish raw output.
