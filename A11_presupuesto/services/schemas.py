"""Pydantic v2 schemas for inter-stage JSON contracts.

Each stage transition has a rigid contract validated here.
If a contract fails, the orchestrator halts the pipeline.
"""
from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field, field_validator


# ════════════════════════════════════════════════════════════════
# ETAPA 1 → ETAPA 2: Acciones extraidas
# ════════════════════════════════════════════════════════════════

class ActionSchema(BaseModel):
    """Una accion del proyecto vinculada a OE/RE."""
    oe_id: str = Field(..., min_length=1)
    re_id: str = Field(..., min_length=1)
    accion_id: str = Field(..., min_length=1)
    nombre_accion: str = Field(..., min_length=3)
    descripcion: str = Field(..., min_length=10)
    proposito: str = Field(..., min_length=10)
    entregable: str = Field(..., min_length=5)
    frecuencia: str = Field(default='unica vez')
    duracion_meses: int = Field(..., ge=1)
    mes_inicio: int = Field(..., ge=1)
    mes_fin: int = Field(..., ge=1)
    dependencia: Optional[str] = None
    lugar_ejecucion: str = Field(default='')
    poblacion_objetivo: str = Field(default='')
    justificacion_re: str = Field(default='')

    @field_validator('mes_fin')
    @classmethod
    def fin_after_inicio(cls, v, info):
        inicio = info.data.get('mes_inicio', 1)
        if v < inicio:
            raise ValueError(f'mes_fin ({v}) < mes_inicio ({inicio})')
        return v


class Stage1Output(BaseModel):
    """Contrato de salida de la Etapa 1."""
    acciones: list[ActionSchema] = Field(..., min_length=1)


# ════════════════════════════════════════════════════════════════
# ETAPA 2 → ETAPA 3: Recursos por accion
# ════════════════════════════════════════════════════════════════

CATEGORIAS_VALIDAS = [
    'personal_directo', 'personal_transversal',
    'material_fungible', 'equipos', 'servicios',
    'transporte', 'alquileres', 'costos_administrativos',
]


class ResourceSchema(BaseModel):
    """Un recurso necesario para ejecutar una accion."""
    item_id: str = Field(..., min_length=1)
    accion_id: str = Field(..., min_length=1)
    categoria: str
    subcategoria: str = ''
    nombre_recurso: str = Field(..., min_length=3)
    especificacion_tecnica: str = ''
    unidad_medida: str = Field(..., min_length=1)
    cantidad: float = Field(..., gt=0)
    regla_calculo: str = Field(..., min_length=5,
                               description='Formula o criterio que justifica la cantidad')
    es_directo: bool = True
    es_compra: bool = False
    periodo_uso: str = ''
    pais: str = ''
    ciudad: str = ''
    moneda_objetivo: str = 'EUR'

    @field_validator('categoria')
    @classmethod
    def validate_categoria(cls, v):
        normalized = v.strip().lower().replace(' ', '_')
        if normalized not in CATEGORIAS_VALIDAS:
            # Allow flexible matching
            for cat in CATEGORIAS_VALIDAS:
                if normalized in cat or cat in normalized:
                    return cat
            return normalized  # Accept but flag in validation
        return normalized


class Stage2Output(BaseModel):
    """Contrato de salida de la Etapa 2."""
    recursos: list[ResourceSchema] = Field(..., min_length=1)


# ════════════════════════════════════════════════════════════════
# ETAPA 3 → ETAPA 4: Items costeados
# ════════════════════════════════════════════════════════════════

class PriceRecord(BaseModel):
    """Registro de precio de una fuente."""
    fuente: str = ''
    url: str = ''
    tipo_fuente: str = 'C'  # A/B/C
    precio: float = Field(..., gt=0)
    moneda: str = 'EUR'
    fecha_consulta: str = ''
    pais: str = ''
    ciudad_region: str = ''
    confiabilidad: float = Field(default=0.5, ge=0.0, le=1.0)
    observaciones: str = ''
    factor_ajuste: float = 1.0


class CostItemSchema(BaseModel):
    """Un item completamente costeado."""
    item_id: str
    accion_id: str
    re_id: str = ''
    oe_id: str = ''
    nombre: str
    categoria: str
    subcategoria: str = ''
    unidad: str
    cantidad: float = Field(..., gt=0)
    regla_calculo: str
    pu_consolidado: float = Field(..., gt=0)
    total: float = Field(..., gt=0)
    fuentes_precio: list[PriceRecord] = Field(default_factory=list)
    confiabilidad_precio: float = Field(default=0.5, ge=0.0, le=1.0)
    moneda: str = 'EUR'
    ajustes_aplicados: str = ''
    es_directo: bool = True
    es_compra: bool = False
    periodo_uso: str = ''

    @field_validator('total')
    @classmethod
    def total_matches(cls, v, info):
        cant = info.data.get('cantidad', 0)
        pu = info.data.get('pu_consolidado', 0)
        expected = round(cant * pu, 2)
        if abs(v - expected) > 0.01:
            raise ValueError(
                f'total ({v}) != cantidad ({cant}) * PU ({pu}) = {expected}'
            )
        return v


class Stage3Output(BaseModel):
    """Contrato de salida de la Etapa 3."""
    items_costeados: list[CostItemSchema] = Field(..., min_length=1)


# ════════════════════════════════════════════════════════════════
# ETAPA 4: Modelos financieros
# ════════════════════════════════════════════════════════════════

class BudgetLine(BaseModel):
    """Linea del presupuesto detallado."""
    id: str
    oe_id: str
    re_id: str
    accion_id: str
    item_id: str
    nombre: str
    categoria: str
    subcategoria: str = ''
    unidad: str
    cantidad: float
    pu: float
    total: float
    mes_inicio: int = 1
    mes_fin: int = 1
    responsable: str = ''
    fuente_precio: str = ''
    es_directo: bool = True


class ScheduleTask(BaseModel):
    """Tarea del cronograma Gantt."""
    id: str
    accion_id: str
    nombre: str
    inicio: int  # mes
    fin: int  # mes
    duracion: int  # meses
    dependencia: Optional[str] = None
    hito: bool = False
    responsable: str = ''


class CashFlowEntry(BaseModel):
    """Entrada mensual del flujo de caja."""
    mes: int
    ingresos: float
    egresos: float
    saldo: float
    saldo_acumulado: float


class ValidationIssue(BaseModel):
    """Issue detectado en validacion."""
    id: str
    tipo: str  # error, warning, info
    severidad: str  # alta, media, baja
    entidad: str  # que entidad tiene el problema
    campo: str
    mensaje: str
    sugerencia: str = ''
