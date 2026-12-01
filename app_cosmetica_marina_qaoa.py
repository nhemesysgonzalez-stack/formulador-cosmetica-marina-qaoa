import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from operator import itemgetter
from qiskit.quantum_info import SparsePauliOp
from qiskit.circuit.library import QAOAAnsatz
from qiskit.primitives import StatevectorEstimator
from qiskit_aer import AerSimulator
from scipy.optimize import minimize

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Formulador Cosmético Marino QAOA", page_icon="🌿", layout="wide")
st.title("🌿 Formulador Cuántico de Activos Marinos para Cosmética Sostenible (QAOA)")
st.subheader("Optimización de Sinergias Bioactivas de Microalgas del Mediterráneo")
st.write("Sistema de apoyo a I+D cosmético basado en **IBM Qiskit (QAOA)** para seleccionar combinaciones óptimas de extractos marinos maximizando eficacia y sostenibilidad bajo restricciones de compatibilidad química.")

# --- FICHA EJECUTIVA DE NEGOCIO Y ROI ---
with st.expander("📊 Impacto en I+D Cosmético, Perfiles Objetivo y Ventaja Tecnológica", expanded=True):
    col_info1, col_info2 = st.columns(2)
    with col_info1:
        st.markdown("""
        * **Perfiles y Sectores Objetivo:** Directores de I+D en cosmética natural y nutracéutica, formuladores químicos, empresas de biotecnología marina y productores de microalgas sostenibles.
        * **Problema que resuelve:** Formular cosmética marina de alto rendimiento exige equilibrar potencia antioxidante/hidratante, coste de extracción sostenible y evitar reacciones de oxidación o saturación entre activos incompatibles.
        """)
    with col_info2:
        st.markdown("""
        * **Ventaja frente a ensayos tradicionales:** En lugar de realizar decenas de pruebas de estabilidad en laboratorio a prueba y error, el circuito cuántico **QAOA** codifica las incompatibilidades químicas y límites de concentración directamente en el Hamiltoniano para identificar las sinergias más estables en segundos.
        * **Validación en Hardware Real (QPU):** Este entorno ejecuta simulación matemática exacta de Qiskit. Para ejecutar pruebas piloto sobre procesadores físicos de **IBM Quantum**, contactar al equipo de desarrollo al pie de página.
        """)

# --- MOTOR CUÁNTICO QAOA ---
def ejecutar_qaoa_cosmetica(df_activos, bloquear_0_2=True):
    pesos = []
    for idx, fila in df_activos.iterrows():
        puntuacion = (float(fila.get("Potencia_Cosmetica")) + float(fila.get("Eficiencia_Sostenible"))) / 100.0
        pesos.append(puntuacion)
        
    terminos = [
        ("IIIZ", -pesos.pop(0)),
        ("IIZI", -pesos.pop(0)),
        ("IZII", -pesos.pop(0)),
        ("ZIII", -pesos.pop(0)),
        ("IIZZ", 2.50), ("IZIZ", 2.50), ("ZIIZ", 2.50),
        ("IZZI", 2.50), ("ZIZI", 2.50), ("ZZII", 2.50)
    ]
    if bloquear_0_2:
        terminos.append(("IZIZ", 4.00))
        
    hamiltoniano = SparsePauliOp.from_list(terminos)
    circuito_qaoa = QAOAAnsatz(cost_operator=hamiltoniano, reps=2)
    estimador = StatevectorEstimator()
    
    def funcion_coste(angulos):
        trabajo = estimador.run([(circuito_qaoa, hamiltoniano, angulos)])
        return float(next(iter(trabajo.result())).data.evs)
        
    res_opt = minimize(funcion_coste, [0.5, 0.5, 0.5, 0.5], method="COBYLA")
    circuito_final = circuito_qaoa.assign_parameters(res_opt.x)
    circuito_final.measure_all()
    
    simulador = AerSimulator()
    conteos = simulador.run(circuito_final.decompose(reps=3), shots=1000).result().get_counts()
    
    ganador_bin = max(conteos, key=conteos.get)
    bits = ganador_bin[::-1]
    return bits, conteos

# --- MENÚ LATERAL ---
st.sidebar.header("🧪 Parámetros de Formulación")
modo = st.sidebar.radio(
    "Fuente de ingredientes marinos:",
    (
        "1. Catálogo Mediterráneo (Predefinido)",
        "2. Control Numérico Manual",
        "3. Subir Tabla de Activos (CSV / Excel)"
    )
)
bloquear_incompatibilidad = st.sidebar.checkbox("Restricción química: Evitar saturación lipídica Astaxantina (q0) + Betacaroteno (q2)", value=True)

df_trabajo = None

if modo == "1. Catálogo Mediterráneo (Predefinido)":
    df_trabajo = pd.DataFrame({
        "Activo_Marino": [
            "Astaxantina_Antiedad",
            "Ficocianina_Calmante",
            "Betacaroteno_Delta",
            "Exopolisacaridos_Hidratante"
        ],
        "Potencia_Cosmetica": list((96, 84, 92, 88)),
        "Eficiencia_Sostenible": list((65, 92, 85, 90))
    })
    st.subheader("1. Bioactivos Marinos Seleccionables (Catálogo Base)")
    st.dataframe(df_trabajo, use_container_width=True)

elif modo == "2. Control Numérico Manual":
    st.subheader("1. Ajuste Manual de Potencia y Sostenibilidad")
    st.write("Modifica directamente los índices de eficacia cosmética y eficiencia sostenible de cada extracto:")
    df_base = pd.DataFrame({
        "Activo_Marino": ["Activo_0_Antiedad", "Activo_1_Calmante", "Activo_2_Regenerador", "Activo_3_Hidratante"],
        "Potencia_Cosmetica": list((96, 84, 92, 88)),
        "Eficiencia_Sostenible": list((65, 92, 85, 90))
    })
    df_trabajo = st.data_editor(df_base, num_rows="fixed", use_container_width=True)

else:
    st.subheader("1. Carga de Ingredientes Propios (CSV o Excel)")
    st.write("Sube un archivo con **4 filas** y las columnas: `Activo_Marino`, `Potencia_Cosmetica`, `Eficiencia_Sostenible`.")
    plantilla = pd.DataFrame({
        "Activo_Marino": ["Extracto_Alga_Roja", "Extracto_Spirulina", "Extracto_Dunaliella", "Extracto_Laminaria"],
        "Potencia_Cosmetica": list((94, 85, 90, 87)),
        "Eficiencia_Sostenible": list((70, 93, 84, 89))
    })
    st.download_button(
        label="📥 Descargar plantilla CSV de formulación cosmética",
        data=plantilla.to_csv(index=False).encode('utf-8'),
        file_name="plantilla_cosmetica_marina.csv",
        mime="text/csv"
    )
    archivo = st.file_uploader("Sube tu archivo CSV o Excel (.xlsx)", type=["csv", "xlsx"])
    if archivo is not None:
        df_trabajo = pd.read_csv(archivo) if archivo.name.endswith('.csv') else pd.read_excel(archivo)
        st.dataframe(df_trabajo.head(4), use_container_width=True)

# --- EJECUCIÓN ---
if df_trabajo is not None and len(df_trabajo) >= 4:
    if st.button("🚀 Optimizar Fórmula Cosmética con QAOA"):
        with st.spinner("Calculando sinergias bioactivas y estabilidad química con QAOA..."):
            bits_ganadores, conteos = ejecutar_qaoa_cosmetica(df_trabajo.head(4), bloquear_incompatibilidad)
            
            activos_elegidos = []
            for i in range(4):
                if bits_ganadores[i] == '1':
                    activos_elegidos.append(str(df_trabajo.iloc[i].get("Activo_Marino")))
                    
            st.subheader("2. Sinergia Cosmética Recomendada por el Circuito QAOA")
            st.success(f"✅ **Fórmula óptima recomendada:** {' + '.join(activos_elegidos)}")
            
            puntos_sinergia = sum([int(df_trabajo.iloc[i].get("Potencia_Cosmetica")) + int(df_trabajo.iloc[i].get("Eficiencia_Sostenible")) for i in range(4) if bits_ganadores[i] == '1'])
            nota_quimica = "evitando la incompatibilidad química entre q0 y q2" if bloquear_incompatibilidad else "sin restricciones de incompatibilidad química"
            st.info(f"💡 **Justificación de formulación:** Esta combinación alcanza un índice global de eficacia y sostenibilidad de **{puntos_sinergia} puntos**, equilibrando potencia bioactiva con bajo impacto de extracción y {nota_quimica}.")
            
            col1, col2 = st.columns(2)
            col1.metric("Estado Cuántico Ganador (q0-q3)", bits_ganadores)
            col2.metric("Frecuencia de Muestreo", f"{conteos.get(bits_ganadores[::-1])} / 1000 disparos")
            
            top_conteos = dict(sorted(conteos.items(), key=itemgetter(1), reverse=True)[:5])
            etiquetas_ordenadas = []
            for k in top_conteos.keys():
                bits_k = k[::-1]
                nombres = [str(df_trabajo.iloc[i].get("Activo_Marino")).split("_").pop(0) for i in range(4) if bits_k[i] == '1']
                etiquetas_ordenadas.append("\n+ ".join(nombres) if nombres else "Ninguna")
            valores_ordenados = list(top_conteos.values())
            
            fig, ax = plt.subplots(figsize=(8, 3.4))
            ax.bar(etiquetas_ordenadas, valores_ordenados, color='#008080')
            ax.set_title("Comparativa QAOA: Combinaciones Bioactivas Más Eficaces")
            ax.set_xlabel("Sinergias Evaluadas")
            ax.set_ylabel("Frecuencia (de 1000 disparos)")
            ax.tick_params(axis='x', labelsize=9)
            st.pyplot(fig)

# --- PIE DE PÁGINA Y CONTACTO ---
st.divider()
st.subheader("💬 Validación en Chip Real IBM y Colaboraciones")
col_c1, col_c2 = st.columns(2)
with col_c1:
    if st.button("👍 ¡Esta herramienta me ha resultado útil!"):
        st.toast("¡Gracias por tu valoración! Seguimos impulsando la biotecnología marina sostenible.")
with col_c2:
    st.markdown("¿Deseas validar este formulador en hardware cuántico real de **IBM Quantum** o adaptarlo a tu laboratorio?")
    st.markdown("📩 **Correo directo:** [nhemesysgonzalez@gmail.com](mailto:nhemesysgonzalez@gmail.com) | 💬 **[Comentarios en GitHub](https://github.com /nhemesysgonzalez-stack/formulador-cosmetica-marina-qaoa/issues)**")
  
