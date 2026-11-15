// Live Tracking WebSocket Handler
function initLiveTracking(emergencyId, pickupLat, pickupLon, initialVehicleLat, initialVehicleLon) {
    const map = EmergencyMap.createMap("tracking-map", pickupLat, pickupLon, 14);

    // 1. Add Pickup Marker
    const pickupMarker = L.marker([pickupLat, pickupLon], { icon: EmergencyMap.getEmergencyIcon() })
        .addTo(map)
        .bindPopup("<b>Emergency Pickup Location</b>")
        .openPopup();

    let vehicleMarker = null;
    let routeLine = null;

    if (initialVehicleLat && initialVehicleLon) {
        vehicleMarker = L.marker([initialVehicleLat, initialVehicleLon], { icon: EmergencyMap.getAmbulanceIcon(0) })
            .addTo(map)
            .bindPopup("<b>Assigned Emergency Vehicle</b>");

        // Fit map bounds to show both pickup and ambulance
        const bounds = L.latLngBounds([[pickupLat, pickupLon], [initialVehicleLat, initialVehicleLon]]);
        map.fitBounds(bounds, { padding: [50, 50] });

        // Draw initial direct dashed route
        routeLine = L.polyline([[initialVehicleLat, initialVehicleLon], [pickupLat, pickupLon]], {
            color: '#0d6efd',
            weight: 4,
            dashArray: '6, 8',
            opacity: 0.8
        }).addTo(map);
    }

    // 2. Setup WebSocket Connection
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//${window.location.host}/ws/tracking/${emergencyId}`;
    let socket = null;

    function connectWebSocket() {
        socket = new WebSocket(wsUrl);

        socket.onopen = function () {
            console.log("Connected to emergency live tracking telemetry stream.");
            const badge = document.getElementById("telemetry-status-badge");
            if (badge) {
                badge.className = "badge bg-success";
                badge.textContent = "LIVE TELEMETRY STREAM";
            }
        };

        socket.onmessage = function (event) {
            try {
                const payload = JSON.parse(event.data);
                if (payload.type === "LOCATION_UPDATE" && payload.data) {
                    const data = payload.data;
                    const lat = parseFloat(data.latitude);
                    const lon = parseFloat(data.longitude);
                    const speed = data.speed || 0;
                    const heading = data.heading || 0;
                    const isStale = data.is_stale;

                    // Update UI stats
                    const speedEl = document.getElementById("telemetry-speed");
                    if (speedEl) speedEl.textContent = `${Math.round(speed)} km/h`;

                    const updateTimeEl = document.getElementById("telemetry-last-update");
                    if (updateTimeEl) updateTimeEl.textContent = new Date().toLocaleTimeString();

                    const staleBadge = document.getElementById("telemetry-stale-badge");
                    if (staleBadge) {
                        if (isStale) {
                            staleBadge.className = "badge bg-warning text-dark";
                            staleBadge.textContent = "STALE GPS";
                        } else {
                            staleBadge.className = "badge bg-success";
                            staleBadge.textContent = "REAL-TIME GPS";
                        }
                    }

                    // Update or create marker
                    if (!vehicleMarker) {
                        vehicleMarker = L.marker([lat, lon], { icon: EmergencyMap.getAmbulanceIcon(heading) })
                            .addTo(map)
                            .bindPopup(`<b>${data.registration_number || 'Ambulance'}</b>`);
                    } else {
                        vehicleMarker.setLatLng([lat, lon]);
                        vehicleMarker.setIcon(EmergencyMap.getAmbulanceIcon(heading));
                    }

                    // Update route line
                    if (routeLine) {
                        routeLine.setLatLngs([[lat, lon], [pickupLat, pickupLon]]);
                    } else {
                        routeLine = L.polyline([[lat, lon], [pickupLat, pickupLon]], {
                            color: '#0d6efd',
                            weight: 4,
                            dashArray: '6, 8',
                            opacity: 0.8
                        }).addTo(map);
                    }
                } else if (payload.type === "TRIP_PROGRESS" && payload.data) {
                    // Reload status or timeline dynamically
                    const statusText = document.getElementById("current-trip-status-text");
                    if (statusText) statusText.textContent = payload.data.status.replace(/_/g, " ");
                }
            } catch (err) {
                console.error("Error processing tracking telemetry frame:", err);
            }
        };

        socket.onclose = function () {
            const badge = document.getElementById("telemetry-status-badge");
            if (badge) {
                badge.className = "badge bg-secondary";
                badge.textContent = "STREAM RECONNECTING...";
            }
            setTimeout(connectWebSocket, 3000);
        };
    }

    connectWebSocket();
}
