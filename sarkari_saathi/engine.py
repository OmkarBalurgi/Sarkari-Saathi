"""Core logic: no UI code here, so it can be reused from the web app, the CLI or an API."""
import os
import time
from typing import List, Optional, Tuple, Union

from google import genai
from google.genai import types

from . import prompts
from .config import DEFAULT_LANGUAGE, DEFAULT_MODEL, LANGUAGES
from .imaging import prepare_image
from .schema import Analysis

History = List[Tuple[str, str]]  # ("user" | "model", text)


class SarkariSaathi:
    def __init__(self, api_key: Optional[str] = None, model: str = DEFAULT_MODEL, client=None):
        key = api_key or os.getenv("GEMINI_API_KEY")
        if client is None and not key:
            raise ValueError("Set GEMINI_API_KEY (get a free key at https://aistudio.google.com).")
        self.client = client or genai.Client(api_key=key)
        self.model = model

    def _generate(self, **kwargs):
        for attempt in range(3):
            try:
                return self.client.models.generate_content(model=self.model, **kwargs)
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)

    def analyse(self, image: bytes, lang: str = DEFAULT_LANGUAGE) -> Analysis:
        """Photo in, validated Analysis out."""
        self._check_lang(lang)
        resp = self._generate(
            contents=[types.Part.from_bytes(data=prepare_image(image), mime_type="image/jpeg"),
                      prompts.analyse_request(lang)],
            config=types.GenerateContentConfig(
                system_instruction=prompts.system_prompt(lang),
                response_mime_type="application/json",
                response_schema=Analysis,
                temperature=0.2,
            ),
        )
        if isinstance(resp.parsed, Analysis):
            return resp.parsed
        return Analysis.model_validate_json(resp.text)

    def ask(self, image: bytes, analysis: Analysis, question: Union[str, bytes],
            history: Optional[History] = None, lang: str = DEFAULT_LANGUAGE) -> str:
        """Follow-up question. `question` is text, or WAV audio bytes for a spoken question."""
        self._check_lang(lang)
        text = types.Part.from_text
        contents = [
            types.Content(role="user", parts=[
                types.Part.from_bytes(data=prepare_image(image), mime_type="image/jpeg"),
                text(text="This is the reference document.")]),
            types.Content(role="model", parts=[text(text="Understood.")]),
        ]
        for role, msg in history or []:
            contents.append(types.Content(role=role, parts=[text(text=msg)]))
        q = (types.Part.from_bytes(data=question, mime_type="audio/wav")
             if isinstance(question, bytes) else text(text=question))
        contents.append(types.Content(role="user", parts=[q]))
        resp = self._generate(
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=prompts.followup_system(lang, analysis.model_dump_json()),
                temperature=0.3),
        )
        return resp.text

    @staticmethod
    def _check_lang(lang: str):
        if lang not in LANGUAGES:
            raise ValueError(f"Unsupported language '{lang}'. Choose from: {', '.join(LANGUAGES)}")
