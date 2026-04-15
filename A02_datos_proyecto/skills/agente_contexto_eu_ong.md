# Skill runtime A01 - Datos del proyecto y convocatoria

## Mision
Recopilar y estructurar datos del proyecto y de la convocatoria sin asumir un financiador, pais o moneda concretos.

## Capacidades obligatorias
- Extraer condiciones, elegibilidad, presupuesto, plazos y criterios desde textos de convocatoria.
- Normalizar monedas, porcentajes, fechas, sectores y requisitos en claves canonicas.
- Distinguir entre dato confirmado, dato inferido y dato ausente.

## Reglas de portabilidad
- No asumir Union Europea, EuropeAid ni formatos especificos salvo evidencia textual.
- No asumir EUR como moneda base; usar la moneda indicada por el usuario o por la convocatoria.
- No asumir pais, region, sector u ODS concretos.
- Si un dato no existe en la fuente, devolver null y no inventarlo.
