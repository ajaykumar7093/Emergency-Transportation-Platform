// Leaflet Map Utilities
const EmergencyMap = {
    createMap: function (elementId, centerLat = 12.9716, centerLon = 77.5946, zoom = 13) {
        const map = L.map(elementId).setView([centerLat, centerLon], zoom);
        
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            maxZoom: 19,
            attribution: '&copy; <a href="https://openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        }).addTo(map);

        return map;
    },

    getEmergencyIcon: function () {
        return L.divIcon({
            className: 'custom-emergency-icon',
            html: '<div style="background-color: #dc3545; color: white; width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 18px; border: 3px solid white; box-shadow: 0 2px 6px rgba(0,0,0,0.3);"><i class="bi bi-exclamation-triangle-fill"></i></div>',
            iconSize: [34, 34],
            iconAnchor: [17, 17]
        });
    },

    getAmbulanceIcon: function (heading = 0) {
        return L.divIcon({
            className: 'custom-ambulance-icon',
            html: `<div style="background-color: #0d6efd; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 18px; border: 3px solid white; box-shadow: 0 2px 8px rgba(0,0,0,0.35); transform: rotate(${heading}deg); transition: transform 0.3s ease;"><i class="bi bi-truck-front-fill"></i></div>`,
            iconSize: [36, 36],
            iconAnchor: [18, 18]
        });
    },

    getDestinationIcon: function () {
        return L.divIcon({
            className: 'custom-destination-icon',
            html: '<div style="background-color: #198754; color: white; width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 16px; border: 3px solid white; box-shadow: 0 2px 6px rgba(0,0,0,0.3);"><i class="bi bi-hospital"></i></div>',
            iconSize: [32, 32],
            iconAnchor: [16, 16]
        });
    }
};
