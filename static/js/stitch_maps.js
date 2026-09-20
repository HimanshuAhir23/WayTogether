/* Google Stitch Leaflet Map Helper Script
 * Uses FREE services only:
 *   - Tiles: OpenStreetMap (fallback: CartoDB Voyager)
 *   - Geocoding: Nominatim API
 *   - Routing: OSRM Driving API
 */
window.StitchMaps = {

  // ─── Map Creation ───
  createMap: function(elementId, centerLat = 22.6288, centerLng = 75.8053, zoom = 13) {
    if (typeof L === 'undefined') {
      console.warn("Leaflet library not loaded");
      return null;
    }

    const map = L.map(elementId).setView([centerLat, centerLng], zoom);

    // CartoDB Dark Matter for the "desaturated charcoal base"
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
      maxZoom: 20,
      attribution: '&copy; OpenStreetMap contributors &copy; CARTO'
    }).addTo(map);

    // Fix rendering in flex/grid containers
    setTimeout(function() { map.invalidateSize(); }, 300);

    return map;
  },

  // ─── Marker Creation ───
  createMarker: function(map, lat, lng, popupText, iconColor = '#1a73e8') {
    if (!map) return null;

    const customIcon = L.divIcon({
      className: 'stitch-custom-pin',
      html: `<div style="
        background-color: ${iconColor};
        width: 18px;
        height: 18px;
        border-radius: 50%;
        border: 3px solid white;
        box-shadow: 0 2px 6px rgba(0,0,0,0.3);
      "></div>`,
      iconSize: [18, 18],
      iconAnchor: [9, 9]
    });

    const marker = L.marker([lat, lng], { icon: customIcon }).addTo(map);
    if (popupText) {
      marker.bindPopup(`<b>${popupText}</b>`);
    }
    return marker;
  },

  // ─── Nominatim Geocoding (FREE) ───
  // Converts an address/place name into lat/lng coordinates.
  // Rate limit: max 1 request per second (Nominatim policy)
  _lastGeocode: 0,
  searchLocation: function(query, callback) {
    const now = Date.now();
    const wait = Math.max(0, 1100 - (now - this._lastGeocode)); // enforce 1 req/sec

    setTimeout(() => {
      this._lastGeocode = Date.now();
      const url = 'https://nominatim.openstreetmap.org/search?' + new URLSearchParams({
        q: query,
        format: 'json',
        addressdetails: 1,
        limit: 5,
        countrycodes: 'in', // Restrict to India
        viewbox: '68.0,6.0,97.5,37.0', // India bounding box
        bounded: 1
      });

      fetch(url, {
        headers: { 'Accept': 'application/json' }
      })
        .then(res => res.json())
        .then(results => {
          const formatted = results.map(r => ({
            displayName: r.display_name,
            lat: parseFloat(r.lat),
            lng: parseFloat(r.lon),
            type: r.type
          }));
          callback(null, formatted);
        })
        .catch(err => callback(err, []));
    }, wait);
  },

  // ─── OSRM Driving Route (FREE) ───
  // Calculates the real driving route between two points.
  // Returns the route geometry, distance (km), and duration (min).
  getRoute: function(startLat, startLng, endLat, endLng, callback) {
    // OSRM expects lng,lat order (not lat,lng)
    const url = `https://router.project-osrm.org/route/v1/driving/${startLng},${startLat};${endLng},${endLat}?overview=full&geometries=geojson&steps=false`;

    fetch(url)
      .then(res => res.json())
      .then(data => {
        if (data.code !== 'Ok' || !data.routes || data.routes.length === 0) {
          callback(new Error('No route found'), null);
          return;
        }
        const route = data.routes[0];
        const coords = route.geometry.coordinates.map(c => [c[1], c[0]]); // GeoJSON is [lng,lat], Leaflet needs [lat,lng]
        callback(null, {
          coordinates: coords,
          distanceKm: (route.distance / 1000).toFixed(1),
          durationMin: Math.round(route.duration / 60)
        });
      })
      .catch(err => callback(err, null));
  },

  // ─── Draw Real Road Route on Map ───
  // Draws the actual driving path (not a straight line) between origin and destination.
  _routeLayer: null,
  drawRealRoute: function(map, originLat, originLng, destLat, destLng, callback) {
    if (!map) return;

    // Remove previous route if any
    if (this._routeLayer) {
      map.removeLayer(this._routeLayer);
      this._routeLayer = null;
    }

    this.getRoute(originLat, originLng, destLat, destLng, (err, routeData) => {
      if (err || !routeData) {
        // Fallback: draw a straight dashed line if OSRM fails
        this._routeLayer = L.polyline(
          [[originLat, originLng], [destLat, destLng]],
          { color: '#1a73e8', weight: 4, dashArray: '6, 8', opacity: 0.85 }
        ).addTo(map);
        map.fitBounds(this._routeLayer.getBounds(), { padding: [40, 40] });
        if (callback) callback(err, null);
        return;
      }

      // Draw the real road polyline
      this._routeLayer = L.polyline(routeData.coordinates, {
        color: '#06B6D4',
        weight: 5,
        opacity: 0.85,
        lineJoin: 'round'
      }).addTo(map);

      map.fitBounds(this._routeLayer.getBounds(), { padding: [40, 40] });
      if (callback) callback(null, routeData);
    });
  },

  // ─── Legacy: Draw straight-line route (kept for backward compatibility) ───
  drawRoute: function(map, originLat, originLng, destLat, destLng, color = '#1a73e8') {
    if (!map) return;

    this.createMarker(map, originLat, originLng, "Origin", "#34a853");
    this.createMarker(map, destLat, destLng, "Destination", "#ea4335");

    const polyline = L.polyline([
      [originLat, originLng],
      [destLat, destLng]
    ], {
      color: color,
      weight: 4,
      dashArray: '6, 8',
      opacity: 0.85
    }).addTo(map);

    map.fitBounds(polyline.getBounds(), { padding: [40, 40] });
  },

  // ─── Autocomplete Search Widget ───
  // Creates a search input with Nominatim-powered suggestions dropdown.
  // Attach this to any text input for location search.
  attachSearch: function(inputElement, map, onSelect) {
    let debounceTimer = null;
    let dropdown = null;

    // Create dropdown container
    dropdown = document.createElement('div');
    dropdown.className = 'stitch-search-dropdown';
    dropdown.style.cssText = 'position:absolute;z-index:10000;background:var(--stitch-surface,#fff);border:1px solid var(--stitch-border,#dadce0);border-radius:8px;box-shadow:0 4px 12px rgba(0,0,0,0.15);max-height:220px;overflow-y:auto;display:none;width:100%;';
    inputElement.parentNode.style.position = 'relative';
    inputElement.parentNode.appendChild(dropdown);

    inputElement.addEventListener('input', function() {
      clearTimeout(debounceTimer);
      const query = this.value.trim();
      if (query.length < 3) {
        dropdown.style.display = 'none';
        return;
      }

      // Debounce 800ms to respect Nominatim rate limits
      debounceTimer = setTimeout(() => {
        StitchMaps.searchLocation(query, function(err, results) {
          if (err || results.length === 0) {
            dropdown.style.display = 'none';
            return;
          }

          dropdown.innerHTML = '';
          results.forEach(r => {
            const item = document.createElement('div');
            item.style.cssText = 'padding:10px 14px;cursor:pointer;font-size:0.88rem;border-bottom:1px solid var(--stitch-border,#eee);color:var(--stitch-text-primary,#202124);';
            item.textContent = r.displayName;
            item.addEventListener('mouseenter', () => item.style.background = 'var(--stitch-surface-variant,#f1f3f4)');
            item.addEventListener('mouseleave', () => item.style.background = 'transparent');
            item.addEventListener('click', function() {
              inputElement.value = r.displayName.split(',')[0]; // Short name
              dropdown.style.display = 'none';
              if (onSelect) onSelect(r);
            });
            dropdown.appendChild(item);
          });
          dropdown.style.display = 'block';
        });
      }, 800);
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', function(e) {
      if (!inputElement.contains(e.target) && !dropdown.contains(e.target)) {
        dropdown.style.display = 'none';
      }
    });
  }
};
