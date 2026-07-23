import re
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.schemas.dl_schemas import NLSQLResponse


class NLSQLService:
    """Translates natural language questions to safe read-only SQL SELECT queries."""

    FORBIDDEN_KEYWORDS = ["insert", "update", "delete", "drop", "alter", "truncate", "create", "grant", "revoke"]

    def _validate_text(self, text_input: str):
        cleaned = text_input.lower()
        for kw in self.FORBIDDEN_KEYWORDS:
            if re.search(r"\b" + kw + r"\b", cleaned):
                raise ValueError(f"Security restriction: Forbidden action '{kw.upper()}' detected.")

    def _generate_sql(self, query: str) -> str:
        q = query.lower()
        if "patient" in q:
            if "o+" in q or "blood" in q:
                return "SELECT id, first_name, last_name, gender, blood_type, phone FROM patients WHERE blood_type = 'O+' LIMIT 50;"
            elif "female" in q:
                return "SELECT id, first_name, last_name, gender, phone FROM patients WHERE gender = 'female' LIMIT 50;"
            elif "male" in q:
                return "SELECT id, first_name, last_name, gender, phone FROM patients WHERE gender = 'male' LIMIT 50;"
            else:
                return "SELECT id, first_name, last_name, date_of_birth, gender, blood_type FROM patients LIMIT 50;"
        elif "doctor" in q:
            return "SELECT id, user_id, specialization, department, license_number FROM doctors LIMIT 50;"
        elif "appointment" in q:
            return "SELECT id, patient_id, doctor_id, appointment_date, status, reason FROM appointments LIMIT 50;"
        elif "record" in q or "xray" in q or "report" in q:
            return "SELECT id, patient_id, title, category, file_path FROM medical_records LIMIT 50;"
        elif "user" in q:
            return "SELECT id, email, full_name, role, is_active FROM users LIMIT 50;"
        else:
            return "SELECT id, first_name, last_name, blood_type, phone FROM patients LIMIT 20;"

    async def execute_nl_query(self, natural_query: str, db: AsyncSession) -> NLSQLResponse:
        self._validate_text(natural_query)
        sql = self._generate_sql(natural_query)
        self._validate_text(sql)

        result = await db.execute(text(sql))
        columns = list(result.keys()) if hasattr(result, "keys") else []
        rows = result.fetchall()

        dict_rows = [dict(zip(columns, row)) for row in rows]

        return NLSQLResponse(
            natural_query=natural_query,
            generated_sql=sql,
            columns=columns,
            results=dict_rows,
            execution_status="success",
        )


nl_sql_service = NLSQLService()
