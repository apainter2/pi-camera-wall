# Fresh-card installation

1. Prepare a separate card with Raspberry Pi OS Lite Trixie using Imager. Select a local administrator and configure key-based SSH if remote access is needed. Verify the host key locally. Keep the existing viewer available. Connect the monitor and Ethernet before boot.
2. Check the board, OS and network. The release requires GitHub HTTPS and the configured OS repositories. Use a trusted checkout. Review install.py before running it with privileges.
3. From the checkout create an external file. Use a new filename if one already exists.

~~~sh
cat /etc/os-release
dpkg --print-architecture
umask 077
test ! -e "$HOME/wall.yaml" && cp examples/wall.example.yaml "$HOME/wall.yaml"
chmod 600 "$HOME/wall.yaml"
nano "$HOME/wall.yaml"
~~~

Replace the example with an authorized stream as described in [Configuration](configuration.md). Never paste a URL into shell history. The installer reads at most 128 KiB from a regular private file and rejects unchanged example endpoints. It checks basic markers only. ViewPie validates the YAML.

~~~sh
sudo python3 -I install.py --config "$HOME/wall.yaml" --dry-run
sudo python3 -I install.py --config "$HOME/wall.yaml"
~~~

The dry run checks local prerequisites only. A normal run prompts before downloading. It pins [v0.1.1](https://github.com/snoack/viewpie/releases/tag/v0.1.1), validates the SHA-256 and package metadata, refreshes APT indexes and simulates installation before applying it with removals disabled. An existing matching package is reused. APT may install dependencies. The packaged default has no configured wall.

Before activating live inputs, the installer adds a [logging filter](security-review.md) and verifies its systemd drop-in is loaded. It installs the configuration with mode 0600, enables the unit, restarts it and checks the main PID after 12 seconds. Startup failure triggers an attempt to restore configuration and service state. This does not undo package installation or remove the logging filter. Check the physical display and follow [Acceptance](acceptance.md). Reboots are manual.
