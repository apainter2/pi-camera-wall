# Troubleshooting

| Symptom | Check | Next step |
|---|---|---|
| Preflight rejects board or release | Board model, OS codename and package architecture | Boot the intended stock Lite image. Do not bypass the check. |
| No decoder or DRM card | Inspect /sys/class/video4linux and /dev/dri | Confirm the full KMS driver and distribution kernel. Do not copy legacy boot settings. |
| Package hash mismatch | Check release tag, asset name and architecture | Discard the file. Verify upstream provenance before changing a pin. |
| Dependency solver fails | Check APT sources and clock | Use matching Trixie repositories. Avoid mixing distribution releases. |
| Service exits immediately | Read sudo journalctl -u viewpie -n 40 locally | Check indentation, names, grid spans and mode. Restore the previous file. |
| Active service, blank display | HDMI connection, display input, KMS ownership | Use one display and stock Lite without another compositor. Power-cycle the monitor. |
| One missing tile | Source availability, codec, session quota | Validate one authorized substream privately and retest. |
| High CPU or lag | Actual source resolution and rate, decoder handles, power flags | Reduce test source load and compare one stream with the full wall. |
| Clipped or stretched edges | Display aspect and overscan | Use test patterns, native scaling and a supported mode. |

Escalate with only the package version, generic symptom and synthetic reproduction. Keep raw logs and pictures private.
