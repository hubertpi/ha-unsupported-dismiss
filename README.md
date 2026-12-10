# Unsupported Warning Dismiss

A Home Assistant custom integration that automatically ignores Supervisor unsupported-system repair warnings.

## What it does

- Dismisses existing active warnings from the `hassio` domain with issue IDs beginning with `unsupported_system_`.
- Listens for newly created or updated matching repair issues, including warnings returning after a Core update.
- Uses Home Assistant's native issue registry Ignore operation; does not delete repair records, patch Core, change Supervisor health or support status, or alter other repairs.
- Does not require credentials, network access, YAML configuration or additional packages.

**Important:** An unsupported installation remains unsupported. Dismissing a warning does not resolve its cause or restore support. Unhealthy-system issues, error/critical repairs and repairs from other integrations are not dismissed.

## Last dismissal sensor

The diagnostic timestamp sensor `sensor.unsupported_warning_last_dismissed` reports the time of the most recent automatic dismissal, with a `last_issue_id` attribute. Its value is retained across restarts and integration reloads. Already-ignored warnings do not update the timestamp. On first installation or upgrade, it stays unknown until a new dismissal occurs; earlier dismissals are not retroactively dated. The actual entity ID may differ if renamed or already in use.

## Installation

### HACS

1. In HACS, open the menu and select **Custom repositories**.
2. Add `https://github.com/hubertpi/ha-unsupported-dismiss` with type **Integration**.
3. Download **Unsupported Warning Dismiss**.
4. Restart Home Assistant if prompted (required for updates).
5. If the integration is not already configured, navigate to **Settings → Devices & services → Add integration**, search for **Unsupported Warning Dismiss**, and add it.

### Manual

Copy `custom_components/unsupported_dismiss` from this repository into your Home Assistant configuration directory's `custom_components` folder. Restart Home Assistant and add the integration as described above.

## Disable or uninstall

Disable or remove the integration under **Settings → Devices & services**. This stops automatic dismissal. Previously ignored issues retain their native ignored state; use the Repairs menu to show ignored issues and unignore any desired warning after disabling the integration. You do not need to edit storage files.

## Compatibility

The implementation targets the Home Assistant Core 2026.11 issue registry API and was source-reviewed against 2026.11.2. Runtime compatibility has not yet been verified on a live Home Assistant installation. The issue registry is an internal API and may change in future versions. The integration targets Supervisor-generated Repairs issues only, not banners or notifications from unrelated sources.

## License

MIT.
