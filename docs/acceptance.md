# Proposed hardware acceptance

Use authorized test feeds and a spare card. Record test conditions and results privately. Mark an unavailable test pending rather than inferring success.

| Test | Proposed pass condition |
|---|---|
| First boot | All expected tiles move within 60 seconds of network and HDMI readiness |
| Hardware decode | Confirm H.264 caps and decoder use per active source. Compare device handles with one and then multiple streams. Observe CPU and delivered frame cadence. |
| Geometry | All test borders and circles are visible and undistorted |
| Single-source loss | Other tiles continue. Failed tile clears. Recovery within 60 seconds after restoration |
| Network interruption | No manual service restart after connectivity returns |
| HDMI | Cold boot with screen off, standby and input switching recover correctly |
| Reboot | Wall starts without interactive login |
| Soak | 24 hours with no growing latency, restart loop, sustained thermal limit or memory growth |
| Recovery | Restore a previous configuration successfully and verify the standby medium |

Record pass, fail or pending alongside elapsed time and next action. Do not confuse a positive decoder handle count with verification of every stream.
