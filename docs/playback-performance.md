# Temperature and playback measurements

## What the counters mean

The [Pi 3B+ soft limit](https://www.raspberrypi.com/documentation/computers/config_txt.html#temp_soft_limit) defaults to 60 °C. It reduces the available peak clock from 1.4 to 1.2 GHz. A firmware temperature flag does not mean the video decoder stopped. The governor can request a higher clock than the actual ARM clock. Check both and distinguish current flags from historical ones with the [firmware reference](https://www.raspberrypi.com/documentation/computers/os.html#get_throttled).

[ViewPie 0.1.1](https://github.com/snoack/viewpie/blob/v0.1.1/src/main.rs) counts generations of published frames. Each display update uses the newest frame available. If several frames arrived between updates, intermediate generations count as skipped. A skip does not establish an H.264 decode failure or a lost network packet. Steady commits can coexist with uneven media arrival or decode completion.

## Repeatable comparison

With the display on, keep feeds, source rates, network path and display refresh constant. Let the system warm up. Use the actual number of static, independently decoded viewports. For the four-source example run from the repository root:

~~~sh
sudo python3 -I scripts/playback.py --feeds 4 --seconds 130
~~~

The tool reads the current service invocation and temperature and firmware counters. It changes no settings. A single display with a distinct feed per viewport and ten-second ViewPie reports is required. It reports aggregate results only. If the player restarts, a counter resets, the journal misses reports or a viewport is absent, investigate before comparing runs. The error field is the largest reported cumulative counter, not an interval delta.

The first complete report anchors cumulative counters. For each later report multiply the reported sum of decode rates by elapsed monotonic seconds. Divide the total increase in skip counters by that estimated frame count. Rates are rounded, so this is an estimate. A single measurement cannot identify the cause.

For a cooling trial, compare at least three equal windows after settling, change only airflow, then repeat at similar ambient temperature. Keep the case vents clear and avoid stacking the board on a heat source. Power down before opening an enclosure or fitting a heatsink or fan. Avoid raising the firmware temperature limit to clear a warning. Compare thermal samples and frame skips independently. A cooler board without smoother presentation calls for a separate look at stream timing.

Keep raw logs private. Record aggregate results, method, negative findings and restoration checks in the [deployment log](development/DEPLOYMENT_LOG.md).
