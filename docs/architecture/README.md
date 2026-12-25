# Architecture

~~~mermaid
flowchart LR
  A[Operator] --> B[Installer]
  C[External private YAML] --> B
  D[GitHub release] -->|HTTPS + pinned hash| B
  E[OS repositories] -->|APT| B
  B --> F[Restricted config]
  B --> G[systemd]
  G --> H[ViewPie]
  F --> H
  I[Test sources] -->|RTSP over TCP| H
  H --> J[libav and V4L2 decode]
  J -->|DMA-BUF where supported| K[Atomic KMS planes]
  K --> L[HDMI display]
~~~

## Control and media paths

The installer runs locally with administrator rights for package installation and service management. It exits after a short health check. It never proxies camera traffic. The service runs as the package-created viewpie account. The package supplies the systemd unit and device policy. Inspect the exact installed version with systemctl cat viewpie.

In the [upstream decoder](https://github.com/snoack/viewpie/blob/v0.1.1/src/decode.rs), RTSP is configured for TCP and hardware H.264 uses h264_v4l2m2m where available. Decoded buffers may be shared directly with display planes. The compositor commits a complete frame to the display. Software fallback remains possible. A populated screen does not establish hardware acceleration.

## State and failures

| State | Owner | Lifetime |
|---|---|---|
| Source YAML | Operator | Outside checkout, kept privately |
| Debian archive | Installer | Temporary during install |
| Installed configuration | Service user | Persists across reboot |
| Decoder buffers and frames | Kernel and player | Runtime only |
| Service diagnostics | System journal | Local retention policy |

A missing source is handled inside ViewPie. A process crash is handled by systemd. Loss of HDMI, exhausted planes, authentication failure and decoder exhaustion can leave a running service with a degraded wall. Monitor visible playback separately. A single board, power supply, display and network path are single points of failure. There is no automatic cross-device failover.
