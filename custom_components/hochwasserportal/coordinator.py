"""Data coordinator for the hochwasserportal integration."""

from functools import partial
from typing import override

from lhpapi import HochwasserPortalAPI

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryError, ConfigEntryNotReady
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailedUnreachable,
)

from .const import CONF_PEGEL_IDENTIFIER, DEFAULT_SCAN_INTERVAL, DOMAIN, LOGGER

type HochwasserPortalConfigEntry = ConfigEntry[HochwasserPortalCoordinator]


class HochwasserPortalCoordinator(DataUpdateCoordinator[None]):
    """Custom coordinator for the hochwasserportal integration."""

    config_entry: HochwasserPortalConfigEntry
    api: HochwasserPortalAPI

    def __init__(
        self, hass: HomeAssistant, config_entry: HochwasserPortalConfigEntry
    ) -> None:
        """Initialize the hochwasserportal coordinator."""
        super().__init__(
            hass,
            LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=DEFAULT_SCAN_INTERVAL,
        )

    @override
    async def _async_setup(self) -> None:
        """Set up coordinator."""
        pegel_identifier = self.config_entry.data.get(CONF_PEGEL_IDENTIFIER)
        if not pegel_identifier:
            raise ConfigEntryError(
                translation_domain=DOMAIN,
                translation_key="missing_pegel_identifier",
                translation_placeholders={"entry": self.config_entry.title},
            )
        self.api = await self.hass.async_add_executor_job(
            partial(
                HochwasserPortalAPI,
                ident=pegel_identifier,
                perform_initial_update=False,
            )
        )
        if self.api.ident is None:
            raise ConfigEntryError(
                translation_domain=DOMAIN,
                translation_key="invalid_pegel_identifier",
                translation_placeholders={
                    "entry": self.config_entry.title,
                    "pegel_identifier": pegel_identifier,
                },
            )
        if not self.api.init_done:
            raise ConfigEntryNotReady(
                translation_domain=DOMAIN,
                translation_key="initialization_failed",
                translation_placeholders={
                    "gauge": self.api.name,
                },
            )
        LOGGER.debug("Initialization of %s successful", self.api.name)

    @override
    async def _async_update_data(self) -> None:
        """Get the latest data from the hochwasserportal API."""
        await self.hass.async_add_executor_job(self.api.update)
        if not self.api.data_valid:
            raise UpdateFailedUnreachable(
                translation_domain=DOMAIN,
                translation_key="update_failed",
                translation_placeholders={"gauge": self.api.name},
            )
        LOGGER.debug("Update of %s successful", self.api.name)
