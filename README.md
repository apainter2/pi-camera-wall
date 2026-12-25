<img src="logo.png" width="96" height="96" alt="Pi Camera Wall logo">

# Pi Camera Wall

Deploy a dedicated RTSP monitor on Raspberry Pi OS Lite with [ViewPie](https://github.com/snoack/viewpie/tree/v0.1.1). A small Python installer checks the target, verifies the selected Debian package, installs a private configuration and checks service startup. ViewPie handles playback and reconnection.

## Why we rebuilt

The original viewers ran Raspberry Pi OS Buster with DisplayCameras and OMXPlayer. Debian 10 Buster reached the end of Debian Long Term Support on 30 June 2024. Staying on that base would leave the viewers reliant on ageing system and media libraries. [Debian's Buster end-of-support announcement](https://www.debian.org/News/2024/20240615)

The legacy playback stack no longer has a supported path on current Raspberry Pi OS. DisplayCameras relies on OMXPlayer for hardware decoding and display overlays. OMXPlayer has been deprecated since 2020 and depends on the old OpenMAX stack. Raspberry Pi ended OMXPlayer support with Bullseye, and the original DisplayCameras setup does not work as shipped on Trixie Lite. [DisplayCameras upstream](https://github.com/Anonymousdog/displaycameras) · [OMXPlayer deprecation notice](https://github.com/popcornmix/omxplayer#deprecation-warning) · [Raspberry Pi migration guide](https://pip-assets.raspberrypi.com/categories/1261-transitioning/documents/RP-003467-WP-1-Transitioning%20from%20Buster%20to%20Bullseye.pdf#page=18)

We rebuilt on Raspberry Pi OS Lite Trixie to return to a supported OS and chose ViewPie to preserve the RTSP camera wall, hardware H.264 decoding and unattended startup. ViewPie uses FFmpeg/libav and V4L2 for decoding, DRM/KMS for HDMI output, and reconnects dropped feeds. We verified that both Pi 3B+ viewers start automatically after a warm reboot and hardware-decode all six feeds. [Migration details](docs/migration.md) · [Deployment evidence](docs/development/DEPLOYMENT_LOG.md)

## Example layouts

These illustrations use synthetic test patterns and fictional feed names.

### Four feeds

An equal 2×2 grid. See the [four-feed example configuration](examples/wall.example.yaml).

![Four fictional camera feeds in an equal two-by-two grid](docs/screenshots/example.svg)

### Six feeds

One large tile for the main view and five smaller tiles. See the [six-feed example configuration](examples/six-feed-wall.example.yaml).

![Six fictional camera feeds with a large tile at upper left and five smaller tiles](docs/screenshots/example-six.svg)

### Nine feeds

Nine equally sized tiles fill a 3×3 grid. Nine-feed playback has not been tested on our Pi 3B+ viewers.

![Nine fictional camera feeds in a full three-by-three grid](docs/screenshots/example-nine.svg)

## Before you start

Target a Raspberry Pi 3B+ with Raspberry Pi OS Lite Trixie, armhf or arm64, wired networking and an HDMI display. Start with one H.264 substream. The arm64 pilot verified simultaneous hardware decoding and presentation on six feeds. Performance depends on source resolution, frame rate and available display planes. Longer-term acceptance is pending.

See [Installation](docs/installation.md) for the complete procedure. Use an external, operator-owned configuration. The [example](examples/wall.example.yaml) is deliberately non-routable.

~~~sh
sudo python3 -I install.py --config "$HOME/wall.yaml" --dry-run
sudo python3 -I install.py --config "$HOME/wall.yaml"
~~~

The driver and package checks target a fresh card. There is no desktop, discovery service, recording subsystem or web dashboard in this project.

## Documentation

| Task | Guide |
|---|---|
| Understand why the old stack is being retired | [Migration decision](docs/migration.md) |
| Review components and trust boundaries | [Architecture](docs/architecture/README.md) · [Design decisions](docs/design.md) |
| Prepare the wall | [Installation](docs/installation.md) · [Configuration](docs/configuration.md) |
| Run and recover | [Operations](docs/operations.md) · [Troubleshooting](docs/troubleshooting.md) |
| Measure heat and display skips | [Playback performance](docs/playback-performance.md) |
| Assess risk | [Security policy](SECURITY.md) · [Technical review](docs/security-review.md) |
| Test and release | [Acceptance](docs/acceptance.md) · [Release checklist](docs/release-checklist.md) |
| Follow the pilot | [Deployment log](docs/development/DEPLOYMENT_LOG.md) |
| Continue development | [Contributing](CONTRIBUTING.md) · [Status](docs/development/PROJECT_STATUS.md) · [Handover](docs/development/HANDOVER.md) · [Roadmap](docs/development/ROADMAP.md) · [Workflow](docs/development/WORKFLOW.md) · [Changes](CHANGELOG.md) |

Keep real streams, deployment inventories, backups and site images outside the checkout. Never attach operational material to an issue. No redistribution licence for original project code has been selected. Upstream software retains its own terms.
