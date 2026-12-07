"""Forchheim Sensors integration."""

from __future__ import annotations

import re
from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .api import ForchheimApiClient
from .const import CITY_UNIQUE_ID, CONF_STATIONS, CONF_WASTE_LOCATION, DOMAIN
from .coordinator import ForchheimDataUpdateCoordinator, ForchheimWasteUpdateCoordinator
from .waste import configured_waste_locations, waste_entity_suffix

PLATFORMS = [Platform.SENSOR, Platform.CALENDAR, Platform.GEO_LOCATION]
_STATION_ENTITY_ID = re.compile(r"^(\d+-\d+)_")

type ForchheimConfigEntry = ConfigEntry[ForchheimDataUpdateCoordinator]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve bundled icons from Home Assistant without external image hosts."""
    icon_dir = Path(__file__).parent / "icons"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(f"/{DOMAIN}/icons", str(icon_dir), cache_headers=True)]
    )
    return True


async def async_migrate_entry(hass: HomeAssistant, entry: ForchheimConfigEntry) -> bool:
    """Migrate a single-station entry to the citywide data entry."""
    if entry.version == 1:
        hass.config_entries.async_update_entry(
            entry,
            data={},
            title="Digitales Forchheim",
            unique_id=CITY_UNIQUE_ID,
            version=3,
        )
    if entry.version == 2:
        entity_registry = er.async_get(hass)
        legacy_unique_ids = {
            "city_car_charging_count",
            "city_bike_charging_count",
        }
        for entity in er.async_entries_for_config_entry(
            entity_registry, entry.entry_id
        ):
            if entity.unique_id.startswith("charging_") or entity.unique_id in (
                legacy_unique_ids
            ):
                entity_registry.async_remove(entity.entity_id)

        device_registry = dr.async_get(hass)
        for device in dr.async_entries_for_config_entry(
            device_registry, entry.entry_id
        ):
            if any(
                domain == DOMAIN and identifier.startswith("charging_")
                for domain, identifier in device.identifiers
            ):
                device_registry.async_remove_device(device.id)

        hass.config_entries.async_update_entry(entry, version=3)
    if entry.version == 3:
        hass.config_entries.async_update_entry(entry, version=4)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ForchheimConfigEntry) -> bool:
    """Set up Forchheim Sensors from a config entry."""
    client = ForchheimApiClient(async_get_clientsession(hass))
    coordinator = ForchheimDataUpdateCoordinator(hass, entry, client)
    waste_paths = configured_waste_locations(entry.options)
    if waste_paths:
        await coordinator.async_refresh()
    else:
        await coordinator.async_config_entry_first_refresh()
    for path in waste_paths:
        waste = ForchheimWasteUpdateCoordinator(hass, entry, client, path)
        coordinator.waste_coordinators[path] = waste
        await waste.async_refresh()
    if coordinator.data is None and not any(
        waste.data is not None for waste in coordinator.waste_coordinators.values()
    ):
        raise ConfigEntryNotReady(
            "All configured Forchheim data sources are unavailable"
        )
    if coordinator.data is not None and CONF_STATIONS not in entry.options:
        hass.config_entries.async_update_entry(
            entry,
            options={
                **entry.options,
                CONF_STATIONS: [station.uid for station in coordinator.data.stations],
            },
        )
    if coordinator.data is not None:
        _sync_station_entities(hass, entry, set(entry.options.get(CONF_STATIONS, ())))
    _sync_waste_entities(hass, entry)
    _detach_waste_calendars(hass, entry)
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ForchheimConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_reload_entry(hass: HomeAssistant, entry: ForchheimConfigEntry) -> None:
    """Reload after an options change."""
    await hass.config_entries.async_reload(entry.entry_id)


def _sync_station_entities(
    hass: HomeAssistant, entry: ForchheimConfigEntry, selected: set[str]
) -> None:
    """Hide deselected stations while keeping entity IDs for later reactivation."""
    registry = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        match = _STATION_ENTITY_ID.match(entity.unique_id)
        if match is None:
            continue
        if match.group(1) in selected:
            if entity.disabled_by is er.RegistryEntryDisabler.INTEGRATION:
                registry.async_update_entity(entity.entity_id, disabled_by=None)
        elif entity.disabled_by is None:
            registry.async_update_entity(
                entity.entity_id,
                disabled_by=er.RegistryEntryDisabler.INTEGRATION,
            )


def _sync_waste_entities(hass: HomeAssistant, entry: ForchheimConfigEntry) -> None:
    """Hide removed collection areas and restore them when selected again."""
    primary = entry.options.get(CONF_WASTE_LOCATION)
    suffixes = {
        waste_entity_suffix(path, primary)
        for path in configured_waste_locations(entry.options)
    }
    keys = (
        "calendar",
        "restmuell",
        "single",
        "bio",
        "papier",
        "gelb",
        "status",
        "last_success",
    )
    selected_ids = {f"waste_{key}{suffix}" for suffix in suffixes for key in keys}
    registry = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if not entity.unique_id.startswith("waste_"):
            continue
        if entity.unique_id in selected_ids:
            if entity.disabled_by is er.RegistryEntryDisabler.INTEGRATION:
                registry.async_update_entity(entity.entity_id, disabled_by=None)
        elif entity.disabled_by is None:
            registry.async_update_entity(
                entity.entity_id, disabled_by=er.RegistryEntryDisabler.INTEGRATION
            )


def _detach_waste_calendars(hass: HomeAssistant, entry: ForchheimConfigEntry) -> None:
    """Keep calendars available without showing their on/off state on a device."""
    registry = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if (
            entity.domain == Platform.CALENDAR
            and entity.unique_id.startswith("waste_calendar")
            and entity.device_id is not None
        ):
            registry.async_update_entity(entity.entity_id, device_id=None)
