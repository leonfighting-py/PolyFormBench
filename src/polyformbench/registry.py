"""Canonical Monomer & Oligomer Registry + Dynamic Bond SMARTS Library."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .schema import DynamicBondType

try:
    from rdkit import Chem
    HAS_RDKIT = True
except ImportError:  # pragma: no cover
    Chem = None
    HAS_RDKIT = False


REGISTRY_DIR = Path(__file__).resolve().parents[2] / "data" / "registry"


@dataclass(frozen=True)
class MonomerEntry:
    canonical_id: str
    aliases: Tuple[str, ...]
    role: str
    smiles: str
    functionality: float
    dynamic_bonds: Tuple[str, ...]
    audit_note: str


@dataclass(frozen=True)
class OligomerEntry:
    canonical_id: str
    aliases: Tuple[str, ...]
    repeat_unit_psmiles: str
    default_end_group: str
    typical_mn_min: float
    typical_mn_max: float
    polymer_class: str
    audit_note: str


# SMARTS patterns for checking whether claimed covalent dynamic bonds are
# supported by the extracted reactant SMILES (either intact dynamic bond
# or its canonical reactive precursor pair).
DYNAMIC_BOND_SMARTS: Dict[DynamicBondType, List[str]] = {
    DynamicBondType.DISULFIDE: [
        "[#16X2]-[#16X2]",  # S-S bond
    ],
    DynamicBondType.DIELS_ALDER: [
        "c1ccoc1",                  # furan ring (diene precursor)
        "O=C1C=CC(=O)N1",           # maleimide (dienophile precursor)
        "C12C=CC(O1)C3C(=O)NC(=O)C23",  # furan-maleimide DA adduct
    ],
    DynamicBondType.BORONIC_ESTER: [
        "[#5](-[#8])-[#8]",         # boronic acid / boronic ester / boric acid
    ],
    DynamicBondType.BOROXINE: [
        "[#5](-[#8])-[#8]",
    ],
    DynamicBondType.IMINE_SCHIFF_BASE: [
        "[#6X3]=[#7X2]",            # intact imine C=N
        "[CX3H1](=O)[#6]",          # aldehyde precursor (pairs with amine)
    ],
    DynamicBondType.OXIME_URETHANE: [
        "[#6]=[#7]-[#8]",           # oxime C=N-O(H) or oxime-carbamate
    ],
    DynamicBondType.PHENOL_CARBAMATE: [
        "[OX2H]c1ccccc1",           # phenolic hydroxyl precursor (pairs with isocyanate)
        "c1ccccc1OC(=O)[NX3]",      # intact phenol-carbamate bond
    ],
    DynamicBondType.VINYLOGOUS_URETHANE: [
        "[NX3][#6]=[#6]-[#6](=O)O", # intact vinylogous urethane / enaminone ester
        "CC(=O)CC(=O)O",            # acetoacetate precursor (e.g., AAEM, pairs with amine)
    ],
    DynamicBondType.ACYLHYDRAZONE: [
        "[#6](=O)-[#7]-[#7]=[#6]",  # intact acylhydrazone
        "[#6](=O)-[#7]-[#7]",       # hydrazide precursor
    ],
    DynamicBondType.HINDERED_UREA: [
        "[#7]-[#6](=O)-[#7]([#6])([#6])",  # bulky/hindered urea
        "[NX3H1][CX4]([CH3])([CH3])[CH3]", # tert-butylamine precursor
        "[NX3H1]([CX4])[CX4]",             # secondary aliphatic amine precursor (e.g., DEA -> N,N-disubstituted HUB)
    ],
}

# Filler / nanomaterial / hydrogel / ionogel keywords used for OOD scope consistency checks.
OOD_FILLER_KEYWORDS: Tuple[str, ...] = (
    "cnt", "mwcnt", "swcnt", "graphene", "go", "rgo", "mxene",
    "cnc", "cnf", "nanocellulose", "al2o3", "sio2", "silica",
    "tio2", "ws2", "mos2", "moo2", "wo3", "tungsten oxide",
    "silver nanowire", "agnw", "carbon fiber", "glass fiber",
    "nanoparticle", "nanosheet", "nanofiller", "clay",
    "montmorillonite", "hydrogel", "organogel", "ionogel",
)


def canonicalize_smiles(smiles: str) -> Optional[str]:
    """Return RDKit canonical SMILES or None if invalid."""
    if not smiles or not smiles.strip():
        return None
    if not HAS_RDKIT:
        raise RuntimeError("RDKit is required to canonicalize SMILES")
    mol = Chem.MolFromSmiles(smiles.strip())
    if mol is None:
        return None
    return Chem.MolToSmiles(mol, canonical=True)


def _norm_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", name.strip().lower())


class PolymerRegistry:
    """In-memory audited registry of canonical monomers and oligomeric soft segments."""

    def __init__(
        self,
        monomers_csv: Optional[Path] = None,
        oligomers_csv: Optional[Path] = None,
    ) -> None:
        self.monomers: Dict[str, MonomerEntry] = {}
        self.oligomers: Dict[str, OligomerEntry] = {}
        self._monomer_lookup: Dict[str, str] = {}
        self._oligomer_lookup: Dict[str, str] = {}

        m_path = monomers_csv or (REGISTRY_DIR / "canonical_monomers.csv")
        o_path = oligomers_csv or (REGISTRY_DIR / "canonical_oligomers.csv")
        if m_path.exists():
            self._load_monomers(m_path)
        if o_path.exists():
            self._load_oligomers(o_path)

    def _load_monomers(self, path: Path) -> None:
        with open(path, "r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                cid = row["canonical_id"].strip()
                aliases = tuple(a.strip() for a in row["aliases"].split("|") if a.strip())
                dbonds = tuple(b.strip() for b in row["dynamic_bonds"].split("|") if b.strip())
                entry = MonomerEntry(
                    canonical_id=cid,
                    aliases=aliases,
                    role=row["role"].strip(),
                    smiles=row["smiles"].strip(),
                    functionality=float(row["functionality"]),
                    dynamic_bonds=dbonds,
                    audit_note=row.get("audit_note", "").strip(),
                )
                self.monomers[cid] = entry
                self._monomer_lookup[_norm_key(cid)] = cid
                for al in aliases:
                    self._monomer_lookup[_norm_key(al)] = cid

    def _load_oligomers(self, path: Path) -> None:
        with open(path, "r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                cid = row["canonical_id"].strip()
                aliases = tuple(a.strip() for a in row["aliases"].split("|") if a.strip())
                entry = OligomerEntry(
                    canonical_id=cid,
                    aliases=aliases,
                    repeat_unit_psmiles=row["repeat_unit_psmiles"].strip(),
                    default_end_group=row["default_end_group"].strip(),
                    typical_mn_min=float(row["typical_mn_min"]),
                    typical_mn_max=float(row["typical_mn_max"]),
                    polymer_class=row["polymer_class"].strip(),
                    audit_note=row.get("audit_note", "").strip(),
                )
                self.oligomers[cid] = entry
                self._oligomer_lookup[_norm_key(cid)] = cid
                for al in aliases:
                    self._oligomer_lookup[_norm_key(al)] = cid

    def resolve_monomer(self, name: str) -> Optional[MonomerEntry]:
        cid = self._monomer_lookup.get(_norm_key(name))
        return self.monomers[cid] if cid else None

    def resolve_oligomer(self, name: str) -> Optional[OligomerEntry]:
        key = _norm_key(name)
        if key in self._oligomer_lookup:
            return self.oligomers[self._oligomer_lookup[key]]
        # Strip trailing Mn digits such as 'PTMEG-2000' -> 'ptmeg'
        stripped = re.sub(r"(?:mn)?\d+k?$", "", key)
        if stripped in self._oligomer_lookup:
            return self.oligomers[self._oligomer_lookup[stripped]]
        return None

    def looks_like_oligomer_name(self, name: str) -> bool:
        return self.resolve_oligomer(name) is not None
