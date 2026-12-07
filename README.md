# NetBird Lite for ESPHome

Requires ESPHome 2026.11.0 or newer. This wrapper starts the published netbird-lite 0.3.0 ESP-IDF component when ESPHome has a network connection. It supports ESP32 with the ESP-IDF framework (ESP-IDF 5.4 or newer). The client keeps its identity in NVS and handles connection retries itself. A failure to start is logged and requires a reboot; the underlying client cannot safely be restarted in the same boot.

Copy `components/netbird_lite` into a `components/netbird_lite` directory alongside your ESPHome YAML file, then add:

```yaml
esp32:
  board: esp32-c6-devkitc-1  # Select your board.
  framework:
    type: esp-idf

external_components:
  - source:
      type: local
      path: components
    components: [netbird_lite]

# Configure wifi: or ethernet: as usual.
netbird_lite:
  management_url: https://netbird.example.com
  setup_key: !secret netbird_setup_key
  # hostname: my-esp32  # Optional; defaults to the ESPHome node name.
```

A complete example that fetches the ESPHome component from GitHub is in [examples/basic.yaml](examples/basic.yaml); put `wifi_ssid`, `wifi_password`, and `netbird_setup_key` in `examples/secrets.yaml` before using it. The IDF component is fetched automatically from the ESP Component Registry during compilation.

- `management_url` is required and must be an HTTPS URL with an optional port.
- `setup_key` is optional for a device already registered with its saved identity. New devices need a valid setup key. The key is embedded in the firmware; use a restricted, preferably one-off key.
- `hostname` is optional; it defaults to the ESPHome node name, including any MAC suffix. NetBird Lite limits the hostname to 39 bytes, so longer default names are truncated.

The TLS certificate must be trusted by the ESP-IDF certificate bundle. netbird-lite provides SNTP if the clock has not already been set. Its firewall, relay-only behavior, resource requirements, security notes, and other limitations are described in the [netbird-lite documentation](https://github.com/insight-it-gmbh/netbird-esp32#readme). For Ethernet-only devices, read the entropy-source guidance there before first registration. Additional client Kconfig options can be set using ESPHome's `esp32.framework.sdkconfig_options`.

## Support

If you find this integration useful, you can [support me via Wise](https://wise.com/pay/me/cedricd38).

## License

This ESPHome integration is licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE). The separately fetched netbird-lite ESP-IDF component is licensed under Apache License 2.0; see its [license and notices](https://github.com/insight-it-gmbh/netbird-esp32#license).

