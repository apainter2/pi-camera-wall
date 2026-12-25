# Project status

Pilot candidate. Source includes the native package installer, checksum pins, synthetic configuration, operating guides and offline regression tests. Archive digests and Debian control metadata were checked for both architectures. The installer has no fleet management or automatic update mechanism.

The arm64 pilot ran on Trixie with six simultaneous hardware-decoded H.264 feeds and active KMS presentation. See [deployment evidence](DEPLOYMENT_LOG.md). A soft temperature limit and skipped presentation frames warrant follow-up. The armhf package has not been tested on hardware.

The unattended warm reboot passed. The service started automatically and all six feeds returned to hardware decode and active presentation. No manual start or configuration repair was needed.

A second arm64 Trixie viewer passed the initial six-feed hardware decoding and HDMI presentation checks and recovered automatically after a warm reboot. HDMI standby recovery on the second unit remains untested.

Production sign-off remains pending. Verify cold power-on with the display off, physical aspect ratio, monitor and network recovery, thermal behavior, rollback and sustained playback against [acceptance](../acceptance.md).
