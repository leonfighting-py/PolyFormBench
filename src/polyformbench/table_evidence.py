"""Cell locators for the frozen development corpus. Never used to adapt predictions."""

import re

# One-based data columns after the sample identifier. The source digest pins headers.
FEEDS = {
    ("12786329", "S2"): "grade PPG EGMEA IBOA",
    ("8434390", "1"): "HDI PTMG DMPA HEDS TEA_neutralizer",
    ("11851271", "S1"): "IPDI PTMG DMPA DMG AGM TEA_neutralizer",
    ("12475146", "2"): "DMPA VAN-OH IPDI PTMG",
    ("9733714", "1"): "IPDI PTMG DMPA DAPy BoricAcid TEA_neutralizer",
    ("8979244", "1"): "PTMG HMDI custom:HMIC custom:GL",
    ("7240400", "1"): "IPDI PTMG DMBA extender DBTDA TEA_neutralizer water TETA",
    ("6648753", "1"): "PPG IPDI DMPA BDO HEDS TEA_neutralizer EDA",
    # v0.5 held-out CC-BY-4.0 pilot
    ("9570760", "1"): "Priplast_3172 Cystine_Vanillin_SB DMSO Bismuth HDI Dynasylan Tego",
    ("13568437", "1"): "ESO_tBAA IPDI PTMG R",
    ("9222776", "1"): "BDB DT TT PEGDA",
    ("11991231", "1"): "ASB_VAN_MDA DBP ECO",
}
FEED_UNITS = {
    "8434390": "mol_ratio",
    "6648753": "mol_ratio",
    "12786329": "mol_ratio",
    "12475146": "g",
    "11280686": "wt_pct",
    "9969235": "wt_pct",
    "7240400": "mmol",
    "11851271": "mmol",
    "9733714": "mmol",
    "8979244": "mmol",
    # v0.5 held-out CC-BY-4.0 pilot
    "9570760": "g",
    "13568437": "mmol",
    "9222776": "mol_ratio",
    "11991231": "g",
}
STRESS = "tensile_strength_MPa"
STRAIN = "elongation_at_break_pct"
MODULUS = "youngs_modulus_MPa"
EFF = "healing_eff_stress_pct"
RECOVERY = "healing_eff_strain_pct"
PROPERTIES = {
    ("8434390", "2"): {"Td_5pct_C": 1},
    ("8434390", "3"): {STRESS: 2, STRAIN: 3, EFF: 4},
    ("9042070", "2"): {"Tg_DMA_C": 1},
    ("12475146", "2"): {STRESS: 5},
    ("12245132", "1"): {STRESS: 1, STRAIN: 2, MODULUS: 3, "toughness_MJ_m3": 5, "Tg_DSC_C": 6},
    ("12245132", "2"): {STRESS: 1, STRAIN: 2, MODULUS: 3},
    ("9414639", "1"): {MODULUS: 1, STRESS: 2, STRAIN: 4},
    ("9969235", "1"): {"gel_content_pct": 3, "Tg_DSC_C": 4, "Tg_DMA_C": 5, MODULUS: 6, STRAIN: 7},
    ("9969235", "2"): {"Ea_kJ_mol": 2},
    ("9969235", "3"): {"Tg_DSC_C": 4, "Tg_DMA_C": 5, MODULUS: 6, STRAIN: 7},
    # v0.5 held-out CC-BY-4.0 pilot
    ("9570760", "2"): {STRESS: 1, STRAIN: 2},
    ("9570760", "4"): {"Td_5pct_C": 1},
    ("9570760", "5"): {"Tg_DSC_C": 1},
    ("13568437", "3"): {"Td_5pct_C": 1},
    ("13568437", "4"): {STRESS: 1, MODULUS: 2, STRAIN: 3},
    ("13568437", "5"): {"healing_eff_unspecified_pct": 3},
    ("9222776", "1"): {"gel_content_pct": 5, "Tg_DSC_C": 6, MODULUS: 7, STRAIN: 8},
    ("9222776", "2"): {"gel_content_pct": 3, "Tg_DSC_C": 4, "Tg_DMA_C": 5, MODULUS: 6, STRAIN: 7},
}


def normalize(text):
    return text.translate(str.maketrans("−–‐′", "---'")).strip().lower()


def tables_in(markdown):
    blocks = re.finditer(
        r"^#+ +Table +(S?\d+)\b[^\n]*\n\s*((?:^\|[^\n]+(?:\n|$))+)", markdown, re.IGNORECASE | re.MULTILINE
    )
    tables = {}
    for match in blocks:
        label = match[1].upper()
        rows = [
            [normalize(cell) for cell in line.strip()[1:-1].split("|")] for line in match[2].splitlines()
        ]
        if len(rows) >= 3 and all(re.fullmatch(r":?-{3,}:?", c) for c in rows[1]):
            tables[label] = None if label in tables else [rows[0], *rows[2:]]
    return tables


def numeric(cell):
    return float(cell.split("±")[0].strip().rstrip("%"))


def locate(pid, label, rows, sid, item, branch):
    """Resolve by sample and treatment, never by searching for the annotation value."""
    key = pid.removeprefix("PMC"), label
    row_name = normalize(sid)
    kind = item.kind.value if branch else None
    if key == ("12786329", "S2"):
        row_name = row_name.removeprefix("formulation_")
    if key == ("12475146", "2"):
        row_name = {"wpu-van-oh": "10*", "wpu": "11*"}.get(row_name, row_name.removeprefix("test_"))
    if key == ("9042070", "1"):
        row_name = "r = " + row_name.removeprefix("ftpb-da")
    if key == ("12245132", "2"):
        row_name = f"re{branch.cycle_index}-{row_name}"
    if key == ("9414639", "1"):
        row_name += " composite" + (" after repairation" if branch.cycle_index else "")
    if key == ("6648753", "1"):
        row_name = {"wpu-l": "wpu-la", "wpu-c": "wpu-cb"}.get(row_name, row_name)
    if key == ("9222776", "1") and row_name.startswith("pte-bdb25-"):
        row_name = "pte-bdb25"
    if key in (("6648753", "5"), ("6648753", "7")):
        col = rows[0].index(row_name)
        row_name = {"Tg_DMA_C": "tg1", "Ea_kJ_mol": "ea (kj/mol)"}[kind]
    elif key == ("13568437", "2"):
        col = rows[0].index(row_name)
        row_name = "cgel (%)"
    elif not branch:
        identity = getattr(item.monomer or item.oligomer, "canonical_id", item.filler_name)
        if key == ("9222776", "2") and identity.startswith("EMIM "):
            if item.unit != "wt_pct":
                raise ValueError("Unexpected feed unit")
            col = 2
        else:
            if item.unit != FEED_UNITS[key[0]]:
                raise ValueError("Unexpected feed unit")
            if key == ("11280686", "1") and identity == "CNF":
                col = 3
            elif key == ("9969235", "3") and identity.startswith("EMIM "):
                col = 2
            else:
                if identity in {"DTDA", "2-DTDA", "44ODA"}:
                    identity = "extender"
                col = FEEDS[key].split().index(identity) + 1
    elif key == ("9042070", "1"):
        col = {STRESS: 2 if branch.cycle_index else 1, EFF: 3}[kind]
    elif key == ("9570760", "3"):
        is_2n = "2n" in branch.branch_id.lower()
        col = {STRESS: 2 if is_2n else 1, EFF: 4 if is_2n else 3}[kind]
    elif key == ("7240400", "2"):
        if not branch.cycle_index:
            col = {MODULUS: 1, STRESS: 2, STRAIN: 3}[kind]
        else:
            col = {50: 4, 37: 8}[branch.temperature_C] + [STRESS, STRAIN, EFF, RECOVERY].index(kind)
    elif key == ("6648753", "6"):
        col = {70: 1, 75: 3, 80: 5}[branch.temperature_C] + [EFF, RECOVERY].index(kind)
    else:
        col = PROPERTIES[key][kind]

    found = []
    name = ""
    for index, row in enumerate(rows[1:], 1):
        name = row[0] or name
        if name != row_name:
            continue
        if key == ("8434390", "3"):
            time = "/" if not branch.cycle_index else f"{branch.duration_h:g}"
            if row[1].split("(")[0] != time:
                continue
        found.append((index, row))
    ((index, row),) = found
    cell = row[col]
    if key == ("12786329", "S2") and col == 2 and row[1] != f"mppg {item.oligomer.mn_g_mol:g}":
        raise ValueError("S2 crosslinker grade mismatch")
    if key == ("7240400", "1"):
        value = float(cell.split("(")[1].rstrip(")"))
    elif key == ("11280686", "1"):
        value = 100 * numeric(cell) / (numeric(row[1]) + numeric(row[2]))
    elif kind == "gel_content_pct" and key[0] in ("9969235", "9222776"):
        value = 100 - numeric(cell)
    else:
        value = numeric(cell)
    return {"table": label, "row": index + 1, "column": col + 1, "cell": cell, "value": value}
