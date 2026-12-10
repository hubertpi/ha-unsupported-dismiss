"""Automatically ignore unsupported-system repair warnings."""

from datetime import datetime
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform, __version__ as HA_VERSION
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)

DOMAIN = "unsupported_dismiss"
PLATFORMS = [Platform.SENSOR]


class DismissalHistory:
    """Store the most recent successful automatic dismissal."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        self.hass = hass
        self.signal = f"{DOMAIN}_{entry_id}_dismissed"
        self.store = Store(hass, 1, f"{DOMAIN}.{entry_id}", atomic_writes=True)
        self.last_dismissed: datetime | None = None
        self.last_issue: str | None = None

    async def async_load(self) -> None:
        """Load the previously saved dismissal, if present."""
        data = await self.store.async_load()
        if data:
            value = data.get("last_dismissed")
            if isinstance(value, str):
                try:
                    timestamp = dt_util.parse_datetime(value)
                    if timestamp is not None and timestamp.tzinfo is not None:
                        self.last_dismissed = timestamp
                        self.last_issue = data.get("last_issue")
                except ValueError:
                    _LOGGER.warning("Invalid saved dismissal timestamp")

    @callback
    def async_record(self, issue_id: str) -> None:
        """Record an actual dismissal and notify the sensor."""
        self.last_dismissed = dt_util.utcnow()
        self.last_issue = issue_id
        self.store.async_delay_save(self.as_dict, 1)
        async_dispatcher_send(self.hass, self.signal)

    @callback
    def as_dict(self) -> dict:
        """Return JSON-compatible history."""
        return {
            "last_dismissed": (
                self.last_dismissed.isoformat() if self.last_dismissed else None
            ),
            "last_issue": self.last_issue,
        }


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Restore history, set up the sensor and dismiss matching repairs."""
    registry = ir.async_get(hass)
    history = DismissalHistory(hass, entry.entry_id)
    await history.async_load()
    entry.runtime_data = history

    @callback
    def dismiss(domain: str, issue_id: str) -> None:
        if domain != "hassio" or not issue_id.startswith("unsupported_system_"):
            return
        issue = registry.async_get_issue(domain, issue_id)
        if (
            issue is None
            or not issue.active
            or issue.severity != ir.IssueSeverity.WARNING
            or issue.dismissed_version == HA_VERSION
        ):
            return
        registry.async_ignore(domain, issue_id, True)
        history.async_record(issue_id)
        _LOGGER.debug("Ignored Supervisor repair warning: %s", issue_id)

    @callback
    def handle_issue(event: Event[ir.EventIssueRegistryUpdatedData]) -> None:
        data = event.data
        if data["action"] in ("create", "update"):
            dismiss(data["domain"], data["issue_id"])

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(
        hass.bus.async_listen(ir.EVENT_REPAIRS_ISSUE_REGISTRY_UPDATED, handle_issue)
    )
    for domain, issue_id in tuple(registry.issues):
        dismiss(domain, issue_id)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload the sensor and preserve the most recent dismissal."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    history: DismissalHistory = entry.runtime_data
    if history.last_dismissed is not None:
        await history.store.async_save(history.as_dict())
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove stored history when the integration is deleted."""
    await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}").async_remove()
