"""Le contrat des données : toute ligne qui ne le respecte pas est refusée."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

SourceType = Literal["reference", "methode", "video", "article"]
Disease = Literal["endometriose", "sopk"]
Language = Literal["fr", "en", "ar", "derja_tn", "darija_ma"]
Theme = Literal[
    "definition",
    "frequence",
    "cause",
    "symptomes",
    "diagnostic",
    "traitement",
    "alimentation",
    "fertilite",
    "complications",
]
Label = Literal["correcte", "incorrecte", "trompeuse", "non_verifiable"]

LABELS: tuple[str, ...] = ("correcte", "incorrecte", "trompeuse", "non_verifiable")


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Source(Strict):
    source_id: str = Field(pattern=r"^[RVA]\d{2}$")
    title: str = Field(min_length=3)
    source_type: SourceType
    disease: Disease
    language: Language
    url: HttpUrl
    publisher: str = Field(min_length=2)
    region: str = Field(min_length=2)
    rights: str = Field(min_length=3)


class Claim(Strict):
    claim_id: str = Field(pattern=r"^C\d{4}$")
    source_id: str = Field(pattern=r"^[VA]\d{2}$")
    claim_fr: str = Field(min_length=10, max_length=300)
    location: str = Field(min_length=2)
    theme: Theme
    extraction: Literal["ia", "humain"]
    checked_against_source: bool


class Annotation(Strict):
    claim_id: str = Field(pattern=r"^C\d{4}$")
    annotator: str = Field(pattern=r"^[a-z0-9_]{2,20}$")
    label: Label
    reference_id: str | None = Field(default=None, pattern=r"^R\d{2}$")
    reference_location: str | None = None
    comment: str | None = None
