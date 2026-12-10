"""Automatically ignore unsupported-system repair warnings."""

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Subscribe to repair changes and dismiss existing matching warnings."""
    registry = ir.async_get(hass)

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
        _LOGGER.debug("Ignored Supervisor repair warning: %s", issue_id)

    @callback
    def handle_issue(event: Event[ir.EventIssueRegistryUpdatedData]) -> None:
        data = event.data
        if data["action"] in ("create", "update"):
            dismiss(data["domain"], data["issue_id"])

    entry.async_on_unload(
        hass.bus.async_listen(ir.EVENT_REPAIRS_ISSUE_REGISTRY_UPDATED, handle_issue)
    )
    for domain, issue_id in tuple(registry.issues):
        dismiss(domain, issue_id)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Stop automatic dismissal; Home Assistant removes the listener."""
    return True
