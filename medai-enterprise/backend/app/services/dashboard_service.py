from typing import Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import date, datetime, timedelta

from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.appointment import Appointment, AppointmentStatus
from app.models.medical_record import MedicalRecord
from app.models.audit_log import AuditLog
from app.models.notification import Notification


class DashboardService:
    """Dashboard data aggregation service for Module 2 — Doctor, Admin, Patient dashboards."""

    async def get_doctor_dashboard(self, doctor_id: int, db: AsyncSession) -> Dict[str, Any]:
        today = date.today()
        today_start = datetime.combine(today, datetime.min.time())
        today_end = datetime.combine(today, datetime.max.time())

        # Today's appointments
        today_appts_res = await db.execute(
            select(func.count(Appointment.id)).where(
                Appointment.doctor_id == doctor_id,
                Appointment.appointment_date >= today_start,
                Appointment.appointment_date <= today_end,
            )
        )
        today_appointments = today_appts_res.scalar() or 0

        # Upcoming (next 7 days)
        upcoming_res = await db.execute(
            select(Appointment)
            .where(
                Appointment.doctor_id == doctor_id,
                Appointment.appointment_date >= datetime.now(),
                Appointment.appointment_date <= datetime.now() + timedelta(days=7),
                Appointment.status == AppointmentStatus.confirmed,
            )
            .order_by(Appointment.appointment_date)
            .limit(5)
        )
        upcoming_appointments = [
            {
                "id": a.id,
                "patient_id": a.patient_id,
                "appointment_date": a.appointment_date.isoformat() if a.appointment_date else None,
                "reason": a.reason,
                "status": a.status.value,
            }
            for a in upcoming_res.scalars().all()
        ]

        # AI usage count (audit logs for this doctor)
        ai_usage_res = await db.execute(
            select(func.count(AuditLog.id)).where(
                AuditLog.user_id == doctor_id,
                AuditLog.action.in_(["AI_CHAT", "AI_RAG_QUERY", "AI_IMAGE_ANALYSIS", "AI_AGENT_CONSULT"]),
            )
        )
        ai_usage_count = ai_usage_res.scalar() or 0

        # Recent medical records for this doctor
        recent_records_res = await db.execute(
            select(MedicalRecord)
            .where(MedicalRecord.doctor_id == doctor_id)
            .order_by(MedicalRecord.id.desc())
            .limit(5)
        )
        recent_records = [
            {"id": r.id, "title": r.title, "category": r.category, "patient_id": r.patient_id}
            for r in recent_records_res.scalars().all()
        ]

        # Unread notifications
        notif_res = await db.execute(
            select(func.count(Notification.id)).where(
                Notification.user_id == doctor_id,
                Notification.is_read == False,
            )
        )
        unread_notifications = notif_res.scalar() or 0

        return {
            "today_appointments": today_appointments,
            "upcoming_appointments": upcoming_appointments,
            "ai_usage_count": ai_usage_count,
            "recent_records": recent_records,
            "unread_notifications": unread_notifications,
            "critical_cases": [
                {"patient_id": 1, "name": "Demo Patient", "alert": "High readmission risk (82%)", "severity": "critical"}
            ],
        }

    async def get_admin_dashboard(self, db: AsyncSession) -> Dict[str, Any]:
        total_patients = (await db.execute(select(func.count(Patient.id)))).scalar() or 0
        total_doctors = (await db.execute(select(func.count(Doctor.id)))).scalar() or 0
        total_appointments = (await db.execute(select(func.count(Appointment.id)))).scalar() or 0
        total_records = (await db.execute(select(func.count(MedicalRecord.id)))).scalar() or 0
        total_ai_requests = (
            await db.execute(
                select(func.count(AuditLog.id)).where(
                    AuditLog.action.in_(["AI_CHAT", "AI_RAG_QUERY", "AI_IMAGE_ANALYSIS", "AI_AGENT_CONSULT", "AI_RISK_PREDICTION"])
                )
            )
        ).scalar() or 0

        return {
            "total_patients": total_patients,
            "total_doctors": total_doctors,
            "total_appointments": total_appointments,
            "total_records": total_records,
            "total_ai_requests": total_ai_requests,
            "revenue_demo": total_appointments * 150,  # $150 per appointment (demo)
            "bed_occupancy_rate": 78.4,
            "system_uptime_hours": 720,
            "disease_trends": {
                "Pneumonia": 42, "Hypertension": 95, "Type 2 Diabetes": 68,
                "COVID-19": 14, "Asthma": 29, "Heart Disease": 37,
            },
            "monthly_admissions": [45, 52, 61, 58, 70, 83, 76, 90, 88, 95, 102, 110],
        }

    async def get_patient_dashboard(self, patient_id: int, user_id: int, db: AsyncSession) -> Dict[str, Any]:
        # Patient's appointments
        appts_res = await db.execute(
            select(Appointment)
            .where(Appointment.patient_id == patient_id)
            .order_by(Appointment.appointment_date.desc())
            .limit(5)
        )
        appointments = [
            {
                "id": a.id,
                "doctor_id": a.doctor_id,
                "appointment_date": a.appointment_date.isoformat() if a.appointment_date else None,
                "status": a.status.value,
                "reason": a.reason,
            }
            for a in appts_res.scalars().all()
        ]

        # Patient's medical records
        records_res = await db.execute(
            select(MedicalRecord)
            .where(MedicalRecord.patient_id == patient_id)
            .order_by(MedicalRecord.id.desc())
            .limit(5)
        )
        records = [
            {"id": r.id, "title": r.title, "category": r.category, "created_at": r.created_at.isoformat() if r.created_at else None}
            for r in records_res.scalars().all()
        ]

        # Unread notifications
        notif_res = await db.execute(
            select(func.count(Notification.id)).where(
                Notification.user_id == user_id,
                Notification.is_read == False,
            )
        )

        return {
            "upcoming_appointments": appointments,
            "recent_records": records,
            "unread_notifications": notif_res.scalar() or 0,
            "ai_health_summary": "Your last AI health assessment indicates stable vital indicators. Next follow-up recommended in 30 days.",
            "prescriptions_count": len(records),
        }


dashboard_service = DashboardService()
