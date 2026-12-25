# Migration decision

## Why leave the old system?

[Debian 10 LTS ended on 30 June 2024](https://www.debian.org/News/2024/20240615). That date describes the Debian base and does not establish the support period of every downstream package. Continuing with the old image would tie network-facing media parsing to obsolete libraries and make a clean rebuild harder.

[Anonymousdog/DisplayCameras](https://github.com/Anonymousdog/displaycameras) manages processes, layout and recovery. Its rendering path depends on [OMXPlayer](https://github.com/popcornmix/omxplayer), whose upstream describes its OpenMAX dependency as deprecated. Copying the shell scripts onto a current image does not restore the old display API. Keeping old firmware settings to retain it would also undermine the move to full KMS.

## What changes

| Prior responsibility | Replacement | How to check |
|---|---|---|
| Shell arrays of stream URLs | External ViewPie YAML | Compare ordered names privately |
| OMXPlayer for each window | FFmpeg/libav and V4L2 M2M | Verify H.264 input and open decoder devices |
| Firmware overlays and pixel endpoints | Atomic DRM/KMS planes with grid spans | Compare edge alignment on a test pattern |
| Scheduled repair job | Per-feed reconnect and systemd process restart | Disconnect a test source and verify recovery |
| Manually assembled image | Reviewed installer and pinned package | Repeat on a second clean card |

The custom work is deployment, validation and operational guidance. ViewPie owns media playback. This keeps decoder maintenance upstream.

## Cutover

Inventory source codecs, display modes and rotation privately. Keep an offline, tested copy of the original medium. Build another card from [current official images](https://www.raspberrypi.com/software/operating-systems/). Verify one source and then the full set. Check connection limits before running two viewers at once. Switch one display at a time. Use the [acceptance gates](acceptance.md) before retiring any fallback. Keep legacy firmware overrides and old binaries off the new card.
