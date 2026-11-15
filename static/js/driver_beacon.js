// Driver Browser GPS Beacon Controller
const DriverBeacon = {
    watchId: null,
    intervalId: null,
    vehicleId: null,
    isOnDuty: false,
    updateIntervalMs: 5000,
    lastUpdateTimestamp: null,

    init: function (vehicleId, initialDutyState) {
        this.vehicleId = vehicleId;
        this.isOnDuty = initialDutyState;
        this.updateUIStatus();

        if (this.isOnDuty) {
            this.startTracking();
        }
    },

    requestPermissionAndStart: function () {
        if (!navigator.geolocation) {
            this.showError("Geolocation API is not supported by your browser.");
            return;
        }

        const self = this;
        navigator.geolocation.getCurrentPosition(
            function (position) {
                self.isOnDuty = true;
                self.startTracking();
                self.sendCoordinates(position);
            },
            function (error) {
                let msg = "Location permission denied. Please allow location access to share GPS while on duty.";
                if (error.code === error.POSITION_UNAVAILABLE) {
                    msg = "GPS position unavailable from your device sensors.";
                } else if (error.code === error.TIMEOUT) {
                    msg = "GPS sensor request timed out.";
                }
                self.showError(msg);
            },
            { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
        );
    },

    startTracking: function () {
        if (this.watchId !== null) return;
        const self = this;

        this.watchId = navigator.geolocation.watchPosition(
            function (position) {
                self.sendCoordinates(position);
            },
            function (error) {
                console.warn("Beacon GPS watch warning:", error.message);
                self.showError(error.message);
            },
            { enableHighAccuracy: true, timeout: 15000, maximumAge: 3000 }
        );

        this.updateUIStatus();
    },

    stopTracking: function () {
        if (this.watchId !== null) {
            navigator.geolocation.clearWatch(this.watchId);
            this.watchId = null;
        }
        if (this.intervalId !== null) {
            clearInterval(this.intervalId);
            this.intervalId = null;
        }
        this.isOnDuty = false;
        this.updateUIStatus();
    },

    sendCoordinates: function (position) {
        const coords = position.coords;
        const payload = {
            latitude: coords.latitude,
            longitude: coords.longitude,
            speed: coords.speed ? Math.max(0, coords.speed * 3.6) : 0.0, // Convert m/s to km/h
            heading: coords.heading || 0.0,
            accuracy: coords.accuracy || 0.0,
            vehicle_id: this.vehicleId
        };

        const self = this;
        fetch("/api/v1/tracking/location", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        })
        .then(function (res) {
            if (!res.ok) throw new Error("HTTP error " + res.status);
            return res.json();
        })
        .then(function (data) {
            self.lastUpdateTimestamp = new Date();
            self.updateUIWithPosition(payload);
        })
        .catch(function (err) {
            console.error("Failed to transmit GPS beacon packet:", err);
        });
    },

    updateUIStatus: function () {
        const statusEl = document.getElementById("beacon-status-indicator");
        const statusText = document.getElementById("beacon-status-text");
        if (!statusEl || !statusText) return;

        if (this.watchId !== null) {
            statusEl.className = "beacon-pulse";
            statusText.textContent = "TRANSMITTING LIVE GPS TELEMETRY";
            statusText.className = "text-success fw-bold";
        } else {
            statusEl.className = "badge bg-secondary";
            statusText.textContent = "BEACON STANDBY (OFF-DUTY)";
            statusText.className = "text-muted";
        }
    },

    updateUIWithPosition: function (payload) {
        const coordsEl = document.getElementById("beacon-live-coords");
        if (coordsEl) {
            coordsEl.textContent = `${payload.latitude.toFixed(5)}, ${payload.longitude.toFixed(5)} (±${Math.round(payload.accuracy)}m)`;
        }
        const timeEl = document.getElementById("beacon-last-time");
        if (timeEl) {
            timeEl.textContent = new Date().toLocaleTimeString();
        }
        const speedEl = document.getElementById("beacon-speed");
        if (speedEl) {
            speedEl.textContent = `${Math.round(payload.speed)} km/h`;
        }
    },

    showError: function (message) {
        const errEl = document.getElementById("beacon-error-alert");
        if (errEl) {
            errEl.textContent = message;
            errEl.classList.remove("d-none");
        }
    }
};
