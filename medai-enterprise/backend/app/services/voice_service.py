"""
Voice Assistant Service for Module 14 — Speech-to-Text + Command Routing.
Uses SpeechRecognition library with Google Web Speech API for transcription.
Falls back to text-based processing if audio cannot be transcribed.
"""
import io
from typing import Dict, Any, Optional


class VoiceAssistantService:
    """
    Module 14: AI Voice Assistant.
    Converts spoken audio to text, parses medical commands, routes to actions.
    """

    COMMAND_MAP = {
        # Patient commands
        "open patient": "OPEN_PATIENT",
        "find patient": "SEARCH_PATIENT",
        "show patient": "OPEN_PATIENT",
        "patient history": "PATIENT_HISTORY",
        # Record/Report commands
        "show report": "SHOW_REPORT",
        "latest report": "LATEST_REPORT",
        "show mri": "SHOW_MRI",
        "show xray": "SHOW_XRAY",
        "show ecg": "SHOW_ECG",
        "show ct": "SHOW_CT",
        "upload report": "UPLOAD_REPORT",
        # Appointment commands
        "book appointment": "BOOK_APPOINTMENT",
        "cancel appointment": "CANCEL_APPOINTMENT",
        "show appointments": "LIST_APPOINTMENTS",
        "upcoming appointments": "LIST_APPOINTMENTS",
        # AI commands
        "analyze image": "AI_IMAGE_ANALYSIS",
        "analyze ecg": "AI_ECG_ANALYSIS",
        "predict risk": "AI_RISK_PREDICTION",
        "ask ai": "AI_CHAT",
        "ai consult": "AI_AGENT_CONSULT",
        # Navigation
        "go to dashboard": "NAVIGATE_DASHBOARD",
        "show analytics": "NAVIGATE_ANALYTICS",
        "open admin": "NAVIGATE_ADMIN",
        "show drugs": "NAVIGATE_DRUGS",
        # Comparison
        "compare reports": "COMPARE_REPORTS",
        "compare with last month": "COMPARE_REPORTS",
    }

    def transcribe_audio(self, audio_bytes: bytes, audio_format: str = "wav") -> Dict[str, Any]:
        """Transcribe audio bytes to text using SpeechRecognition."""
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            audio_file = io.BytesIO(audio_bytes)
            with sr.AudioFile(audio_file) as source:
                audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)
            return {"success": True, "transcript": text, "method": "Google Web Speech API"}
        except ImportError:
            return {"success": False, "transcript": "", "method": "SpeechRecognition not installed", "error": "pip install SpeechRecognition"}
        except Exception as e:
            return {"success": False, "transcript": "", "method": "fallback", "error": str(e)}

    def parse_command(self, transcript: str) -> Dict[str, Any]:
        """Parse a transcribed text into a structured command + extracted entities."""
        text_lower = transcript.lower().strip()
        matched_action = "UNKNOWN"
        matched_keyword = None

        for keyword, action in self.COMMAND_MAP.items():
            if keyword in text_lower:
                matched_action = action
                matched_keyword = keyword
                break

        # Extract patient name (words after "patient")
        patient_name = None
        if "patient" in text_lower:
            parts = text_lower.split("patient")
            if len(parts) > 1 and parts[1].strip():
                patient_name = parts[1].strip().split()[0].capitalize()

        # Extract month reference
        months = ["january", "february", "march", "april", "may", "june",
                  "july", "august", "september", "october", "november", "december"]
        referenced_month = next((m for m in months if m in text_lower), None)

        return {
            "transcript": transcript,
            "action": matched_action,
            "matched_keyword": matched_keyword,
            "entities": {
                "patient_name": patient_name,
                "month": referenced_month,
                "raw_text": transcript,
            },
            "response": self._generate_voice_response(matched_action, patient_name),
        }

    def process_voice_command(self, audio_bytes: bytes) -> Dict[str, Any]:
        """Full pipeline: audio → transcription → command parsing → action routing."""
        transcription = self.transcribe_audio(audio_bytes)

        if not transcription["success"] or not transcription.get("transcript"):
            # Demo mode: return a sample command
            return {
                "transcription": transcription,
                "command": {
                    "transcript": "[Demo] Open patient Rahul",
                    "action": "OPEN_PATIENT",
                    "entities": {"patient_name": "Rahul"},
                    "response": "Opening patient record for Rahul. Loading medical history and recent reports.",
                },
                "mode": "demo_fallback",
            }

        command = self.parse_command(transcription["transcript"])
        return {
            "transcription": transcription,
            "command": command,
            "mode": "live",
        }

    def _generate_voice_response(self, action: str, patient_name: Optional[str] = None) -> str:
        responses = {
            "OPEN_PATIENT": f"Opening patient record{' for ' + patient_name if patient_name else ''}. Loading medical history and recent reports.",
            "SEARCH_PATIENT": f"Searching for patient{' ' + patient_name if patient_name else ''}. Please wait.",
            "SHOW_REPORT": "Displaying the latest medical report. Use the filters to select a specific date range.",
            "LATEST_REPORT": "Here is the most recent report. AI analysis is available on the right panel.",
            "SHOW_MRI": "Loading brain MRI scan. Radiology AI analysis available.",
            "SHOW_XRAY": "Loading chest X-ray. AI pneumonia detection model is ready.",
            "SHOW_ECG": "Loading ECG trace. Heart rhythm AI analysis available.",
            "AI_CHAT": "Opening the MedAI Clinical Copilot. How can I assist with this case?",
            "BOOK_APPOINTMENT": "Opening the appointment booking calendar. Please select a time slot.",
            "LIST_APPOINTMENTS": "Showing upcoming appointments for the next 7 days.",
            "AI_RISK_PREDICTION": "Opening the risk prediction panel. Please enter patient vitals.",
            "NAVIGATE_ANALYTICS": "Navigating to the hospital analytics dashboard.",
            "COMPARE_REPORTS": "Loading report comparison view. Select two reports to compare.",
            "NAVIGATE_ADMIN": "Opening the admin panel. Administrator access required.",
        }
        return responses.get(action, f"Command '{action}' received. Processing your request.")


voice_service = VoiceAssistantService()
