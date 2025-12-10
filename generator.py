import numpy as np
import pandas as pd

np.random.seed(42)

# Número de empresas
n = 100_000

# Catálogos
rubros = ["comercio", "servicios", "manufactura", "agro", "construccion"]
tamanos = ["micro", "pequena", "mediana"]
departamentos = [
    "Amazonas", "Áncash", "Apurímac", "Arequipa", "Ayacucho", "Cajamarca", "Callao",
    "Cusco", "Huancavelica", "Huánuco", "Ica", "Junín", "La Libertad", "Lambayeque",
    "Lima", "Loreto", "Madre de Dios", "Moquegua", "Pasco", "Piura", "Puno",
    "San Martín", "Tacna", "Tumbes", "Ucayali"
]

# Año de evaluación aleatorio entre 2005 y 2024
anio = np.random.randint(2005, 2025, n)

# Año de fundación entre 1990 y 2004
anio_fund = np.random.randint(1990, 2005, n)
antiguedad = np.maximum(1, anio - anio_fund)

# Atributos categóricos
rubro = np.random.choice(rubros, n)
tamano = np.random.choice(tamanos, n, p=[0.5, 0.35, 0.15])
departamento = np.random.choice(departamentos, n)

# Trabajadores según tamaño
nro_trabajadores = np.where(
    tamano == "micro", np.random.randint(1, 10, n),
    np.where(tamano == "pequena", np.random.randint(10, 50, n),
             np.random.randint(50, 200, n))
)

# Activos base según tamaño
activos_base = np.where(
    tamano == "micro", np.random.uniform(20, 200, n),
    np.where(tamano == "pequena", np.random.uniform(200, 1000, n),
             np.random.uniform(1000, 5000, n))
)

# Crecimiento de activos dependiendo del año
growth_factor = 1 + 0.02 * (anio - 2005)
activos_miles = activos_base * np.random.uniform(0.9, 1.1, n) * growth_factor

# Deuda como ratio de activos
ratio_credito = np.random.uniform(0.1, 0.7, n)
saldo_credito_miles = activos_miles * ratio_credito * np.random.uniform(0.8, 1.2, n)

# Exportación (probabilidad por rubro + tamaño)
p_exporta = (
    0.1
    + np.isin(rubro, ["manufactura", "agro"]) * 0.15
    + (tamano == "mediana") * 0.15
)
exporta_flag = np.random.binomial(1, p_exporta)

# Ventas base según tamaño
ventas_base = np.where(
    tamano == "micro", np.random.uniform(2, 15, n),
    np.where(tamano == "pequena", np.random.uniform(15, 60, n),
             np.random.uniform(60, 200, n))
)

# Ajuste por rubro
ventas_base *= np.select(
    [
        rubro == "manufactura",
        rubro == "servicios",
        rubro == "comercio",
        rubro == "agro",
        rubro == "construccion"
    ],
    [
        1.2, 1.0, 1.1, 0.9, 1.3
    ],
    default=1.0
)

# Ajuste por exportación
ventas_base *= np.where(exporta_flag == 1, np.random.uniform(1.1, 1.5, n), 1.0)

# Ajuste por personal
ventas_base *= (1 + nro_trabajadores / 300)

# Tendencia económica temporal
ventas_base *= (1 + 0.03 * (anio - 2005))

# Ruido final
ventas_prom_mensuales = ventas_base * np.random.uniform(0.85, 1.15, n)

# Gastos (30% a 80% de ventas)
gastos_miles = ventas_prom_mensuales * np.random.uniform(0.3, 0.8, n)

# Morosidad
ratio_deuda_activos = saldo_credito_miles / (activos_miles + 1e-3)
prob_moroso = 0.05 + 0.4 * ratio_deuda_activos
prob_moroso += (ventas_prom_mensuales < 10) * 0.1
prob_moroso = np.minimum(prob_moroso, 0.9)

moroso_flag = np.random.binomial(1, prob_moroso)

# Construcción del DataFrame
df = pd.DataFrame({
    "anio": anio,
    "rubro": rubro,
    "tamano": tamano,
    "departamento": departamento,
    "nro_trabajadores": nro_trabajadores,
    "antiguedad_anios": antiguedad,
    "saldo_credito_miles": np.round(saldo_credito_miles, 2),
    "activos_miles": np.round(activos_miles, 2),
    "gastos_miles": np.round(gastos_miles, 2),
    "exporta_flag": exporta_flag,
    "moroso_flag": moroso_flag,
    "ventas_prom_mensuales": np.round(ventas_prom_mensuales, 2)
})

# Guardar
df.to_csv("dataset_mipymes_100k.csv", index=False)

print(df.head())
print("Filas:", df.shape[0])
print("Columnas:", df.shape[1])
