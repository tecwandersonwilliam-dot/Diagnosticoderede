import streamlit as st
import math
import urllib.parse
from datetime import datetime
import pytz

# Configuração da Página
st.set_page_config(page_title="Simulador Diagnóstico M.T. - Wanderson William", layout="centered")

st.markdown("""
    <style>
    div[data-testid="stMetricValue"] { font-size: 1.5rem !important; }
    .stNumberInput input { font-size: 1.5rem !important; }
    </style>
    """, unsafe_allow_html=True)

st.title("⚡ Diagnóstico Trifásico MT/BT")
st.caption("Monitoramento por Fase + Neutro")

# Entrada de dados
st.subheader("📥 Entrada: Média Tensão (F-N)")
col_in1, col_in2, col_in3 = st.columns(3)
v_l1_n = col_in1.number_input("L1-N (V)", value=7967)
v_l2_n = col_in2.number_input("L2-N (V)", value=7967)
v_l3_n = col_in3.number_input("L3-N (V)", value=7967)

v_fases_fn = [v_l1_n, v_l2_n, v_l3_n]
v_nominal_mt = 13800
relacao = 36

if all(v > 0 for v in v_fases_fn):
    v_ff_lista = []
    resumo_fases = []
    
    # Cálculo das tensões de linha (Fase-Fase)
    for v_fn in v_fases_fn:
        v_ff_mt = v_fn * math.sqrt(3)
        v_ff_lista.append(v_ff_mt)
        resumo_fases.append({
            "ff_mt": v_ff_mt,
            "ff_bt": v_ff_mt / relacao,
            "ff_qdc": (v_ff_mt / relacao) * 0.97
        })

    # --- CÁLCULO DE DESEQUILÍBRIO (UNBALANCE) ---
    media_mt = sum(v_ff_lista) / 3
    maior_desvio = max([abs(v - media_mt) for v in v_ff_lista])
    percentual_desequilibrio = (maior_desvio / media_mt) * 100

    # --- ÁREA DE STATUS ---
    st.markdown("---")
    
    # Exibição do Desequilíbrio em destaque
    col_des_1, col_des_2 = st.columns([2, 1])
    with col_des_1:
        if percentual_desequilibrio > 2:
            st.warning(f"⚠️ **DESEQUILÍBRIO DE TENSÃO: {percentual_desequilibrio:.2f}%**")
            st.info("Nota: Desequilíbrios acima de 2% podem superaquecer o transformador.")
        else:
            st.success(f"✅ **DESEQUILÍBRIO DE TENSÃO: {percentual_desequilibrio:.2f}%** (Estável)")
    
    # Lógica de Alarme (Sua regra anterior de desvio da nominal)
    pior_v_ff = max(v_ff_lista, key=lambda x: abs(x - v_nominal_mt))
    desvio_nominal = abs((pior_v_ff - v_nominal_mt) / v_nominal_mt) * 100
    
    if desvio_nominal > 10:
        st.error(f"🚨 **STATUS CRÍTICO:** Tensão fora do limite de 10%")
    elif desvio_nominal >= 7:
        st.warning(f"⚠️ **STATUS AVISO:** Tensão entre 7% e 10%")

    # --- EXIBIÇÃO EM ABAS ---
    tabs = st.tabs(["🌐 Média Tensão", "🔌 Saída Trafo", "🏢 Painel QDC"])
    with tabs[0]:
        c1, c2, c3 = st.columns(3)
        c1.metric("L1-L2", f"{v_ff_lista[0]:.0f}V")
        c2.metric("L2-L3", f"{v_ff_lista[1]:.0f}V")
        c3.metric("L3-L1", f"{v_ff_lista[2]:.0f}V")

    # --- DATA E WHATSAPP ---
    fuso = pytz.timezone('America/Sao_Paulo')
    data_hora = datetime.now(fuso).strftime("%d/%m/%Y %H:%M:%S")

    texto_whatsapp = (
        f"*RELATÓRIO DE DESEQUILÍBRIO*\n"
        f"📅 {data_hora}\n\n"
        f"⚖️ *Desequilíbrio:* {percentual_desequilibrio:.2f}%\n"
        f"⚡ *Tensões MT:* {v_ff_lista[0]:.0f}V | {v_ff_lista[1]:.0f}V | {v_ff_lista[2]:.0f}V\n"
        f"🔌 *BT (Média):* {resumo_fases[0]['ff_bt']:.1f}V\n\n"
        f"© Engenharia Wanderson William"
    )
    
    link_wa = f"https://wa.me/?text={urllib.parse.quote(texto_whatsapp)}"
    st.markdown(f'<a href="{link_wa}" target="_blank"><button style="width:100%; background-color:#25D366; color:white; border:none; padding:12px; border-radius:10px; font-weight:bold; cursor:pointer;">📲 ENVIAR PARA WHATSAPP</button></a>', unsafe_allow_html=True)

st.caption("© 2025 Todos os direitos reservados: Wanderson William")