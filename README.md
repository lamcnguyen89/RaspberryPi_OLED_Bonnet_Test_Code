# Adafruit OLED Bonnet test

This interactive test targets the Adafruit 128x64 OLED Bonnet (SSD1306, I2C
address `0x3c`) on a Raspberry Pi, including the Pi 3B. It displays a live
status for the OLED and the five-way joystick (up, down, left, right, center)
and the A/B buttons. Press each control once; the display marks each detected
button `OK` and shows `ALL PASS` after all seven have been detected.

## Install as a system service

Enable I2C first in `sudo raspi-config` under **Interface Options > I2C**, then
reboot. The installer checks that `/dev/i2c-1` exists.

From this directory, run:

```sh
sudo raspi-config nonint do_onewire 1
sudo bash ./install.sh
sudo reboot
```

The installer installs the Python dependencies, installs and enables the
systemd service, and starts the test. The service starts automatically on boot
and runs as root so it can access the Pi's GPIO and I2C devices.

Check the service and follow its logs with:

```sh
sudo systemctl status oled-bonnet-test
sudo journalctl -u oled-bonnet-test -f
```

To stop or disable the test:

```sh
sudo systemctl disable --now oled-bonnet-test
```
