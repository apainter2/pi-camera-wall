# Operations and recovery

## Routine checks

~~~sh
systemctl is-enabled viewpie
systemctl is-active viewpie
systemctl show viewpie -p MainPID -p NRestarts
sudo stat -c '%a %U %G' /etc/viewpie/viewpie.yaml
vcgencmd get_throttled
vcgencmd measure_temp
~~~

Expect an enabled, active service with stable restart count and a 600 file owned by viewpie. Check each tile against a moving test subject. Use the [firmware flag reference](https://www.raspberrypi.com/documentation/computers/os.html#get_throttled) to distinguish current and historical power or thermal events.

## Revise the configuration

Use a private backup outside the checkout. Run the following from a trusted terminal. Keep the same shell open so the recovery path remains available.

~~~sh
backup=$(sudo mktemp -d /var/backups/wall.XXXXXXXX)
sudo install -m 600 /etc/viewpie/viewpie.yaml "$backup/previous.yaml"
~~~

Verify the backup succeeded before continuing. Edit the external file, then install the reviewed copy.

~~~sh
sudo install -m 600 -o viewpie -g viewpie "$HOME/wall.yaml" /etc/viewpie/viewpie.yaml
sudo systemctl restart viewpie
~~~

If playback fails, restore the last known-good file.

~~~sh
sudo install -m 600 -o viewpie -g viewpie "$backup/previous.yaml" /etc/viewpie/viewpie.yaml
sudo systemctl restart viewpie
~~~

Recheck all tiles. Keep backups encrypted offline according to the local retention policy. A backup on the same card does not protect against card failure.

## Disable, remove or recover

Use sudo systemctl disable --now viewpie to stop playback and prevent automatic startup. Review sudo apt-get -s remove viewpie before removing the package. Treat purge as destructive to configuration. For an OS or decoder regression shut down cleanly, restore the original labelled medium and verify playback. Do not expose the legacy system outside its protected network.
