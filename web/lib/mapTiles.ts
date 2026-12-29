/**
 * Background map for both Leaflet maps. OpenStreetMap's own tiles label each place in the
 * local script (Persian, Arabic, Georgian…); Esri's street map labels in English.
 */
export const MAP_TILES = {
  url: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
  attribution: "Tiles &copy; Esri &mdash; Esri, HERE, Garmin, FAO, NOAA, USGS, &copy; OpenStreetMap contributors",
};
