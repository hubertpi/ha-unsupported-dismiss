"""Timestamp sensor for the most recent automatic dismissal."""

from datetime import datetime

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import DismissalHistory


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Add the dismissal timestamp sensor."""
    async_add_entities([LastDismissedSensor(entry)])


class LastDismissedSensor(SensorEntity):
    """Show the last time this integration automatically dismissed a warning."""

    _attr_name = "Unsupported Warning Last Dismissed"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_should_poll = False

    def __init__(self, entry: ConfigEntry) -> None:
        self._attr_unique_id = f"{entry.entry_id}_last_dismissed"
        self._history: DismissalHistory = entry.runtime_data

    @property
    def native_value(self) -> datetime | None:
        """Return the most recent dismissal timestamp."""
        return self._history.last_dismissed

    @property
    def extra_state_attributes(self) -> dict[str, str]:
        """Include the ID of the most recently dismissed issue."""
        if self._history.last_issue is None:
            return {}
        return {"last_issue_id": self._history.last_issue}

    async def async_added_to_hass(self) -> None:
        """Subscribe to changes while this entity is loaded."""
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(self.hass, self._history.signal, self._updated)
        )

    @callback
    def _updated(self) -> None:
        self.async_write_ha_state()
