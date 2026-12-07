"""Data update coordinator for Forchheim Sensors."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import ForchheimApiClient, ForchheimApiError
from .const import (
    CONF_SCAN_INTERVAL,
    CONF_STATIONS,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)
from .models import CityData, TrafficSnapshot, WasteEvent
from .parser import ForchheimInvalidResponseError

_LOGGER = logging.getLogger(__name__)


class ForchheimDataUpdateCoordinator(DataUpdateCoordinator[CityData]):
    """Coordinate shared requests for all public city data."""

    config_entry: ConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        client: ForchheimApiClient,
    ) -> None:
        """Initialize the coordinator."""
        self.client = client
        self.waste_coordinators: dict[str, ForchheimWasteUpdateCoordinator] = {}
        self.unavailable_sources: set[str] = set()
        interval = int(entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))
        super().__init__(
            hass,
            logger=_LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=interval),
            config_entry=entry,
        )

    async def _async_update_data(self) -> CityData:
        """Fetch current readings and cached public city data."""
        try:
            stations = await self.client.async_get_all_stations()
            selected = self.config_entry.options.get(CONF_STATIONS)
            station_uids = [
                station.uid
                for station in stations
                if selected is None or station.uid in selected
            ]
            now = dt_util.now()
            results = await asyncio.gather(
                self.client.async_get_station_measurements(station_uids)
                if station_uids
                else asyncio.sleep(0, result={}),
                self.client.async_get_public_places(),
                self.client.async_get_construction_sites(),
                self.client.async_get_traffic(now.weekday() >= 5, now.hour),
                return_exceptions=True,
            )
            (
                measurements_result,
                places_result,
                construction_result,
                traffic_result,
            ) = results
            if isinstance(measurements_result, Exception):
                raise measurements_result

            previous = self.data
            if isinstance(places_result, Exception):
                self._track_optional_source("places", places_result)
                places = list(previous.places) if previous else []
                playgrounds = list(previous.playgrounds) if previous else []
                transit = list(previous.transit_stops) if previous else []
            else:
                self._track_optional_source("places", None)
                places, playgrounds, transit = places_result
            if isinstance(construction_result, Exception):
                self._track_optional_source("construction", construction_result)
                construction = list(previous.construction_sites) if previous else []
            else:
                self._track_optional_source("construction", None)
                construction = construction_result
            if isinstance(traffic_result, Exception):
                self._track_optional_source("traffic", traffic_result)
                traffic = (
                    previous.traffic
                    if previous
                    else TrafficSnapshot("unavailable", 0.0, 0, 0)
                )
            else:
                self._track_optional_source("traffic", None)
                traffic = traffic_result
            places = [place for place in places if "Ladesäule" not in place.category]
            return CityData(
                stations=tuple(stations),
                measurements=measurements_result,
                places=tuple(places),
                playgrounds=tuple(playgrounds),
                transit_stops=tuple(transit),
                construction_sites=tuple(construction),
                traffic=traffic,
            )
        except (ForchheimApiError, ForchheimInvalidResponseError) as err:
            raise UpdateFailed(
                f"Unable to update Forchheim public data: {err}"
            ) from err

    def _track_optional_source(self, source: str, error: Exception | None) -> None:
        """Log an optional feed's outage and recovery only once each."""
        if error is not None:
            if source not in self.unavailable_sources:
                self.unavailable_sources.add(source)
                _LOGGER.info("Forchheim %s feed unavailable: %s", source, error)
        elif source in self.unavailable_sources:
            self.unavailable_sources.remove(source)
            _LOGGER.info("Forchheim %s feed available again", source)


class ForchheimWasteUpdateCoordinator(DataUpdateCoordinator[tuple[WasteEvent, ...]]):
    """Refresh one collection area independently of city measurements."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        client: ForchheimApiClient,
        path: str,
    ) -> None:
        super().__init__(
            hass,
            logger=_LOGGER,
            name=f"{DOMAIN}_waste_{path}",
            update_interval=timedelta(hours=6),
            config_entry=entry,
        )
        self.client = client
        self.path = path
        self.last_successful_update: datetime | None = None

    async def _async_update_data(self) -> tuple[WasteEvent, ...]:
        try:
            events = await self.client.async_get_waste_events(self.path)
        except (ForchheimApiError, ForchheimInvalidResponseError) as err:
            raise UpdateFailed(f"Unable to update waste calendar: {err}") from err
        self.last_successful_update = dt_util.utcnow()
        return events
