"""PolyFormBench core data models (code-as-data Pydantic v2 schema).

Designed specifically for multi-component, reactive dynamic polymer formulations
(self-healing polyurethanes, vitrimers, and dynamic covalent/supramolecular elastomers).
"""

from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, model_validator


class MaterialScope(str, Enum):
    """Whether a sample belongs to the in-scope neat dynamic polymer domain or is OOD."""

    NEAT_DYNAMIC_POLYMER = "neat_dynamic_polymer"
    NANOCOMPOSITE_OR_FILLED = "nanocomposite_or_filled"
    HYDROGEL_OR_ORGANOGEL = "hydrogel_or_organogel"
    NON_DYNAMIC_CONTROL = "non_dynamic_control"
    OTHER_OOD = "other_ood"


class DynamicBondType(str, Enum):
    """Canonical dynamic bond / reversible interaction taxonomy.

    Every member must be either (a) covered by a structural check in
    ``registry.DYNAMIC_BOND_SMARTS`` / ``registry.DYNAMIC_BOND_SMARTS_ALL``, or
    (b) listed in ``registry.UNVERIFIABLE_DYNAMIC_BONDS`` (checked by
    ``tests/test_core.py::test_every_dynamic_bond_type_has_a_verification_policy``).
    """

    DIELS_ALDER = "diels_alder"
    DISULFIDE = "disulfide"
    DISELENIDE = "diselenide"
    BORONIC_ESTER = "boronic_ester"
    BOROXINE = "boroxine"
    IMINE_SCHIFF_BASE = "imine_schiff_base"
    ACYLHYDRAZONE = "acylhydrazone"
    OXIME_URETHANE = "oxime_urethane"
    PHENOL_CARBAMATE = "phenol_carbamate"
    HINDERED_UREA = "hindered_urea"
    DYNAMIC_THIOUREA = "dynamic_thiourea"
    VINYLOGOUS_URETHANE = "vinylogous_urethane"
    TRANSESTERIFICATION = "transesterification"
    TRANSCARBONATION = "transcarbonation"
    TRANSALKYLATION = "transalkylation"
    ACETAL = "acetal"
    SILOXANE_EXCHANGE = "siloxane_exchange"
    HYDROGEN_BOND = "hydrogen_bond"
    METAL_COORDINATION = "metal_coordination"
    PNICTOGEN_BOND = "pnictogen_bond"
    IONIC_INTERACTION = "ionic_interaction"
    HOST_GUEST = "host_guest"
    NONE = "none"


class ComponentRole(str, Enum):
    """Functional chemical role of a reactant or additive inside a formulation."""

    ISOCYANATE = "isocyanate"
    OLIGOMER_SOFT_SEGMENT = "oligomer_soft_segment"
    CHAIN_EXTENDER = "chain_extender"
    DYNAMIC_LINKER = "dynamic_linker"
    CROSSLINKER = "crosslinker"
    HYDROPHILIC_MONOMER = "hydrophilic_monomer"
    CATALYST = "catalyst"
    SOLVENT = "solvent"
    FILLER_OR_NANOMATERIAL = "filler_or_nanomaterial"
    OTHER_MONOMER = "other_monomer"


class FeedUnit(str, Enum):
    """Quantitative unit reported for component feed amount."""

    MOL_RATIO = "mol_ratio"
    MOL_PERCENT = "mol_pct"
    MMOL = "mmol"
    WT_PERCENT = "wt_pct"
    MASS_G = "g"
    PHR = "phr"


class EvidenceModality(str, Enum):
    """Where in the paper/SI a specific piece of evidence originated."""

    MAIN_TEXT = "main_text"
    MAIN_TABLE = "main_table"
    MAIN_SCHEME_IMAGE = "main_scheme_image"
    MAIN_CHART_FIGURE = "main_chart_figure"
    SI_TEXT = "si_text"
    SI_TABLE = "si_table"
    SI_FIGURE = "si_figure"


class Provenance(BaseModel):
    """Field-level auditable source anchor back to the primary OA publication."""

    document: str = Field(
        default="main",
        description="Source file identifier: 'main' or 'si'.",
    )
    modality: EvidenceModality = Field(
        ...,
        description="Whether evidence came from text, table, chemical scheme, or chart.",
    )
    location: str = Field(
        ...,
        description="Human-auditable locator, e.g., 'Section 2.2, p.4' or 'Table 1, Row 3' or 'SI Table S1'.",
    )
    quote_or_note: Optional[str] = Field(
        default=None,
        max_length=300,
        description="Short verbatim anchor or justification note (<=300 chars for copyright hygiene).",
    )


class MonomerSpec(BaseModel):
    """Small-molecule reactant with verifiable canonical SMILES."""

    canonical_id: str = Field(
        ...,
        description="Canonical name or registry key, e.g., 'IPDI', 'BDO', 'HEDS', 'custom:DABF'.",
    )
    raw_name_in_paper: str = Field(..., description="Exact name or abbreviation used in paper.")
    smiles: Optional[str] = Field(
        default=None,
        description="Canonical SMILES string (verified by RDKit). Required unless unresolvable.",
    )
    functionality: Optional[float] = Field(
        default=None,
        ge=0.0,
        description="Reactive functional group count per molecule (e.g., 2 for IPDI/BDO, 3 for TMP).",
    )
    is_custom_synthesized: bool = Field(
        default=False,
        description="True if synthesized in-house in the paper (often drawn only in Scheme 1).",
    )
    molecular_weight_g_mol: Optional[float] = Field(default=None, gt=0.0)
    provenance: Optional[Provenance] = None


class OligomerSpec(BaseModel):
    """Macrodiol / oligomeric soft segment represented by repeat unit + Mn (NOT fake monomer SMILES)."""

    canonical_id: str = Field(
        ...,
        description="Canonical oligomer family, e.g., 'PTMG', 'PCL', 'PEG', 'PPG', 'PDMS', 'PBA', 'HTPB'.",
    )
    raw_name_in_paper: str = Field(..., description="Exact name in paper, e.g., 'PTMEG-2000'.")
    repeat_unit_psmiles: Optional[str] = Field(
        default=None,
        description="Polymer repeat-unit PSMILES with attachment points, e.g., '[*]CCCCO[*]'.",
    )
    end_group: Optional[str] = Field(
        default="OH",
        description="Terminal reactive group, e.g., 'OH', 'NH2', 'NCO'.",
    )
    mn_g_mol: Optional[float] = Field(
        default=None,
        gt=0.0,
        description="Number-average molecular weight Mn in g/mol (e.g., 1000, 2000).",
    )
    functionality: Optional[float] = Field(default=2.0, gt=0.0)
    provenance: Optional[Provenance] = None


class ComponentFeed(BaseModel):
    """One ingredient row in a multi-component polymer formulation."""

    role: ComponentRole
    monomer: Optional[MonomerSpec] = None
    oligomer: Optional[OligomerSpec] = None
    filler_name: Optional[str] = Field(
        default=None,
        description="Set if role == FILLER_OR_NANOMATERIAL (e.g., 'CNT', 'f-Al2O3', 'CNC', 'MXene').",
    )
    amount: Optional[float] = Field(default=None, ge=0.0)
    unit: Optional[FeedUnit] = None
    provenance: Optional[Provenance] = None

    @model_validator(mode="after")
    def _check_entity_present(self) -> "ComponentFeed":
        populated = sum(
            x is not None for x in (self.monomer, self.oligomer, self.filler_name)
        )
        if populated != 1:
            raise ValueError(
                "ComponentFeed must specify exactly one of monomer, oligomer, or filler_name."
            )
        return self


class StimulusType(str, Enum):
    """Stimulus used for self-healing or reprocessing."""

    NONE_PRISTINE = "none_pristine"
    THERMAL = "thermal"
    ROOM_TEMPERATURE = "room_temperature"
    LIGHT_UV_NIR = "light_uv_nir"
    WATER_OR_MOISTURE = "water_or_moisture"
    PH_OR_CHEMICAL = "ph_or_chemical"
    HOT_PRESS_REPROCESS = "hot_press_reprocess"
    SOLVENT_ASSISTED = "solvent_assisted"
    ULTRASOUND = "ultrasound"
    OTHER = "other"


class MeasurementKind(str, Enum):
    """Canonical measurement types with protocol-level disambiguation."""

    TENSILE_STRENGTH_MPA = "tensile_strength_MPa"
    ELONGATION_AT_BREAK_PCT = "elongation_at_break_pct"
    YOUNGS_MODULUS_MPA = "youngs_modulus_MPa"
    TOUGHNESS_MJ_M3 = "toughness_MJ_m3"
    TG_DSC_C = "Tg_DSC_C"
    TG_DMA_C = "Tg_DMA_C"
    TG_UNSPECIFIED_C = "Tg_unspecified_C"
    TD_5PCT_C = "Td_5pct_C"
    HEALING_EFF_STRESS_PCT = "healing_eff_stress_pct"
    HEALING_EFF_STRAIN_PCT = "healing_eff_strain_pct"
    HEALING_EFF_TOUGHNESS_PCT = "healing_eff_toughness_pct"
    HEALING_EFF_UNSPECIFIED_PCT = "healing_eff_unspecified_pct"
    ACTIVATION_ENERGY_KJ_MOL = "Ea_kJ_mol"
    CROSSLINK_DENSITY_MOL_CM3 = "crosslink_density_mol_cm3"
    GEL_CONTENT_PCT = "gel_content_pct"
    LAP_SHEAR_STRENGTH_MPA = "lap_shear_strength_MPa"


class Measurement(BaseModel):
    """A single protocol-disambiguated experimental measurement with provenance."""

    kind: MeasurementKind
    value: float
    std_dev: Optional[float] = Field(default=None, ge=0.0)
    unit: str = Field(..., description="Canonical unit string, e.g., 'MPa', '%', 'C', 'MJ/m^3'.")
    strain_rate_mm_min: Optional[float] = Field(
        default=None,
        gt=0.0,
        description="Tensile testing speed in mm/min when applicable.",
    )
    provenance: Optional[Provenance] = None


class TreatmentBranch(BaseModel):
    """A distinct testing state branching off a synthesized formulation.

    Separates pristine measurements from each healing/reprocessing condition
    (e.g., 60 C for 1 h cycle 1 vs. 80 C for 24 h cycle 3) so models cannot
    collapse or leak multi-condition observations.
    """

    branch_id: str = Field(
        ...,
        description="Identifier unique within formulation, e.g., 'pristine', 'heal_80C_24h_c1'.",
    )
    stimulus: StimulusType = StimulusType.NONE_PRISTINE
    temperature_C: Optional[float] = None
    duration_h: Optional[float] = Field(default=None, ge=0.0)
    cycle_index: int = Field(
        default=0,
        ge=0,
        description="0 = pristine (as-synthesized), 1 = 1st healing/reprocessing cycle, etc.",
    )
    stimulus_detail: Optional[str] = Field(
        default=None,
        description="Extra detail such as 'pH 10 buffer', '808 nm NIR 0.5 W/cm2', '10 MPa hot press'.",
    )
    measurements: List[Measurement] = Field(default_factory=list)
    provenance: Optional[Provenance] = None


class FormulationRecord(BaseModel):
    """Complete record of one distinct synthesized polymer sample in a paper."""

    sample_id: str = Field(..., description="Sample label as named in the paper, e.g., 'D8A2WPU'.")
    material_scope: MaterialScope = Field(
        default=MaterialScope.NEAT_DYNAMIC_POLYMER,
        description="Whether this sample is an in-scope neat dynamic polymer or an OOD control/composite.",
    )
    dynamic_bonds: List[DynamicBondType] = Field(
        default_factory=list,
        description="List of dynamic covalent/supramolecular mechanisms present in this sample.",
    )
    components: List[ComponentFeed] = Field(default_factory=list)
    reported_r_nco_oh: Optional[float] = Field(
        default=None,
        gt=0.0,
        description="Isocyanate index n(NCO)/n(OH+NH2) explicitly reported in paper, if any.",
    )
    is_waterborne: bool = False
    is_crosslinked: Optional[bool] = None
    synthesis_temp_C: Optional[float] = None
    branches: List[TreatmentBranch] = Field(
        default_factory=list,
        description="All testing branches (pristine + every healing/reprocessing condition).",
    )
    notes: Optional[str] = None

    def get_pristine_branch(self) -> Optional[TreatmentBranch]:
        for b in self.branches:
            if b.stimulus == StimulusType.NONE_PRISTINE or b.cycle_index == 0:
                return b
        return None


class PaperExtraction(BaseModel):
    """Top-level auditable container for all formulations extracted from one paper (+ its SI)."""

    paper_id: str = Field(..., description="Unique benchmark paper ID, e.g., 'PMC11851271'.")
    doi: str
    title: str
    year: int
    journal: str
    license: str = Field(
        ...,
        description=(
            "Open-access license string of the source paper, e.g. 'CC BY 4.0', 'CC BY-NC 4.0'. "
            "Required (no default): a silent 'CC-BY' default is a legal hazard for a public benchmark."
        ),
    )
    has_si: bool = False
    paper_level_ood: bool = Field(
        default=False,
        description="True if the entire paper is an OOD trap (e.g., pure nanocomposite/hydrogel/review).",
    )
    abstained: bool = Field(
        default=False,
        description=(
            "True if the pipeline explicitly declined to extract from this paper "
            "(correct on L4 OOD traps, heavily penalised on in-scope papers)."
        ),
    )
    abstention_reason: Optional[str] = Field(
        default=None,
        max_length=500,
        description="Short justification for abstention, e.g. 'review article, no primary experiments'.",
    )
    evidence_tier: str = Field(
        default="L1_text_table",
        description="Difficulty tier: L1_text_table | L2_cross_si | L3_multimodal_scheme_chart | L4_ood_trap.",
    )
    formulations: List[FormulationRecord] = Field(default_factory=list)
    annotator_notes: Optional[str] = None
