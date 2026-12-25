# Deployment log

This is a public-safe engineering record. Keep device identifiers, names, network addresses, endpoints, keys, raw command output, captured frames and deployment files outside version control. Record both unsuccessful and successful attempts. Use [acceptance](../acceptance.md) to decide when the pilot is ready.

## 2026-12-24 · Baseline and recovery preparation

| Stage | Observation | Decision |
|---|---|---|
| Discovery | Two legacy viewers ran Raspbian Buster, DisplayCameras and OMXPlayer. Their layout files matched. The outputs used different aspect ratios. | Keep a second display available during the pilot. Verify geometry independently. |
| Legacy playback | Hardware decoder allocations indicated H.264. Source frame rates and dimensions were not measured. | Verify actual decoder activity and frame delivery after migration. |
| Thermal check | The pilot reported a current soft temperature limit. The standby viewer had a historical flag. | Check power, airflow and temperature during the new build and soak. |
| Recovery | Archived six legacy files covering the layout, player settings, service, launcher, scheduled repair and boot configuration. Verified archive integrity. Captured private reference images of both outputs. | File-level recovery only. No complete system image was made by the project. |
| Package review | Verified both ViewPie 0.1.1 release hashes and Debian metadata. Tested synthetic examples and mocked installation paths on Linux. | Use the pinned native package and keep live inputs external. |
| Publication | Privacy and secret scans passed before the initial push. Corrected commit attribution without changing the tree. The operator reported restoring the branch rule. | Use normal fast-forward updates for subsequent work. |

## 2026-12-24 · Fresh-card pilot

The operator reported a clean OS installation. Strict SSH validation rejected the old host identity, as expected after reimaging. A second key read returned the same new fingerprint. Keep the previous trust record intact until independent validation. No camera data was sent during discovery.

### Target verification and preflight

- The operator confirmed the new host fingerprint independently from the console. A separate pinned host record was used. Key authentication succeeded.
- The pilot uses Raspberry Pi OS Lite Trixie arm64 with a 6.18 series kernel. This differs from the proposed 32-bit trial. Continue with arm64 because it has a matching release and the kernel exposes the hardware decoder and DRM card.
- Baseline thermal flags were clear. HDMI advertised both native and widescreen modes. Raspberry Pi builds of the required libav packages were available from APT.
- Transferred only the installer and one private wall configuration. Verified directory mode 0700 and file modes 0600. The on-device dry run passed. The initial noninteractive administrator check required local authorization. No package installation was attempted in this step.

### Installation and playback verification

The operator completed local authorization. The staged installer matched the reviewed source. Package verification, APT simulation and installation succeeded on arm64. APT reported 114 new packages including dependencies, with no removals or upgrades. ViewPie 0.1.1-1 used Raspberry Pi libav 7.1.6. The deployed file matched the staged input and had mode 0600 under the service identity. The service was enabled and running. No changes were made to the standby display.

**Privacy finding.** Review of the pinned source showed that the first decoder announcement embeds the stream address. Installed a service-specific stderr redactor and journal filter before the first live start. Verified the loaded override, redacted messages and zero RTSP URLs in the sampled invocation. Incorporated this change in the installer for subsequent deployments. The initial publication check flagged punctuation in a synthetic test literal. Separated fixture data from the message and reran the checks without relaxing the scanner.

**Hardware evidence.** All six independent H.264 sources explicitly announced hardware decoding. No software path was observed. The process held six handles to the kernel video decoder. DRM state showed six active video rectangles matching the intended positions in addition to the base plane. The negotiated display mode was progressive full HD at 60 Hz. Per-viewport presentation counters advanced. This verifies delivery to the display subsystem. The physical panel still needs visual review.

**Measurement.** Discarded the first ten-second warm-up window. Over the next six ten-second windows, the sources below were grouped by input cadence to avoid retaining operational labels or ordering.

| Input group | Streams | Mean decoded fps per stream | Mean presented fps per stream | Decoder errors |
|---|---:|---:|---:|---:|
| Higher-resolution source | 1 | 24.07 | 23.32 | 0 |
| Standard substreams | 4 | 30.00–30.03 | 29.42–29.68 | 0 |
| Lower-rate substream | 1 | 15.02 | 14.97 | 0 |

The player reported some skipped presentations on every stream. Skips increased by 3 to 44 frames per stream during the measured minute. There were no automatic restarts. The process averaged about 13% of one core since startup and used about 42 MiB resident memory. The soft thermal limit was active during installation and playback near 61 degrees Celsius. No undervoltage flags appeared in that sample. Causality between heat and presentation skips is unproven.

**Next checks.** Review airflow, repeat the measurements after cooling, and validate physical aspect ratio. Schedule cold boot, source failure, HDMI standby and the full soak separately. No live outage was induced for this verification. Six Linux repository tests and nine offline private-kit tests passed. These are local results, separate from hosted CI.

### Operator display confirmation and follow-up

The operator confirmed the picture fills the entire screen at the selected mode. Retain that mode. This confirms coverage but does not by itself measure aspect distortion or edge cropping. At the two-minute check every feed still reported hardware decoding and active presentation, with six decoder handles, zero decoder errors, zero service restarts and no unredacted RTSP addresses detected in the invocation. Presentation skips and the active soft temperature limit persisted.

### Pre-reboot baseline

At 177 seconds of service uptime, automatic startup was enabled. All six feeds remained on hardware with advancing viewport counters, no decoder errors and no service restarts. CPU averaged 12.3% of one core and resident memory was about 42 MiB. The soft limit remained active at 61.8 °C. The next gate is an attended reboot followed by comparison with this baseline. A reboot has not been performed.

## 2026-12-24 · Unattended warm reboot — passed

**Scope.** Rebooted only the pilot after verifying its hostname, boot identity, active player and enabled unit. SSH was briefly unavailable during restart. Reconnected with the pinned host key and confirmed the kernel boot identity changed. The service came up through systemd without a manual start or a configuration change. The standby viewer was untouched.

**Timing.** The wall clock synchronized during startup, so the table uses monotonic time from the new kernel boot. The presentation time is the first periodic report, not the exact first visible frame.

| Event | Seconds from boot |
|---|---:|
| Network online target reached | 32.74 |
| ViewPie active | 32.76 |
| First feed reported hardware decoding | 36.18 |
| All six feeds reported hardware decoding | 37.19 |
| All six viewports reported a positive presentation rate | 44.95 |

**Evidence.** All sources reported hardware decoding within 4.5 seconds of network readiness. Checked the new invocation for per-source decode announcements, open decoder handles and independent viewport counters. The initial DRM check showed the base plane while the feeds connected. The following check showed six video planes plus the base, matching the intended layout at 1080p60. The service remained enabled. There was no software decoder announcement or unredacted RTSP URL in the sampled invocation.

**First minute after warm-up.** Excluded the first ten-second reporting period, then compared six consecutive ten-second periods. All six decoder handles remained open at the final sample. Each viewport advanced in every interval. The service reported zero decoder errors and zero restarts. CPU averaged 11.4% of one core since startup and resident memory was about 40 MiB.

| Group | Streams | Mean decoded fps per stream | Mean presented fps per stream |
|---|---:|---:|---:|
| Higher-resolution source | 1 | 24.03 | 23.03 |
| Standard substreams | 4 | 29.98–30.00 | 28.82–29.42 |
| Lower-rate substream | 1 | 15.02 | 14.93 |

The soft thermal limit remained active at 63.4 °C. Presentation skips increased by 5 to 74 frames per stream during the measured minute. These findings warrant cooling and sustained playback checks. This pass covers a warm reboot with the display attached. Cold power-on, standby recovery and long-duration stability remain untested.

## 2026-12-24 · Thermal and presentation investigation

**Baseline diagnosis.** The stock governor was ondemand. At an active soft-limit sample the requested ceiling was 1.4 GHz and the measured ARM clock was about 1.2 GHz. This matches the firmware's documented behavior. Ethernet reported full duplex, zero interface errors or drops, no local TCP retransmissions or receive-queue drops at the initial check. Some out-of-order TCP segments were present. These counters cannot rule out timing variation upstream. A brief CPU spike from login-related services subsided within seconds. The installed player version matched the latest published upstream release checked during this session.

**Method.** Read the service invocation's monotonic ten-second reports and cumulative presentation counters. Counted only differences between full reports inside each test window. Monitored CPU frequency requests, firmware readings, temperature and process CPU time. Kept all six hardware feeds, display mode and source settings constant. Changes used temporary kernel controls with restoration in a finally block. No firmware edits or service restarts were requested. See [measurement guide](../playback-performance.md).

**Natural variation.** The 120 seconds preceding the controlled baseline showed 640 skips, about 3.35% of estimated decoded frames. The next baseline was materially lower without changing the player. Avoid claiming a tuning win from a single short run.

| Policy | Complete report span | Mean / peak temperature °C | Player CPU, one core | Skips | Estimated skip rate |
|---|---:|---:|---:|---:|---:|
| Stock ondemand | 60 s | 63.4 / 65.0 | 11.5% | 205 | 2.15% |
| Temporary schedutil | 90 s | 64.1 / 65.5 | 13.8% | 241 | 1.68% |
| Temporary 900 MHz ceiling | 100 s | 63.6 / 64.5 | 12.5% | 312 | 1.96% |
| Restored default | 60 s | 63.6 / 64.5 | 12.3% | 166 | 1.74% |

**Decision.** The final default run came within 0.06 percentage points of the lowest recorded skip rate. The trials do not justify a persistent policy change. Verified restoration of the original governor and ceiling, with no player restart. Further thermal investigation is deferred.

**Presentation analysis.** Across 62 consecutive ten-second intervals, the display reported 60.0 commits per second throughout. All six hardware decoders maintained their expected average cadence with zero reported errors in the comparison runs. Using 12 or more skips per viewport per ten seconds as an exploratory threshold, 13 intervals had a spike on exactly one viewport and only one had spikes on three or more. In the worst interval two viewports accounted for 81 of 98 skips. This pattern points toward uneven frame delivery or decode completion on individual feeds. The evidence does not isolate a network, source or player cause.

**Next playback check.** Compare timing on the affected substreams against a stable reference using the same player and display. Keep production URLs private. No camera, source, network or display settings were changed. Added a read-only aggregate playback diagnostic and regression tests covering cumulative deltas, partial reports and counter resets.

## 2026-12-25 · Second viewer deployment

Verified the reimaged unit's SSH fingerprint independently before transferring the private configuration. Validated the staged installer against the reviewed source, then ran the on-device dry run. The fresh arm64 Trixie installation used the pinned ViewPie 0.1.1-1 package and Raspberry Pi libav 7.1.6. APT simulation showed 114 new packages including dependencies, with no removals or upgrades. The deployment succeeded and the service is active and enabled. The installed configuration matched the staged copy and was restricted to mode 0600. The journal filter was active, with zero unredacted RTSP URLs found in the sampled invocation.

All six H.264 feeds independently announced hardware decoding. The process held six decoder device handles. No software decoding announcements appeared. KMS showed six correctly placed video planes plus the base plane at 1080p60. Each viewport reported a positive frame rate in every sampled interval.

| Source group | Streams | Mean decoded FPS per stream | Mean presented FPS per stream |
|---|---:|---:|---:|
| Higher-resolution | 1 | 24.02 | 22.42 |
| Standard substreams | 4 | 29.75–30.00 | 27.02–28.48 |
| Lower-rate | 1 | 15.03 | 14.87 |

After discarding the first two reports, measured six complete intervals spanning 60.1 seconds. Display commits held at 60.0 per second. Decoder errors and service restarts remained at zero. The player reported 629 skipped presentations across all viewports, about 6.6% of estimated decoded frames in the measured interval. CPU averaged 11.7% of one core since service startup and resident memory was approximately 43 MiB. The final sample reported 56.4 °C and clear firmware throttle flags.

Eight Linux repository tests passed. The second unit's reboot and HDMI standby recovery were outside this verification. The first viewer stayed online during the deployment.

## 2026-12-25 · Second viewer warm reboot and configuration snapshot

Confirmed that the second viewer entered a new boot session and systemd started ViewPie automatically. Network-online was reached 31.96 seconds after boot and ViewPie entered the active state at 31.97 seconds. All six H.264 feeds announced hardware decoding by 36.20 seconds. The first periodic report showing positive presentation rates on all six viewports occurred at 44.01 seconds. These timings use the boot's monotonic clock. The output negotiated 1080p60 with six video planes plus the base plane.

Over six complete ten-second intervals after warm-up, all feeds continued decoding and presenting frames. Six V4L2 decoder handles were open. The invocation recorded zero decoder errors, service restarts, software decode announcements and unredacted RTSP URLs. Display commits held at 60.0 per second. The player reported 925 skipped presentations across all viewports, about 9.7% of estimated decoded frames over the minute. One viewport accounted for 400 of those skips. Hardware decoding and automatic startup passed. The short observation leaves presentation variation and TV standby recovery open.

Verified both deployed ViewPie files against their archived private copies. Their shared geometry and playback mode are recorded in the [sanitized configuration snapshot](../../examples/six-feed-wall.example.yaml). The first viewer stayed online throughout.
