"""Los 78 concejos de Asturias, para el macro ``buscador_concejo``.

Son solo los nombres oficiales (un dato público, no un dato de ninguna web). Cada proyecto
decide a qué dirección lleva cada uno con ``url_ficha``.
"""

from __future__ import annotations

import unicodedata

CONCEJOS = (
    "Allande", "Aller", "Amieva", "Avilés", "Belmonte de Miranda", "Bimenes", "Boal",
    "Cabrales", "Cabranes", "Candamo", "Cangas de Onís", "Cangas del Narcea", "Caravia",
    "Carreño", "Caso", "Castrillón", "Castropol", "Coaña", "Colunga", "Corvera de Asturias",
    "Cudillero", "Degaña", "El Franco", "Gijón", "Gozón", "Grado", "Grandas de Salime",
    "Ibias", "Illano", "Illas", "Langreo", "Laviana", "Lena", "Llanera", "Llanes", "Mieres",
    "Morcín", "Muros de Nalón", "Nava", "Navia", "Noreña", "Onís", "Oviedo", "Parres",
    "Pesoz", "Peñamellera Alta", "Peñamellera Baja", "Piloña", "Ponga", "Pravia", "Proaza",
    "Quirós", "Las Regueras", "Ribadedeva", "Ribadesella", "Ribera de Arriba", "Riosa",
    "Salas", "San Martín de Oscos", "San Martín del Rey Aurelio", "San Tirso de Abres",
    "Santa Eulalia de Oscos", "Santo Adriano", "Sariego", "Siero", "Sobrescobio", "Somiedo",
    "Soto del Barco", "Tapia de Casariego", "Taramundi", "Teverga", "Tineo", "Valdés",
    "Vegadeo", "Villanueva de Oscos", "Villaviciosa", "Villayón", "Yernes y Tameza",
)


def identificador(nombre: str) -> str:
    """Nombre sin tildes, en minúsculas y con guiones: ``Cangas de Onís`` da ``cangas-de-onis``."""
    plano = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return "-".join("".join(c if c.isalnum() else " " for c in plano.lower()).split())
