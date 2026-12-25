# Design decisions

## D1 · Native package and stock OS multimedia libraries

Use the upstream Debian package and distro libav packages. This avoids carrying a custom FFmpeg build and permits distro security updates. Package hashes cover the ViewPie binary archive only. APT dependency versions can change. Record versions locally when reproducing a fault.

## D2 · Choose a player before building one

| Option | Strength | Limitation for this target |
|---|---|---|
| [ViewPie](https://github.com/snoack/viewpie) | Direct KMS, grouped updates, hardware decoder path and reconnects | Square spans and device-specific plane limits |
| [PiMonitor](https://github.com/tozred/Pi-CCTV-Monitor) | Pixel rectangles and mpv supervision | Its README suggests two to three streams on Pi 3 |
| Custom GStreamer service | Full control of decoder and viewport handling | Owns DRM arbitration, buffer lifetime and retry logic |
| Upstream mosaic | Only one local decode | Adds server dependency, composition latency and a common failure domain |

Choose ViewPie for the pilot. Revisit if native grid geometry cannot match the panel, or if simultaneous rendering fails despite successful decode. Upstream throughput reports are not acceptance measurements.

## D3 · Site data stays external

Use an operator-supplied file rather than embedding an inventory in a privileged program. Keep a synthetic four-source example. No hostname management, static addressing, account provisioning or remote fleet deployment is necessary for playback.

## D4 · Conservative change control

Refuse an unknown existing configuration or different ViewPie version. Stage bytes separately before replacing the file. Preserve previous bytes for startup recovery. This protects the common fresh-install path. It does not make package changes transactional. Upgrades are separate reviewed changes, with physical media rollback available.
