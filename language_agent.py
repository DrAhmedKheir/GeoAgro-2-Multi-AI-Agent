from geoagro.schemas import Language


class MultilingualCommunicationAgent:
    """
    NLP/Multilingual Agent.

    Roles:
    - Language detection
    - Intent-aware simplification
    - Translation
    - Farmer-friendly phrasing
    - Future: speech-to-text and text-to-speech
    """

    def translate(self, text: str, language: Language) -> str:
        if language == "Arabic":
            return self._to_arabic_template(text)
        if language == "French":
            return "[French advisory] " + text
        if language == "Hindi":
            return "[Hindi advisory] " + text
        if language == "Darija":
            return "[Darija advisory] " + text
        return text

    def _to_arabic_template(self, text: str) -> str:
        out = text
        replacements = {
            "Irrigate tomorrow": "يُنصح بالري غدًا",
            "with": "بكمية",
            "mm": "مم",
            "because soil moisture is low and no rainfall is expected.": "لأن رطوبة التربة منخفضة ولا يُتوقع هطول أمطار.",
            "No irrigation is required in the next 48 hours.": "لا توجد حاجة للري خلال الـ 48 ساعة القادمة.",
            "Expert review is required before sending final recommendation.": "يلزم مراجعة الخبير قبل إرسال التوصية النهائية.",
        }
        for k, v in replacements.items():
            out = out.replace(k, v)
        return out
