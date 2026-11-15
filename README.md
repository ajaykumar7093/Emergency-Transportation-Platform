# Emergency Transportation Management Platform

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL + PostGIS](https://img.shields.io/badge/PostgreSQL-PostGIS-336791.svg)](https://postgis.net/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/Tests-18%2F18%20Passed-brightgreen.svg)]()

A functional, cloud-native, centralized emergency transportation and fleet dispatch management platform that connects **Emergency Users**, **Ambulance & Vehicle Providers**, **Drivers / Paramedics**, and **Dispatch Administrators**.

The platform is designed as an operational enterprise system featuring database persistence, role-based access control, risk-aware multi-criteria vehicle allocation, real-time browser GPS tracking, and WebSocket telemetry streaming.

---

## 1. Architectural Overview

```
                                [ Emergency User Browser / Driver Mobile GPS ]
                                                      |
                                          [ Nginx Reverse Proxy / SSL ]
                                                      |
                                       [ FastAPI Application Gateway ]
                                                      |
                     +--------------------------------+-------------------------------+
                     |                                |                               |
          [ REST API Layer (v1) ]           [ WebSocket Telemetry Hub ]      [ Jinja2 Server UI ]
          - /api/v1/auth                    - /ws/tracking/{emergency_id}    - Dispatch Console
          - /api/v1/emergencies             - /ws/dispatch                   - Requester Portal
          - /api/v1/vehicles                                                 - Driver Mobile UI
          - /api/v1/allocations                                              - Provider Portal
          - /api/v1/tracking                                                 - Analytics Dashboard
          - /api/v1/analytics
                     |                                |                               |
                     +--------------------------------+-------------------------------+
                                                      |
                                          [ Domain Service Layer ]
                     - AuthService (Argon2 / Bcrypt / JWT Sessions)
                     - EmergencyService (Complete 12-state transition machine)
                     - AllocationEngine (Multi-criteria risk-aware optimization)
                     - TrackingService (Ingestion, accuracy validation, stale GPS detection)
                     - RoutingService (OSRM live routing + Haversine fallback)
                     - NotificationService (In-app, SMTP Email & SMS Gateway adapters)
                                                      |
                     +--------------------------------+-------------------------------+
                     |                                                                |
        [ PostgreSQL 16 + PostGIS ]                                         [ Redis 7 Cache ]
     - 21 Normalized Relational Entities                                    - Coordinate Caching
     - Row Locking (with_for_update)                                        - Real-time Pub/Sub
     - Geospatial Distance Indexing
```

---

## 2. Technology Stack

- **Backend**: Python 3.12+, FastAPI, SQLAlchemy 2.0, Pydantic v2, Alembic, WebSockets, Uvicorn.
- **Database**: PostgreSQL 16 with PostGIS extension for geospatial operations (with automated SQLite + math engine fallback for development and self-contained test execution).
- **Caching & Messaging**: Redis 7.
- **Frontend**: Jinja2, HTML5 Geolocation API, Bootstrap 5, Bootstrap Icons, Leaflet.js, OpenStreetMap, Chart.js.
- **External Adapters**:
  - **Routing**: Open Source Routing Machine (OSRM) with live HTTP road-network estimation and internal high-precision Haversine mathematical fallback.
  - **Notifications**: In-app notifications with persistent storage, SMTP adapter with connection health diagnostics, and SMS gateway adapter.
- **DevOps & Containers**: Docker, Docker Compose, Nginx reverse proxy.

---

## 3. Database Schema (21 Entities)

The system schema is normalized and indexed with primary keys, foreign keys, timestamps, and relational constraints:

1. `users`: Identity authentication table.
2. `roles`: Role definitions (`admin`, `dispatcher`, `provider`, `driver`, `user`).
3. `user_roles`: Many-to-many junction table.
4. `user_profiles`: Medical history, blood group, emergency contact details.
5. `providers`: Commercial fleet provider organizations and licensing details.
6. `drivers`: Licensed drivers and paramedics with on-duty telemetry flags.
7. `vehicle_types`: Ambulance categories (`ALS`, `BLS`, `MICU`, `PATIENT_TRANSPORT`).
8. `vehicle_capabilities`: Equipment items (Ventilator, Defibrillator, Oxygen, ECG, Stretcher).
9. `vehicle_type_capabilities`: Baseline capabilities required per type.
10. `vehicles`: Vehicle inventory, capacity, operational, and availability status.
11. `vehicle_capability_associations`: Vehicle-specific equipment junction.
12. `vehicle_documents`: Fitness, insurance, and permit compliance tracking.
13. `vehicle_locations`: GPS coordinate records with speed, heading, and stale telemetry flags.
14. `emergency_priorities`: Priority scale (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) with target response times.
15. `emergency_categories`: Medical classifications (Cardiac Arrest, Trauma, Stroke, etc.).
16. `emergency_requests`: Complete emergency incident records and location points.
17. `emergency_status_history`: Audit trail for all 12 lifecycle state transitions.
18. `vehicle_assignments`: Concurrency-protected vehicle assignments with override flags.
19. `trips`: Trip execution tracking, milestone timestamps, and distances.
20. `trip_status_history`: Step-by-step driver action history.
21. `notifications`: Persistent user notifications across in-app, email, and SMS channels.
22. `feedback`: Post-service patient ratings (overall, response time, professionalism).
23. `audit_logs`: Security and operational audit log with user, IP, and details.
24. `system_settings`: System weights and stale GPS thresholds.

---

## 4. Intelligent Allocation Engine Mechanics

The allocation engine evaluates candidate vehicles in a two-stage evaluation pipeline:

### Stage 1: Hard Eligibility Filtering
Candidates are filtered out unless they fulfill all operational prerequisites:
- Vehicle `approval_status == 'APPROVED'` and `is_active == True`
- `operational_status == 'ACTIVE'`
- `availability_status == 'AVAILABLE'`
- No active assignment in `['PENDING', 'ACCEPTED', 'EN_ROUTE_TO_PICKUP', 'ARRIVED_AT_PICKUP', 'PATIENT_ONBOARD', 'EN_ROUTE_TO_DESTINATION']`
- `passenger_capacity >= request.passenger_count`
- Vehicle classification satisfies medical category requirement
- GPS coordinates exist and are not stale (`location_age <= LOCATION_STALE_THRESHOLD_SECONDS`)

### Stage 2: Multi-Criteria Ranking Algorithm

$$\text{Vehicle Score} = W_{\text{time}} \cdot S_{\text{time}} + W_{\text{cap}} \cdot S_{\text{cap}} + W_{\text{avail}} \cdot S_{\text{avail}} + W_{\text{capacity}} \cdot S_{\text{capacity}} + W_{\text{geo}} \cdot S_{\text{geo}}$$

- **Dynamic Priority Scaling**: For `CRITICAL` life-threatening calls, the travel time weight ($W_{\text{time}}$) is dynamically scaled up to prioritize the nearest ambulance above secondary criteria.
- **Explainable Allocation**: Returns a human-readable justification explaining why the top vehicle was selected along with normalized scores and ranked alternatives.
- **Concurrency Protection**: Uses database row locking (`with_for_update`) during the assignment transaction to ensure zero double-booking under concurrent dispatch requests.
- **Dispatcher Override**: Dispatched operators can manually override automated recommendations by selecting any available vehicle and submitting a mandatory justification reason recorded in `audit_logs`.

---

## 5. Seed Accounts & Quick Login Credentials

| Role | Email Address | Password | Intended Workflow |
|---|---|---|---|
| **System Admin** | `admin@emergency.org` | `Admin@123` | Full administrative control, fleet management, audit logs, system integrations |
| **Dispatcher** | `dispatcher@emergency.org` | `Dispatcher@123` | Active dispatch console, candidate recommendations, 1-click dispatch, override modal |
| **Provider** | `provider@emergency.org` | `Provider@123` | Fleet management, driver roster, register new vehicle |
| **Driver** | `driver1@emergency.org` | `Driver@123` | Driver mobile console, on-duty toggle, browser GPS beacon, trip progress buttons |
| **Citizen User** | `user@emergency.org` | `User@123` | Citizen portal, request ambulance, Leaflet pin-drop, live tracking map, service feedback |

---

## 6. Local Quick-Start Guide

### Prerequisites
- Python 3.11 or 3.12+
- Git

### Installation
```bash
# Clone or navigate into directory
cd cloud_native_emergency

# Install dependencies
pip install -r requirements.txt

# Initialize database schema and reference seed data
python scripts/init_db.py

# Start application server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open your browser and navigate to:
- **Web Application**: [http://localhost:8000](http://localhost:8000)
- **Interactive Swagger API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc Documentation**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 7. Docker Compose Production Deployment

The platform is fully containerized with Docker and Docker Compose:

```bash
# Build and start all services (PostgreSQL with PostGIS, Redis, Web App, Nginx)
docker compose up --build -d

# Check service status
docker compose ps

# View application logs
docker compose logs -f web
```

To stop the containers:
```bash
docker compose down
```

---

## 8. Verification & Automated Test Suite

A comprehensive test suite of 18 automated tests covers every core operational scenario:

1. `tests/test_auth.py`: User registration, authentication, invalid passwords, unauthorized dashboard protection.
2. `tests/test_emergency.py`: Emergency request submission, GPS coordinate validation, cancellation audit, complete 5-step trip progression.
3. `tests/test_allocation_engine.py`: Multi-criteria vehicle ranking, capacity mismatch disqualification, atomic double-assignment prevention, zero available vehicles handling.
4. `tests/test_tracking.py`: Driver on-duty toggle, authenticated GPS coordinate telemetry ingestion, stale GPS detection.
5. `tests/test_analytics.py`: Real database KPI aggregation accuracy, CSV incident export generation.
6. `tests/test_provider_fleet.py`: Provider organization listing, vehicle registration, and status updating.
7. `tests/test_concurrency.py`: High-concurrency simultaneous emergency request submissions without conflict.

### Running Tests
```bash
pytest -v tests
```

Result:
```
======================= 18 passed in 141.21s ========================
```

---

## 9. Real-Time Tracking & Telemetry Protocol

1. **Driver Device**: When toggled on-duty, the driver's browser invokes `navigator.geolocation.watchPosition` with explicit permission and transmits telemetry to `POST /api/v1/tracking/location`.
2. **Backend**: Validates coordinate ranges ($-90 \le \text{lat} \le 90$, $-180 \le \text{lon} \le 180$), verifies speed sanity ($\le 200\text{ km/h}$), updates `vehicle_locations`, flags staleness, and broadcasts to active WebSocket subscribers.
3. **Emergency Requester & Dispatcher UI**: Connects to `/ws/tracking/{emergency_id}` via WebSocket and smoothly animates the vehicle marker on an interactive Leaflet map without page refreshes.

---

## 10. External Integrations Health Monitor

Access `/admin/integrations` to view the live connectivity status of all configured services:
- **PostgreSQL & PostGIS**: Reports active SQL dialect and whether PostGIS spatial extensions are enabled.
- **OSRM Routing Engine**: Verifies reachability of the road network engine; automatically falls back to the high-precision Haversine mathematical routing model if unreachable.
- **SMTP Email Adapter**: Displays connection status to configured SMTP server or explicit `UNCONFIGURED` log mode.
- **SMS Gateway Adapter**: Displays configured gateway status or explicit `UNCONFIGURED` log mode.
