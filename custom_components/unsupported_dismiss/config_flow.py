"""Configuration flow for Unsupported Warning Dismiss."""

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult

DOMAIN = "unsupported_dismiss"


class UnsupportedDismissConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Set up a single instance without configuration fields."""

    VERSION = 1

    async def async_step_user(self, user_input=None) -> FlowResult:
        """Confirm setup."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="Unsupported Warning Dismiss", data={})
        return self.async_show_form(step_id="user")
