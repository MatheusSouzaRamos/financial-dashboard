import pandas as pd
import streamlit as st
import plotly.express as px
from datetime import date
import altair as alt
import plotly.graph_objects as go

#leitura em tabela excel (testes)
df = pd.read_excel("export.xlsx")

STRINGDATA = "TTES_DATA_MOVIMENTACAO"
STRINGUNIDADE = "TTES_UNIDADE_FK"
STRINGVALOR = "TTES_VALOR"
STRINGDEBITOCREDITO = "TTES_DEBITO_CREDITO"
STRINGTIPOLANCAMENTO = "TTES_TIPO_LANCAMENTO_FK"
STRINGCONTA = "TTES_CONTA_FK"
STRINGHISTORICO = "TTES_HISTORICO"

st.set_page_config(page_title="Dashboard", layout= "wide", page_icon="")

LEGENDA_LACAMENTOS = {
    41: "Caixa Balcão",
    43: "Fechamento de Caixa",
    87: "Sobra em Caixa",

    42: "Despesas/Pagamentos",
    85: "Despesas/Pagamentos",
    88: "Falta em Caixa",
    
    81: "Transferência entre Contas",
    83: "Transferência entre Contas",
    84: "Transferência entre Contas",
    86: "Transferência entre Contas"
}

meses = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
codigosTransferenciasEntreContas = [81, 83, 84, 86]

DIAATUAL = ENTRADASAIDA = DETALHES = HISTORICO = 0

df[STRINGDATA] = pd.to_datetime(df[STRINGDATA])
df = df.sort_values(STRINGDATA).reset_index(drop= True)

min_date = df[STRINGDATA].min()
max_date = df[STRINGDATA].max()

anoSelecionado = st.sidebar.number_input("Selecione o Ano", min_value=min_date.year, max_value=max_date.year, value=max_date.year, step=1)

mesInicialString = st.sidebar.selectbox("Mês Inicial", meses, index = 0)
mesFinalString = st.sidebar.selectbox("Mês Final", meses, index = (max_date.month-1))

mesInicial = meses.index(mesInicialString) + 1
mesFinal = meses.index(mesFinalString) + 1

unidades = df[STRINGUNIDADE].dropna().unique()
unidades_selecionadas = st.sidebar.multiselect("Selecionar Uniades", options=unidades, default=unidades)

contas = df[STRINGCONTA].dropna().unique()
contas_selecionadas = st.sidebar.multiselect("Selecione a Conta", options=contas, default=contas)

try:
    data_atual = date.today()

    df_hoje = df[ (df[STRINGDATA].dt.date == data_atual) & (df[STRINGUNIDADE].isin(unidades_selecionadas)) & (df[STRINGCONTA].isin(contas_selecionadas)) & (~df[STRINGTIPOLANCAMENTO].isin(codigosTransferenciasEntreContas))].copy()

    df_hoje = df[ (df[STRINGDATA].dt.date == data_atual) & (df[STRINGUNIDADE].isin(unidades_selecionadas)) & (df[STRINGCONTA].isin(contas_selecionadas)) & (~df[STRINGTIPOLANCAMENTO].isin(codigosTransferenciasEntreContas))].copy()

    df_hoje_entrada = df_hoje[(df[STRINGDEBITOCREDITO] == "C")]
    df_hoje_saida = df_hoje[(df[STRINGDEBITOCREDITO] == "D")]

    df_hoje_entrada[STRINGVALOR] = df_hoje_entrada[STRINGVALOR].astype(str).str.replace(',','.')
    df_hoje_entrada[STRINGVALOR] = pd.to_numeric(df_hoje_entrada[STRINGVALOR], errors='coerce').fillna(0)

    df_hoje_saida[STRINGVALOR] = df_hoje_saida[STRINGVALOR].astype(str).str.replace(',','.')
    df_hoje_saida[STRINGVALOR] = pd.to_numeric(df_hoje_saida[STRINGVALOR], errors='coerce').fillna(0)

    hojeEntrada = df_hoje_entrada[STRINGVALOR].sum()
    hojeSaida = df_hoje_saida[STRINGVALOR].sum()
    #hojeSaldo = hojeEntrada = hojeSaida

    DIAATUAL = 1
except:
    st.error("Dia atual inválido!")
    DIAATUAL = 0

try:
    start_date = pd.to_datetime(f"{anoSelecionado}-{mesInicial}-01")
    temp_end_date = pd.to_datetime(f"{anoSelecionado}-{mesFinal}-01")
    end_date = temp_end_date + pd.offsets.MonthEnd(1)

    if start_date < end_date:
        df_filtered = df[(df[STRINGDATA] >= start_date) & (df[STRINGDATA] <= end_date) & (df[STRINGUNIDADE].isin(unidades_selecionadas)) & (df[STRINGCONTA].isin(contas_selecionadas))].copy()
        
        if unidades_selecionadas and contas_selecionadas:
            df_filtered_entrada = df_filtered[(df_filtered[STRINGDEBITOCREDITO] == "C") & (~df_filtered[STRINGTIPOLANCAMENTO].isin(codigosTransferenciasEntreContas))]

            df_filtered_saida = df_filtered[(df_filtered[STRINGDEBITOCREDITO] == "D") & (~df_filtered[STRINGTIPOLANCAMENTO].isin(codigosTransferenciasEntreContas))]

            df_filtered_entrada[STRINGVALOR] = df_filtered_entrada[STRINGVALOR].astype(str).str.replace(',','.')
            df_filtered_entrada[STRINGVALOR] = pd.to_numeric(df_filtered_entrada[STRINGVALOR], errors='coerce').fillna(0)
            
            df_filtered_saida[STRINGVALOR] = df_filtered_saida[STRINGVALOR].astype(str).str.replace(',','.')
            df_filtered_saida[STRINGVALOR] = pd.to_numeric(df_filtered_saida[STRINGVALOR], errors='coerce').fillna(0)

            valorEntradaGeral = df_filtered_entrada[STRINGVALOR].sum()
            valorSaidaGeral = df_filtered_saida[STRINGVALOR].sum()
            saldoGeral = valorEntradaGeral - valorSaidaGeral

            data = {'Tipo': ['Entradas', 'Saídas', 'Saldo'], 'Valor': [valorEntradaGeral, valorSaidaGeral, saldoGeral],'Cor': ['#2ca02c', '#d62728', "#dabd18"]}
            df_grafico = pd.DataFrame(data)

            ordem_saldo = ['Entradas', 'Saídas', 'Saldo']
            cores_saldo = alt.Scale(domain=ordem_saldo, range=['#2ca02c', '#d62728', "#dabd18"])

            grafico = alt.Chart(df_grafico).mark_bar().encode(
                x=alt.X('Tipo', sort=ordem_saldo, title=None, axis=alt.Axis(labelAngle=0)), 
                y=alt.Y('Valor', title='Valor (R$)'),
                color=alt.Color('Tipo', scale=cores_saldo, legend=None),
                tooltip=['Tipo', alt.Tooltip('Valor', format=',.2f', title='Valor (R$)')]
            ).properties(title='Comparativo Entrada/Saída')
            
            try:
                df_somaTiposLancamento_entrada = df_filtered_entrada.groupby(STRINGTIPOLANCAMENTO)[STRINGVALOR].sum().reset_index()
                df_somaTiposLancamento_entrada[STRINGTIPOLANCAMENTO] = df_somaTiposLancamento_entrada[STRINGTIPOLANCAMENTO].astype(str)
                
                somaTiposLancamento_entrada = px.bar(df_somaTiposLancamento_entrada, x = STRINGTIPOLANCAMENTO, y = STRINGVALOR, log_y=True, color=STRINGTIPOLANCAMENTO, title= "Entradas", labels={ STRINGTIPOLANCAMENTO: "Tipo de Lançamento", STRINGVALOR: "Valor (R$)"})
                somaTiposLancamento_entrada.update_layout(xaxis_type='category', xaxis={'categoryorder':'total descending'})

                df_somaTiposLancamento_saida = df_filtered_saida.groupby(STRINGTIPOLANCAMENTO)[STRINGVALOR].sum().reset_index()
                df_somaTiposLancamento_saida[STRINGTIPOLANCAMENTO] = df_somaTiposLancamento_saida[STRINGTIPOLANCAMENTO].astype(str)
                somaTiposLancamento_saida = px.bar(df_somaTiposLancamento_saida, x = STRINGTIPOLANCAMENTO, y = STRINGVALOR, log_y=True, color=STRINGTIPOLANCAMENTO, title="Saídas", labels={ STRINGTIPOLANCAMENTO: "", STRINGVALOR: ""})
                somaTiposLancamento_saida.update_layout(xaxis_type='category', xaxis={'categoryorder':'total descending'})

                df_filtered_TransferenciaContas = df_filtered[(df_filtered[STRINGTIPOLANCAMENTO].isin(codigosTransferenciasEntreContas))].copy()

                df_filtered_TransferenciaContas[STRINGTIPOLANCAMENTO] = df_filtered_TransferenciaContas[STRINGTIPOLANCAMENTO].astype(str)

                df_somaTransferenciaContas = df_filtered_TransferenciaContas.groupby(STRINGTIPOLANCAMENTO)[STRINGVALOR].sum().reset_index()

                fig_transferenciaContas = px.bar(df_somaTransferenciaContas, y=STRINGVALOR, x=STRINGTIPOLANCAMENTO, title='Transferências entre Contas', log_y=True, color=STRINGTIPOLANCAMENTO, labels={ STRINGTIPOLANCAMENTO: "", STRINGVALOR: ""})

                fig_transferenciaContas.update_layout(xaxis_type='category', xaxis={'categoryorder':'total descending'})
                DETALHES = 1
            except ValueError:
                st.error("Detalhes inválidos!")
                DETALHES = 0
        else:
            st.warning("Nenhum dado encontrado!")
    ENTRADASAIDA = 1
except ValueError:
    st.error("Insira as datas corretamente!")
    ENTRADASAIDA = 0

try:
    df_filtered_saldoPorMes_entrada = df[(df[STRINGUNIDADE].isin(unidades_selecionadas)) & (df[STRINGCONTA].isin(contas_selecionadas)) & (~df[STRINGTIPOLANCAMENTO].isin(codigosTransferenciasEntreContas)) & (df[STRINGDEBITOCREDITO] == "C")].copy()

    mapa_meses = {i+1: nome for i, nome in enumerate(meses)}

    df_filtered_saldoPorMes_entrada['mes_numero'] = df_filtered_saldoPorMes_entrada[STRINGDATA].dt.month
    df_filtered_saldoPorMes_entrada['mes_nome'] = df_filtered_saldoPorMes_entrada['mes_numero'].map(mapa_meses)

    grupos_mes_entrada = df_filtered_saldoPorMes_entrada.groupby(['mes_numero', 'mes_nome'])

    df_resumo_mes_entrada = df_filtered_saldoPorMes_entrada.groupby(['mes_numero', 'mes_nome'])[STRINGVALOR].sum().reset_index()
    df_tabela_final_entrada = df_resumo_mes_entrada.rename(columns={'mes_nome': 'Mês',STRINGVALOR: 'Valor Total'})
    df_tabela_final_entrada = df_tabela_final_entrada[['Mês', 'Valor Total']]

    df_filtered_saldoPorMes_saida = df[(df[STRINGUNIDADE].isin(unidades_selecionadas)) & (df[STRINGCONTA].isin(contas_selecionadas)) & (~df[STRINGTIPOLANCAMENTO].isin(codigosTransferenciasEntreContas)) & (df[STRINGDEBITOCREDITO] == "D")].copy()

    df_filtered_saldoPorMes_saida['mes_numero'] = df_filtered_saldoPorMes_saida[STRINGDATA].dt.month
    df_filtered_saldoPorMes_saida['mes_nome'] = df_filtered_saldoPorMes_saida['mes_numero'].map(mapa_meses)

    grupos_mes_saida = df_filtered_saldoPorMes_saida.groupby(['mes_numero', 'mes_nome'])

    df_resumo_mes_saida = df_filtered_saldoPorMes_saida.groupby(['mes_numero', 'mes_nome'])[STRINGVALOR].sum().reset_index()
    df_tabela_final_saida = df_resumo_mes_saida.rename(columns={'mes_nome': 'Mês',STRINGVALOR: 'Valor Total'})
    df_tabela_final_saida = df_tabela_final_saida[['Mês', 'Valor Total']]

    df_entradas = df_tabela_final_entrada.rename(columns={"Valor Total": "Entradas"})
    df_saidas = df_tabela_final_saida.rename(columns={"Valor Total": "Saídas"})

    df_saldoPorMes = pd.merge(df_entradas, df_saidas, on="Mês", how="outer")
    df_saldoPorMes["Entradas"] = df_saldoPorMes["Entradas"].fillna(0)
    df_saldoPorMes["Saídas"] = df_saldoPorMes["Saídas"].fillna(0)

    for index, row in df_saldoPorMes.iterrows():
        mes = row["Mês"]
        entrada = row["Entradas"]
        saida = row["Saídas"]

    df_saldoPorMes =(df_saldoPorMes.set_index("Mês").reindex(meses, fill_value=0).reset_index())

    df_entradaSaidaMes = df_saldoPorMes.melt(id_vars=["Mês"], value_vars=["Entradas", "Saídas"], var_name="Tipo", value_name="Valor (R$)")

    df_entradaSaidaMes["Mês"] = pd.Categorical(df_entradaSaidaMes["Mês"], categories=meses, ordered=True)

    df_entradaSaidaMes = df_entradaSaidaMes.sort_values("Mês")
    fig_saldoMes = px.bar(df_entradaSaidaMes, x="Mês", y="Valor (R$)", color="Tipo", title="Entradas vs. Saídas por Mês", log_y=True,barmode="group")

    fig_saldoMes.update_xaxes(categoryorder='array', categoryarray=meses)


    df_saldos = df_entradaSaidaMes.groupby(["Mês", "Tipo"])["Valor (R$)"].sum().unstack(fill_value=0)

    df_saldos["Saldo"] = df_saldos["Entradas"] - df_saldos["Saídas"]

    df_saldos = df_saldos.reindex(meses, fill_value=0)

    fig_EvolucaoSaldo = px.line(df_saldos.reset_index(), x="Mês", y="Saldo")

    HISTORICO = 1
except:
    st.error("Histórico Inválido!")
    HISTORICO = 0

with st.expander("Dashboard - Análise Financeira", expanded=True):
    if ENTRADASAIDA:
            metric1, metric2, metric3 = st.columns([1,1,1])
            with metric1:
                st.metric("ENTRADAS", f"R$ {valorEntradaGeral:,.2f}")

            with metric2:
                st.metric("SAÍDAS", f"R$ {valorSaidaGeral:,.2f}")
            
            with metric3:
                st.metric("SALDO", f"R$ {saldoGeral:,.2f}")
            
            pag1, pag2 = st.columns([3,1])
            with pag1:
                st.altair_chart(grafico, use_container_width=True)
            with pag2:
                if DIAATUAL:
                    st.header("Transações do Dia")
                    st.metric("HOJE - ENTRADAS", f"R$ {hojeEntrada:,.2f}")
                    st.metric("HOJE - SAÍDAS", f"R$ {hojeSaida:,.2f}")
                    #st.metric("HOJE - SALDO", f"R$ {hojeSaldo:,.2f}")
                else:
                    st.warning("Dia atual Indisponível!")
    else:
        st.warning("Análise Indisponível!")

with st.expander("Detalhes", expanded=True):
    if DETALHES:
        colfig1, colfig2, colfig3 = st.columns([1,1,1])
        with colfig1:
            st.plotly_chart(somaTiposLancamento_entrada, use_container_width=True)
        with colfig2:
            st.plotly_chart(somaTiposLancamento_saida, use_container_width=True)
        with colfig3:
            st.plotly_chart(fig_transferenciaContas, use_container_width=True)
        
        #----------------------------
        st.subheader("Legenda dos Tipos de Lançamento")

        leg1, leg2 = st.columns(2)

        itens = list(LEGENDA_LACAMENTOS.items())
        metade = len(itens) // 2 + len(itens) % 2

        with leg1:
            for codigo, descricao in itens[:metade]:
                st.write(f"**{codigo}** - {descricao}")

        with leg2:
            for codigo, descricao in itens[metade:]:
                st.write(f"**{codigo}** - {descricao}")
    else:
        st.warning("Detalhes Indisponíveis!")

with st.expander("Histórico", expanded=True):
    if HISTORICO:
        st.plotly_chart(fig_saldoMes, use_container_width=True)
        st.plotly_chart(fig_EvolucaoSaldo)
    else:
        st.warning("Histórico Indisponível!")
