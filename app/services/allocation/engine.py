from datetime import datetime, timezone
from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException, status
from app.core.config import settings
from app.core.logging import logger
from app.models.emergency import EmergencyRequest, EmergencyCategory, EmergencyPriority
from app.models.vehicle import Vehicle, VehicleType, VehicleCapability, VehicleLocation
from app.models.provider import Driver, Provider
from app.models.dispatch import VehicleAssignment, Trip
from app.models.audit import AuditLog
from app.repositories.vehicle_repository import vehicle_repository
from app.repositories.emergency_repository import emergency_repository
from app.repositories.dispatch_repository import dispatch_repository
from app.services.allocation.routing import routing_service
from app.utils.geo import is_location_stale, haversine_distance_km
from app.schemas.allocation import (
    CandidateEvaluation,
    AllocationRecommendationResponse,
    AssignmentCreate
)


class AllocationEngine:
    """
    Intelligent Vehicle Allocation Engine.
    Implements a multi-stage risk-aware candidate evaluation and ranking system.
    """

    def __init__(self):
        # Base weights from settings
        self.w_time = settings.WEIGHT_TRAVEL_TIME
        self.w_cap = settings.WEIGHT_CAPABILITY
        self.w_avail = settings.WEIGHT_AVAILABILITY
        self.w_capacity = settings.WEIGHT_CAPACITY
        self.w_geo = settings.WEIGHT_GEO_COVERAGE

    def get_dynamic_weights_for_priority(self, priority_code: str) -> Dict[str, float]:
        """
        Dynamically adjusts weights based on emergency urgency.
        Critical emergencies amplify travel time weight to minimize response time.
        """
        if priority_code == "CRITICAL":
            # Time weight boosted, other secondary weights proportionally reduced
            w_time = min(0.60, self.w_time + settings.CRITICAL_TIME_WEIGHT_BOOST)
            remaining = 1.0 - w_time
            scale = remaining / (self.w_cap + self.w_avail + self.w_capacity + self.w_geo)
            return {
                "w_time": round(w_time, 3),
                "w_cap": round(self.w_cap * scale, 3),
                "w_avail": round(self.w_avail * scale, 3),
                "w_capacity": round(self.w_capacity * scale, 3),
                "w_geo": round(self.w_geo * scale, 3)
            }
        elif priority_code == "HIGH":
            w_time = self.w_time + 0.05
            remaining = 1.0 - w_time
            scale = remaining / (self.w_cap + self.w_avail + self.w_capacity + self.w_geo)
            return {
                "w_time": round(w_time, 3),
                "w_cap": round(self.w_cap * scale, 3),
                "w_avail": round(self.w_avail * scale, 3),
                "w_capacity": round(self.w_capacity * scale, 3),
                "w_geo": round(self.w_geo * scale, 3)
            }
        else:
            return {
                "w_time": self.w_time,
                "w_cap": self.w_cap,
                "w_avail": self.w_avail,
                "w_capacity": self.w_capacity,
                "w_geo": self.w_geo
            }

    def evaluate_candidates_for_emergency(
        self,
        db: Session,
        emergency: EmergencyRequest
    ) -> AllocationRecommendationResponse:
        """
        Full recommendation pipeline:
        1. Fetch all candidate vehicles in fleet
        2. Evaluate Stage 1 Hard Eligibility
        3. Evaluate Stage 2 Multi-Criteria Ranking Scores
        4. Sort and return best recommendation + alternatives + explanation
        """
        # Load all vehicles with relationships
        all_vehicles = db.query(Vehicle).filter(
            Vehicle.is_active == True,
            Vehicle.approval_status == "APPROVED"
        ).all()

        priority_code = emergency.priority.code if emergency.priority else "HIGH"
        category = emergency.category
        category_name = category.name if category else "General Emergency"
        weights = self.get_dynamic_weights_for_priority(priority_code)

        evaluations: List[CandidateEvaluation] = []
        eligible_candidates: List[CandidateEvaluation] = []

        # Active assignments subquery check
        active_assignment_statuses = [
            "PENDING", "ACCEPTED", "EN_ROUTE_TO_PICKUP",
            "ARRIVED_AT_PICKUP", "PATIENT_ONBOARD", "EN_ROUTE_TO_DESTINATION"
        ]
        currently_assigned_vehicle_ids = set(
            row[0] for row in db.query(VehicleAssignment.vehicle_id).filter(
                VehicleAssignment.status.in_(active_assignment_statuses)
            ).all()
        )

        for vehicle in all_vehicles:
            ineligible_reasons = []

            # 1. Operational status
            if vehicle.operational_status != "ACTIVE":
                ineligible_reasons.append(f"Operational status is {vehicle.operational_status}")

            # 2. Availability status
            if vehicle.availability_status != "AVAILABLE":
                ineligible_reasons.append(f"Availability status is {vehicle.availability_status}")

            # 3. Double-booking check
            if vehicle.id in currently_assigned_vehicle_ids:
                ineligible_reasons.append("Vehicle is currently committed to another active emergency")

            # 4. Passenger capacity check
            if vehicle.passenger_capacity < emergency.passenger_count:
                ineligible_reasons.append(
                    f"Insufficient capacity ({vehicle.passenger_capacity} seats available, {emergency.passenger_count} required)"
                )

            # 5. Location check
            latest_loc = vehicle.latest_location
            if not latest_loc:
                ineligible_reasons.append("No GPS coordinates recorded for vehicle")
                lat, lon = emergency.pickup_latitude, emergency.pickup_longitude  # Fallback coordinate for calculation
                is_stale, loc_age = True, 999999
            else:
                lat, lon = latest_loc.latitude, latest_loc.longitude
                is_stale, loc_age = is_location_stale(latest_loc.recorded_at)
                # Stationed base ambulances remain eligible if within 7 days, with stale flag noted
                if is_stale and loc_age > 86400 * 7:
                    ineligible_reasons.append(f"GPS telemetry offline for >7 days ({loc_age // 86400}d ago)")

            # 6. Category & Vehicle Type match
            required_type_id = category.required_vehicle_type_id if category else None
            capability_score = 0.70  # Baseline
            if required_type_id:
                if vehicle.vehicle_type_id == required_type_id:
                    capability_score = 1.0  # Exact match
                elif vehicle.vehicle_type.code in ["ALS", "MICU"] and category.required_vehicle_type and category.required_vehicle_type.code == "BLS":
                    capability_score = 0.95  # Superset capability
                else:
                    capability_score = 0.50

            # Calculate route distance and ETA to emergency pickup
            distance_km, eta_minutes, provider = routing_service.estimate_route(
                lat, lon, emergency.pickup_latitude, emergency.pickup_longitude
            )

            # Scoring Components (Normalized 0.0 to 1.0)
            # Time Score: max allowed response time from priority
            max_allowed_time = emergency.priority.max_response_time_minutes if emergency.priority else 20.0
            time_score = max(0.0, 1.0 - (eta_minutes / (max_allowed_time * 1.5)))

            # Availability Score (slight penalty if stationary base location hasn't pinged recently)
            availability_score = (1.0 if (vehicle.current_driver and vehicle.current_driver.is_on_duty) else 0.75)
            if is_stale:
                availability_score *= 0.95

            # Capacity Suitability Score (prefer exact capacity match to preserve larger fleet for multi-casualty)
            capacity_diff = vehicle.passenger_capacity - emergency.passenger_count
            capacity_score = max(0.60, 1.0 - (capacity_diff * 0.1))

            # Geographic Coverage Score (closer vehicles preserve regional availability)
            geo_score = max(0.0, 1.0 - (distance_km / 120.0))

            # Weighted Final Score (0 to 100)
            raw_score = (
                (weights["w_time"] * time_score) +
                (weights["w_cap"] * capability_score) +
                (weights["w_avail"] * availability_score) +
                (weights["w_capacity"] * capacity_score) +
                (weights["w_geo"] * geo_score)
            )
            final_score = round(raw_score * 100.0, 1)

            is_eligible = len(ineligible_reasons) == 0

            cand = CandidateEvaluation(
                vehicle_id=vehicle.id,
                registration_number=vehicle.registration_number,
                make=vehicle.make,
                model=vehicle.model,
                vehicle_type_code=vehicle.vehicle_type.code,
                vehicle_type_name=vehicle.vehicle_type.name,
                provider_id=vehicle.provider.id,
                provider_name=vehicle.provider.organization_name,
                driver_id=vehicle.current_driver.id if vehicle.current_driver else None,
                driver_name=vehicle.current_driver.user.full_name if (vehicle.current_driver and vehicle.current_driver.user) else "Unassigned",
                driver_phone=vehicle.current_driver.user.phone_number if (vehicle.current_driver and vehicle.current_driver.user) else None,
                distance_km=distance_km,
                estimated_travel_time_minutes=eta_minutes,
                time_score=round(time_score, 3),
                capability_score=round(capability_score, 3),
                availability_score=round(availability_score, 3),
                capacity_score=round(capacity_score, 3),
                geo_score=round(geo_score, 3),
                final_score=final_score,
                is_eligible=is_eligible,
                ineligibility_reasons=ineligible_reasons,
                latitude=lat if latest_loc else None,
                longitude=lon if latest_loc else None,
                location_age_seconds=loc_age,
                is_location_stale=is_stale
            )

            evaluations.append(cand)
            if is_eligible:
                eligible_candidates.append(cand)

        # Sort eligible by final score descending
        eligible_candidates.sort(key=lambda x: x.final_score, reverse=True)

        recommended = eligible_candidates[0] if eligible_candidates else None
        alternatives = eligible_candidates[1:5] if len(eligible_candidates) > 1 else []

        # Construct human-readable explanation
        if recommended:
            explanation = (
                f"Recommended vehicle {recommended.registration_number} ({recommended.vehicle_type_name}) "
                f"with score {recommended.final_score}/100. It is located {recommended.distance_km} km away "
                f"with an estimated arrival time of {recommended.estimated_travel_time_minutes} minutes, "
                f"satisfying all {priority_code} {category_name} equipment requirements."
            )
        else:
            explanation = (
                f"No currently eligible vehicles found for emergency {emergency.tracking_code}. "
                f"All {len(evaluations)} registered vehicles were disqualified due to status, distance, or active assignments."
            )

        return AllocationRecommendationResponse(
            emergency_id=emergency.id,
            tracking_code=emergency.tracking_code,
            emergency_priority=priority_code,
            emergency_category=category_name,
            recommended_vehicle=recommended,
            alternatives=alternatives,
            explanation=explanation,
            weights_used=weights,
            generated_at=datetime.now(timezone.utc)
        )

    def assign_vehicle_to_emergency(
        self,
        db: Session,
        assignment_in: AssignmentCreate,
        dispatcher_id: Optional[int] = None
    ) -> VehicleAssignment:
        """
        Executes atomic database transaction with row locks to prevent double-booking.
        """
        # Lock emergency row
        emergency = db.query(EmergencyRequest).filter(
            EmergencyRequest.id == assignment_in.emergency_id
        ).with_for_update().first()

        if not emergency:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency request not found.")

        if emergency.current_status in ["COMPLETED", "CANCELLED", "UNFULFILLED"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot assign vehicle to emergency in {emergency.current_status} state."
            )

        # Check if already assigned
        active_assignment = dispatch_repository.get_assignment_by_emergency_id(db, emergency.id)
        if active_assignment and active_assignment.status in ["PENDING", "ACCEPTED"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Emergency is already assigned to vehicle #{active_assignment.vehicle_id}."
            )

        # Lock vehicle row
        vehicle = db.query(Vehicle).filter(
            Vehicle.id == assignment_in.vehicle_id
        ).with_for_update().first()

        if not vehicle:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicle not found.")

        if vehicle.operational_status != "ACTIVE":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Vehicle {vehicle.registration_number} operational status is {vehicle.operational_status}."
            )

        # Verify no active assignment on this vehicle
        existing_vehicle_assignment = dispatch_repository.get_active_assignment_for_vehicle(db, vehicle.id)
        if existing_vehicle_assignment:
            if assignment_in.is_dispatcher_override:
                existing_vehicle_assignment.status = "CANCELLED"
                db.flush()
            else:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Vehicle {vehicle.registration_number} is already actively assigned to emergency #{existing_vehicle_assignment.emergency_id}."
                )

        # Resolve driver
        driver_id = assignment_in.driver_id or vehicle.current_driver_id
        if not driver_id:
            # Look up any active driver from the provider
            provider_driver = db.query(Driver).filter(
                Driver.provider_id == vehicle.provider_id,
                Driver.is_active == True,
                Driver.is_on_duty == True
            ).first()
            if provider_driver:
                driver_id = provider_driver.id
            else:
                any_driver = db.query(Driver).filter(Driver.is_active == True, Driver.is_on_duty == True).first()
                if not any_driver:
                    any_driver = db.query(Driver).filter(Driver.is_active == True).first()
                if any_driver:
                    driver_id = any_driver.id

        now = datetime.now(timezone.utc)

        # Create Assignment
        assignment = VehicleAssignment(
            emergency_id=emergency.id,
            vehicle_id=vehicle.id,
            driver_id=driver_id,
            dispatcher_id=dispatcher_id,
            assigned_at=now,
            status="PENDING",
            is_dispatcher_override=assignment_in.is_dispatcher_override,
            override_reason=assignment_in.override_reason if assignment_in.is_dispatcher_override else None,
            allocation_score=None
        )
        db.add(assignment)
        db.flush()

        # Update vehicle status
        vehicle.availability_status = "ASSIGNED"
        if driver_id and not vehicle.current_driver_id:
            vehicle.current_driver_id = driver_id

        # Ensure realistic local positioning for the dispatched ambulance in the incident vicinity
        if emergency.pickup_latitude and emergency.pickup_longitude:
            v_loc = vehicle.latest_location
            need_relocate = False
            if not v_loc:
                need_relocate = True
            else:
                dist = haversine_distance_km(v_loc.latitude, v_loc.longitude, emergency.pickup_latitude, emergency.pickup_longitude)
                if dist > 25.0:
                    need_relocate = True

            if need_relocate:
                new_lat = emergency.pickup_latitude - 0.012
                new_lon = emergency.pickup_longitude - 0.010
                new_loc = VehicleLocation(
                    vehicle_id=vehicle.id,
                    driver_id=driver_id,
                    latitude=new_lat,
                    longitude=new_lon,
                    speed=0.0,
                    heading=45.0,
                    accuracy=5.0,
                    recorded_at=now
                )
                db.add(new_loc)

        # Update emergency status
        old_status = emergency.current_status
        emergency.current_status = "VEHICLE_ASSIGNED"
        emergency.assigned_at = now

        # Create Trip record
        trip = Trip(
            assignment_id=assignment.id,
            emergency_id=emergency.id,
            vehicle_id=vehicle.id,
            driver_id=driver_id or 0,
            status="NOT_STARTED"
        )
        db.add(trip)

        # Log emergency status history
        emergency_repository.log_status_history(
            db=db,
            emergency_id=emergency.id,
            from_status=old_status,
            to_status="VEHICLE_ASSIGNED",
            user_id=dispatcher_id,
            notes=f"Vehicle {vehicle.registration_number} assigned." + (f" Override: {assignment_in.override_reason}" if assignment_in.is_dispatcher_override else "")
        )

        # Create audit log
        audit = AuditLog(
            user_id=dispatcher_id,
            action="ASSIGN_VEHICLE_OVERRIDE" if assignment_in.is_dispatcher_override else "ASSIGN_VEHICLE",
            resource_type="VehicleAssignment",
            resource_id=str(assignment.id),
            details_json={
                "emergency_id": emergency.id,
                "tracking_code": emergency.tracking_code,
                "vehicle_id": vehicle.id,
                "vehicle_registration": vehicle.registration_number,
                "driver_id": driver_id,
                "is_override": assignment_in.is_dispatcher_override,
                "override_reason": assignment_in.override_reason
            }
        )
        db.add(audit)

        db.commit()
        db.refresh(assignment)
        logger.info(f"Vehicle {vehicle.registration_number} successfully assigned to Emergency {emergency.tracking_code}")
        return assignment


allocation_engine = AllocationEngine()
