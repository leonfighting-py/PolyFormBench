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
#
# Semantics (see ``verify_dynamic_bond``):
#   * ``DYNAMIC_BOND_SMARTS[bt]``      -> OR over patterns: any single hit supports the claim.
#   * ``DYNAMIC_BOND_SMARTS_ALL[bt]``  -> OR over groups, AND inside a group: every pattern
#                                         of at least one group must hit somewhere in the
#                                         molecule set (used for mechanisms that need two
#                                         complementary motifs, e.g. H-bond donor + acceptor).
#   * ``UNVERIFIABLE_DYNAMIC_BONDS``   -> mechanisms with no reliable structural test; the
#                                         verifier reports them as WARNING, never as ERROR.
DYNAMIC_BOND_SMARTS: Dict[DynamicBondType, List[str]] = {
    DynamicBondType.DISULFIDE: [
        "[#16X2]-[#16X2]",  # S-S bond
    ],
    DynamicBondType.DISELENIDE: [
        "[#34X2]-[#34X2]",  # Se-Se bond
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
        "[#6](=O)[OX2]c",           # aryl (phenol) carbamate
        "[OX2H]c",                  # free phenol leaving group
    ],
    DynamicBondType.ACYLHYDRAZONE: [
        "[#6](=O)-[#7]-[#7]=[#6]",  # intact acylhydrazone
        "[#6](=O)-[#7]-[#7]",       # hydrazide precursor
    ],
    DynamicBondType.HINDERED_UREA: [
        "[#7]-[#6](=O)-[#7]([#6])([#6])",  # bulky/hindered urea
        "[NX3H1][CX4]([CH3])([CH3])[CH3]", # tert-butylamine precursor
    ],
    DynamicBondType.DYNAMIC_THIOUREA: [
        "[#7]-[#6](=[#16])-[#7]",   # intact (hindered) thiourea
        "[#6]=[#16]=[#7]",          # isothiocyanate precursor
    ],
    DynamicBondType.VINYLOGOUS_URETHANE: [
        "[#6]=[#6]-[#7]",           # intact enamine (vinylogous urethane)
        "[#6](=O)[CH2][#6](=O)",    # beta-dicarbonyl (acetoacetate) precursor
    ],
    DynamicBondType.TRANSESTERIFICATION: [
        "[#6](=O)[OX2][#6]",        # ester
    ],
    DynamicBondType.TRANSCARBONATION: [
        "[CX3](=O)([OX2])[OX2]",    # carbonate / cyclic carbonate
    ],
    DynamicBondType.TRANSALKYLATION: [
        "[#16X3+]",                 # sulfonium salt (S-transalkylation)
    ],
    DynamicBondType.ACETAL: [
        "[CX4]([OX2])([OX2])",      # acetal / ketal carbon
    ],
    DynamicBondType.SILOXANE_EXCHANGE: [
        "[Si][OX2][Si]",            # Si-O-Si
        "[Si][OX2]",                # silanol / silyl ether / PDMS repeat unit
    ],
    DynamicBondType.PNICTOGEN_BOND: [
        "[#51,#33,#83]",            # Sb / As / Bi centre
    ],
}

# Mechanisms that require two complementary motifs to be present simultaneously.
DYNAMIC_BOND_SMARTS_ALL: Dict[DynamicBondType, List[List[str]]] = {
    DynamicBondType.HYDROGEN_BOND: [
        ["[OX2H,NX3H1,NX3H2]", "[#7X2,#8X1,#8X2,#16X2]"],  # donor + acceptor
    ],
    DynamicBondType.TRANSESTERIFICATION: [
        ["[#6](=O)[OX2][#6]", "[OX2H]"],                    # ester + alcohol
    ],
    DynamicBondType.TRANSCARBONATION: [
        ["[CX3](=O)([OX2])[OX2]", "[OX2H]"],                # carbonate + hydroxyl
    ],
    DynamicBondType.METAL_COORDINATION: [
        ["[Fe,Co,Ni,Cu,Zn,Ca,Mg,Ti,Zr,Al,Sn,Cr,Mn]", "[#7,#8,#16]"],  # metal + donor
    ],
    DynamicBondType.PNICTOGEN_BOND: [
        ["[#51,#33,#83]", "[#7,#8,#16]"],                   # pnictogen + donor
    ],
    DynamicBondType.IONIC_INTERACTION: [
        ["[*+1,*+2,*+3]", "[*-1]"],                         # cation + anion
    ],
    DynamicBondType.ACETAL: [
        ["[#6X3]=[OX1]", "[OX2H]"],                         # carbonyl + alcohol precursor
    ],
    DynamicBondType.VINYLOGOUS_URETHANE: [
        ["[#6](=O)[CH2][#6](=O)", "[NX3]"],                 # beta-dicarbonyl + amine
    ],
}

# Mechanisms that cannot be confirmed from reactant SMILES alone.
UNVERIFIABLE_DYNAMIC_BONDS = frozenset({DynamicBondType.HOST_GUEST})


# Abbreviations that are ambiguous between a small-molecule monomer and an oligomeric
# soft segment in the polymer literature (normalised keys, see ``_norm_key``).
AMBIGUOUS_ABBREVIATIONS = frozenset({"pba"})

# Filler / nanomaterial / hydrogel keywords used for OOD scope consistency checks.
OOD_FILLER_KEYWORDS: Tuple[str, ...] = (
    "cnt", "mwcnt", "swcnt", "graphene", "go", "rgo", "mxene",
    "cnc", "cnf", "nanocellulose", "al2o3", "sio2", "silica",
    "tio2", "ws2", "mos2", "moo2", "wo3", "tungsten oxide",
    "silver nanowire", "agnw", "carbon fiber", "nanoparticle",
    "nanosheet", "nanofiller", "clay", "montmorillonite", "hydrogel",
    "organogel",
)


def ensure_chemistry_backend() -> None:
    """Fail loudly when RDKit is missing.

    PolyFormBench scoring is meaningless without RDKit: SMILES canonicalisation
    and every structural rule (V01/V02/V04) silently degrade otherwise. The
    previous behaviour (returning the raw string / ``True``) turned a missing
    optional dependency into silently wrong scores.
    """
    if not HAS_RDKIT:
        raise RuntimeError(
            "RDKit is required for PolyFormBench chemistry checks but is not installed. "
            "Install it with `pip install -e '.[chem]'` (or `pip install rdkit`)."
        )


def canonicalize_smiles(smiles: str) -> Optional[str]:
    """Return RDKit canonical SMILES, or None if the string is not parseable.

    Raises RuntimeError when RDKit is unavailable (never falls back to the raw
    string, which would make two different spellings of the same molecule
    compare unequal).
    """
    if not smiles or not smiles.strip():
        return None
    ensure_chemistry_backend()
    mol = Chem.MolFromSmiles(smiles.strip())
    if mol is None:
        return None
    return Chem.MolToSmiles(mol, canonical=True)


def _parse_many(smiles_list: List[str]) -> List["Chem.Mol"]:
    mols = []
    for smi in smiles_list:
        if not smi:
            continue
        mol = Chem.MolFromSmiles(smi)
        if mol is not None:
            mols.append(mol)
    return mols


def _any_match(mols: List["Chem.Mol"], patterns: List[str]) -> bool:
    for p in patterns:
        pat = Chem.MolFromSmarts(p)
        if pat is None:
            continue
        if any(m.HasSubstructMatch(pat) for m in mols):
            return True
    return False


def _all_match(mols: List["Chem.Mol"], patterns: List[str]) -> bool:
    for p in patterns:
        pat = Chem.MolFromSmarts(p)
        if pat is None:
            return False
        if not any(m.HasSubstructMatch(pat) for m in mols):
            return False
    return True


def verify_dynamic_bond(
    bond_type: DynamicBondType,
    smiles_list: List[str],
) -> Optional[bool]:
    """Structurally test one claimed dynamic bond against the reactant SMILES.

    Returns
    -------
    True  : at least one supporting motif was found.
    False : structures were parseable but no supporting motif exists (contradiction).
    None  : the claim cannot be tested (no SMILES supplied, or the mechanism has
            no reliable structural test).

    Raises RuntimeError when RDKit is unavailable.
    """
    if bond_type == DynamicBondType.NONE or bond_type in UNVERIFIABLE_DYNAMIC_BONDS:
        return None
    any_patterns = DYNAMIC_BOND_SMARTS.get(bond_type)
    all_groups = DYNAMIC_BOND_SMARTS_ALL.get(bond_type)
    if not any_patterns and not all_groups:
        return None
    if not smiles_list:
        return None
    ensure_chemistry_backend()
    mols = _parse_many(smiles_list)
    if not mols:
        return None
    if any_patterns and _any_match(mols, any_patterns):
        return True
    if all_groups and any(_all_match(mols, group) for group in all_groups):
        return True
    return False



def _norm_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", name.strip().lower())


class PolymerRegistry:
    """In-memory audited registry of canonical monomers and oligomeric soft segments.

    ``functionality`` convention (used by the V06 isocyanate-index check): the number of
    reactive groups on the molecule that can participate in network formation — NCO, OH,
    NH2, COOH, epoxide, maleimide C=C, oxime OH. Boronic acid groups count their two OH
    individually (BDBA = 4, PBA_acid = 2, 2-FPBA = 3).
    """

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

    def is_ambiguous_name(self, name: str) -> bool:
        """True if the name cannot be resolved to a single chemical entity class.

        Covers (a) names resolving to both a monomer and an oligomer entry, and
        (b) abbreviations that are ambiguous in the polymer literature even when only
        one of the two readings exists in the registry — e.g. ``PBA`` is used both for
        phenylboronic acid (monomer) and poly(butylene adipate) diol (oligomer), so a
        pipeline reporting ``PBA`` as a monomer must not receive a hard V03 error.
        """
        if self.resolve_monomer(name) is not None and self.resolve_oligomer(name) is not None:
            return True
        return _norm_key(name) in AMBIGUOUS_ABBREVIATIONS

