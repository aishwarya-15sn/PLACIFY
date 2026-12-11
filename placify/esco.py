
"""ESCO occupation and skill catalogue for universal career support."""

import csv
import re
from functools import lru_cache
from pathlib import Path

DATA_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "esco"
)

OCCUPATIONS_FILE = DATA_DIR / "occupations_en.csv"
SKILLS_FILE = DATA_DIR / "skills_en.csv"
RELATIONS_FILE = DATA_DIR / "occupationSkillRelations_en.csv"


@lru_cache(maxsize=1)
def load_data():
    """Load ESCO CSV files once and cache them."""

    for path in (
        OCCUPATIONS_FILE,
        SKILLS_FILE,
        RELATIONS_FILE,
    ):
        if not path.is_file():
            raise FileNotFoundError(
                f"ESCO dataset not found: {path}"
            )

    with OCCUPATIONS_FILE.open(
        encoding="utf-8-sig", newline=""
    ) as file:
        occupations = list(csv.DictReader(file))

    with SKILLS_FILE.open(
        encoding="utf-8-sig", newline=""
    ) as file:
        skills = list(csv.DictReader(file))

    with RELATIONS_FILE.open(
        encoding="utf-8-sig", newline=""
    ) as file:
        relations = list(csv.DictReader(file))

    occupations_by_uri = {
        row["conceptUri"]: row
        for row in occupations
        if row.get("conceptUri")
    }

    skills_by_uri = {
        row["conceptUri"]: row
        for row in skills
        if row.get("conceptUri")
    }

    return occupations_by_uri, skills_by_uri, relations



# Engineering-only career tracks. ISCO groups provide the primary classification;
# occupation names/aliases catch specialised roles that span multiple groups.
DOMAINS = [
    {"key": "software_it", "name": "Software & IT"},
    {"key": "electronics_semiconductor", "name": "Electronics & Semiconductor"},
    {"key": "embedded_firmware_iot", "name": "Embedded, Firmware & IoT"},
    {"key": "electrical_power", "name": "Electrical & Power Engineering"},
    {"key": "mechanical_manufacturing", "name": "Mechanical, Automotive & Manufacturing"},
    {"key": "civil_infrastructure", "name": "Civil & Infrastructure"},
    {"key": "aerospace_avionics", "name": "Aerospace & Avionics"},
    {"key": "automation_robotics", "name": "Robotics, Automation & Control"},
]

DOMAIN_BASE_ROLE = {
    "software_it": "sde",
    "electronics_semiconductor": "sde",
    "embedded_firmware_iot": "sde",
    "electrical_power": "sde",
    "mechanical_manufacturing": "sde",
    "civil_infrastructure": "sde",
    "aerospace_avionics": "sde",
    "automation_robotics": "sde",
}

def _classify_occupation(row):
    title = (row.get("preferredLabel") or "").casefold()
    alt = (row.get("altLabels") or "").casefold()
    desc = (row.get("description") or row.get("definition") or "").casefold()
    text = f"{title} {alt}"
    group = (row.get("iscoGroup") or "")[:4]

    # Specialised domains take precedence over broad ISCO group buckets.
    if any(k in text for k in ("aerospace", "avionics", "aircraft", "aeronautical", "aviation", "flight systems")):
        return "aerospace_avionics"
    if any(k in text for k in ("embedded", "firmware", "iot ", "internet of things", "microcontroller", "microprocessor")):
        return "embedded_firmware_iot"
    if any(k in text for k in ("robot", "automation", "mechatronic", "plc", "control systems", "industrial control")):
        return "automation_robotics"
    if any(k in text for k in ("semiconductor", "vlsi", "microelectronics", "integrated circuit", "chip design", "electronics engineer", "electronic engineer", "telecommunication engineer")):
        return "electronics_semiconductor"
    if any(k in text for k in ("electrical engineer", "power engineer", "power systems", "electric power", "electrical technician", "electricity generation", "electrical installation")):
        return "electrical_power"
    if any(k in text for k in ("civil engineer", "structural engineer", "construction engineer", "geotechnical", "transport engineer", "highway engineer", "water engineer", "building engineer")):
        return "civil_infrastructure"
    if any(k in text for k in ("mechanical engineer", "automotive engineer", "automobile engineer", "manufacturing engineer", "production engineer", "industrial engineer", "mechanical technician")):
        return "mechanical_manufacturing"

    # ISCO groups: ICT professionals/technicians; engineering professionals;
    # engineering science technicians; electrical/electronic trades.
    if group.startswith(("25", "35")):
        return "software_it"
    if group in {"2152", "2153", "3114", "3521"}:
        return "electronics_semiconductor"
    if group in {"2151", "3113", "3131", "7411", "7412", "7413", "7414", "7415", "7419"}:
        return "electrical_power"
    if group in {"2144", "2141", "3115", "3116", "3122", "3123", "8121", "8122", "8211"}:
        return "mechanical_manufacturing"
    if group in {"2142", "3112", "3121", "7111", "7112", "7113", "7114", "7115", "7119"}:
        return "civil_infrastructure"
    # Avoid pulling in unrelated technical occupations solely because their
    # description mentions computers or systems.
    return None



# Keep only recognisable engineering job families. The ESCO dataset contains
# many broad/non-engineering occupations; these title rules intentionally
# exclude generic labels such as "professional", "technician" or "specialist".
ROLE_PATTERNS = {
    "software_it": re.compile(r"\b(software|application|web|backend|back.end|frontend|front.end|full.stack|mobile|data|machine learning|artificial intelligence|ai |cloud|devops|cyber|security|database|qa|quality assurance|test automation|systems analyst|programmer|programming)\b", re.I),
    "electronics_semiconductor": re.compile(r"\b(electronic|electronics|semiconductor|vlsi|asic|fpga|rtl|microelectronic|integrated circuit|pcb|hardware design|telecommunication)\b", re.I),
    "embedded_firmware_iot": re.compile(r"\b(embedded|firmware|internet of things|iot|microcontroller|automotive embedded)\b", re.I),
    "electrical_power": re.compile(r"\b(electrical|electric power|power systems|power generation|power distribution|power plant|electrical installation|renewable energy engineer)\b", re.I),
    "mechanical_manufacturing": re.compile(r"\b(mechanical|automotive|automobile|manufacturing|production engineer|industrial engineer|thermal|hvac|cad/cam|design engineer|tool engineer)\b", re.I),
    "civil_infrastructure": re.compile(r"\b(civil|structural|geotechnical|construction|highway|transportation|water resources|sanitary|building services engineer|surveying engineer)\b", re.I),
    "aerospace_avionics": re.compile(r"\b(aerospace|aeronautical|avionics|aircraft|aviation|flight systems|spacecraft)\b", re.I),
    "automation_robotics": re.compile(r"\b(robot|robotics|automation|mechatronic|instrumentation|control systems|plc|industrial control)\b", re.I),
}

def _is_specific_role(row, domain):
    title = (row.get("preferredLabel") or "").strip()
    if not title:
        return False
    if re.search(
        r"\b(teacher|lecturer|professor|instructor|trainer|tutor|vocational educator|"
        r"manager|operator|worker|assembler|inspector|supervisor|coordinator|officer|"
        r"pilot|groomer|marshaller|merchant|representative|mechanic|installer|"
        r"dispatcher|distributor|import export|wholesale|de-icer|specialist|processor|scaffolder)\b",
        title,
        re.I,
    ):
        return False
    # Use the preferred occupation title only. Alternative labels can contain
    # unrelated cross-references (for example "teacher") and create noisy roles.
    return bool(ROLE_PATTERNS[domain].search(title))


@lru_cache(maxsize=1)
def engineering_occupations():
    occupations, _, _ = load_data()
    result = []
    for row in occupations.values():
        domain = _classify_occupation(row)
        if not domain or not _is_specific_role(row, domain):
            continue
        title = row.get("preferredLabel", "").strip()
        if not title:
            continue
        result.append({
            "uri": row["conceptUri"],
            "title": title,
            "alternative_titles": row.get("altLabels", ""),
            "description": row.get("description") or row.get("definition") or row.get("scopeNote") or "",
            "isco_group": row.get("iscoGroup", ""),
            "domain": domain,
            "domain_name": next(d["name"] for d in DOMAINS if d["key"] == domain),
            "base_role": DOMAIN_BASE_ROLE[domain],
        })
    return result


def search_occupations(query="", limit=20, domain=None):
    """Search only occupations classified into the supported engineering domains."""
    query = query.strip().casefold()
    if len(query) < 2:
        return []
    results = []
    for item in engineering_occupations():
        if domain and item["domain"] != domain:
            continue
        searchable = f'{item["title"]} {item["alternative_titles"]}'.casefold()
        if query in searchable:
            results.append(item)
            if len(results) >= limit:
                break
    return results


def list_domain_roles(domain, limit=500):
    if domain not in {d["key"] for d in DOMAINS}:
        return []
    # Stable, alphabetical list from the ESCO occupation dataset.
    rows = [x for x in engineering_occupations() if x["domain"] == domain]
    rows.sort(key=lambda x: x["title"].casefold())
    return rows[:limit]


def get_engineering_occupation(uri):
    return next((x for x in engineering_occupations() if x["uri"] == uri), None)


def occupation_skills(occupation_uri):
    """Return skills associated with an ESCO occupation."""

    occupations, skills, relations = load_data()
    occupation = occupations.get(occupation_uri)

    if not occupation:
        return None

    associated_skills = []

    for relation in relations:
        if relation.get("occupationUri") != occupation_uri:
            continue

        skill_uri = relation.get("skillUri")
        skill = skills.get(skill_uri, {})

        associated_skills.append({
            "uri": skill_uri,
            "name": (
                skill.get("preferredLabel")
                or relation.get("skillLabel", "")
            ),
            "skill_type": (
                relation.get("skillType")
                or skill.get("skillType", "")
            ),
            "relation_type": relation.get("relationType", ""),
            "description": skill.get("description", ""),
        })

    return {
        "occupation": occupation.get("preferredLabel", ""),
        "uri": occupation_uri,
        "skills": associated_skills,
        "skill_count": len(associated_skills),
    }
