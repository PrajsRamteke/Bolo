"""Shared script, voice and delivery definitions. No GPU dependencies."""
from dataclasses import dataclass
from pathlib import Path
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from hinglish import normalize

ROOT = Path(__file__).resolve().parent
TAKES = ROOT / 'recordings'
DEMO = ROOT / 'sample'
LIMIT = 5000
RATE = 24000
EXAMPLE = """मेरी पहली salary आई, तो मैंने पापा से पूछा, “आपको क्या चाहिए?”

उन्होंने कहा, “बस इस Sunday थोड़ा टाइम निकाल लेना।”

मैं उनके लिए एक महँगी watch खरीदने वाला था। उन्हें तो बस मेरे साथ थोड़ा वक़्त चाहिए था।"""

VOICES = {
    'arjun': 'Warm, expressive',
    'meera': 'Clear, composed',
    'kabir': 'Deep, measured',
    'kavya': 'Soft, gentle',
    'rohan': 'Bright, lively',
}


@dataclass(frozen=True)
class Delivery:
    reference: str
    label: str
    prompt_end: float
    expression: float
    temperature: float
    pause: float


# Prompt cuts fall in real pauses between complete phrases in the user's clips.
STYLES = {
    'storytelling': Delivery('business', 'The offer', 4.67, .60, .69, .32),
    'conversational': Delivery('office', 'The resignation', 6.37, .46, .68, .28),
    'reflective': Delivery('relationship', 'Old messages', 6.04, .41, .67, .40),
    'heartfelt': Delivery('station', 'The train ticket', 4.61, .54, .67, .34),
}


def reference(voice, style):
    if voice == 'arjun':
        return ROOT / 'references/arjun' / (STYLES[style].reference + '.mp3')
    return ROOT / 'references/extras' / (voice + '.wav')


class Script(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    text: str = Field(min_length=1, max_length=LIMIT)
    mode: Literal['auto', 'hindi', 'literal'] = 'auto'

    @field_validator('text')
    @classmethod
    def readable(cls, value):
        if not re.search('[a-zA-Z0-9अ-ह०-९]', value):
            raise ValueError('Add some Hindi or English words to your script.')
        if re.search(r'\S{201}', value):
            raise ValueError('Add spaces to break up very long words.')
        return value

    def spoken(self):
        text = normalize(self.text, self.mode)
        # The multilingual checkpoint otherwise lengthens the first vowel in salary.
        if self.mode != 'literal' and re.search('[अ-ह]', text):
            text = re.sub(r'\bsalary\b', 'सैलरी', text, flags=re.I)
        return text


class Take(Script):
    voice: Literal['arjun', 'meera', 'kabir', 'kavya', 'rohan'] = 'arjun'
    style: Literal['storytelling', 'conversational', 'reflective', 'heartfelt'] = 'storytelling'
    speed: float = Field(default=1.0, ge=.75, le=1.35)
    # Relative to the natural expression of each performance.
    intensity: int = Field(default=50, ge=0, le=100)
    pause: float | None = Field(default=None, ge=.1, le=1.2)


@dataclass(frozen=True)
class Phrase:
    text: str
    gap: float


def phrases(take):
    """Keep short sentences in context. Split long lines on clauses or word boundaries."""
    text = take.spoken().translate(str.maketrans('।॥“”‘’', '..""\'\''))
    pause = take.pause if take.pause is not None else STYLES[take.style].pause
    result = []
    for paragraph in re.split(r'\n\s*\n', text):
        words = ' '.join(paragraph.split())
        # A full stop in a decimal or abbreviation isn't a speech boundary.
        sentences = re.split(r'(?<=[?!\.])\s+|(?<=[?!.]")\s+', words)
        buffer = ''
        for sentence in sentences:
            sentence = sentence.replace('"', '').strip()
            if not re.search(r'[a-zA-Z0-9अ-ह०-९]', sentence):
                continue
            while len(sentence) > 175:
                cuts = [m.end() for m in re.finditer(r'[,;:—]\s+', sentence) if 52 < m.end() <= 165]
                cut = cuts[-1] if cuts else sentence.rfind(' ', 0, 156)
                if cut < 1:
                    cut = sentence.find(' ')
                    if cut < 1:
                        break
                if buffer:
                    result.append(Phrase(buffer, pause))
                    buffer = ''
                result.append(Phrase(sentence[:cut].strip(), min(.18, pause)))
                sentence = sentence[cut:].strip()
            if buffer and (len(buffer) >= 33 and len(sentence) > 27 or len(buffer)+len(sentence) > 125):
                result.append(Phrase(buffer, pause))
                buffer = ''
            buffer = (buffer + ' ' + sentence).strip()
        if buffer:
            result.append(Phrase(buffer, pause + .08))
    if not result:
        raise ValueError('The script needs a spoken sentence.')
    return result
