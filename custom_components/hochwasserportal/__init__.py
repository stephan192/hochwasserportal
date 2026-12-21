"""The Länderübergreifendes Hochwasser Portal integration."""

from homeassistant.core import HomeAssistant

from .const import CONF_ADD_UNAVAILABLE, LOGGER, PLATFORMS
from .coordinator import HochwasserPortalConfigEntry, HochwasserPortalCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: HochwasserPortalConfigEntry
) -> None:
    """Set up a config entry."""
    coordinator = HochwasserPortalCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)


async def async_migrate_entry(
    hass: HomeAssistant, config_entry: HochwasserPortalConfigEntry
) -> None:
    """Migrate old entry."""
    LOGGER.debug(
        "Migrating %s from version %s.%s",
        config_entry.title,
        config_entry.version,
        config_entry.minor_version,
    )

    if config_entry.version == 1:
        new = {**config_entry.data}
        if config_entry.minor_version < 2:
            new[CONF_ADD_UNAVAILABLE] = True  # Behaviour as in 1.1
            hass.config_entries.async_update_entry(
                config_entry, data=new, minor_version=2
            )

    LOGGER.debug(
        "Migration of %s to version %s.%s successful",
        config_entry.title,
        config_entry.version,
        config_entry.minor_version,
    )


async def async_unload_entry(
    hass: HomeAssistant, entry: HochwasserPortalConfigEntry
) -> None:
    """Unload a config entry."""
    await hass.config_entries.async_unload_platforms_or_raise(entry, PLATFORMS)
