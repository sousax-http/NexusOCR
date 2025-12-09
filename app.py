import streamlit as st
from datetime import datetime
import io

# ==============================================================================
# 1. FUNÇÕES DE FORMATAÇÃO (O MOTOR DO LAYOUT)
# ==============================================================================
def fmt_txt(valor, tamanho):
    """Formata Texto: Maiúsculo, remove acentos básicos, alinha à esquerda"""
    valor = str(valor).upper().strip()
    # Remove caracteres proibidos simples se necessário
    return valor[:tamanho].ljust(tamanho, ' ')

def fmt_num(valor, tamanho):
    """Formata Números: Remove pontos/vírgulas, alinha à direita com zeros"""
    if valor == '' or valor is None:
        valor = '0'
    valor = str(valor).replace('.', '').replace(',', '')
    return valor[:tamanho].zfill(tamanho)

def fmt_data(data_obj):
    """Converte objeto data do Streamlit para AAAAMMDD"""
    return data_obj.strftime('%Y%m%d')

def gerar_conteudo_arquivo(dados):
    buffer = io.StringIO()
    
    # --- LINHA 0: HEADER ---
    agora = datetime.now()
    header = "0"
    header += agora.strftime("%d%m%Y")  # Data DDMMAAAA
    header += agora.strftime("%H%M%S")  # Hora HHMMSS
    header += fmt_txt("CONHECIMENTO", 20)
    header += "001"
    header += " " * 362                 # Filler
    buffer.write(header + "\n")

    # --- LINHA 1: DADOS ---
    linha = "1"
    linha += fmt_num(dados['cnpj'], 14)
    linha += fmt_txt(dados['bl'], 20)
    linha += fmt_data(dados['emissao'])
    linha += fmt_num(dados['tipo_conhec'], 2)
    linha += fmt_txt(dados['shipper'], 60)
    linha += fmt_txt(dados['navio'], 40)
    linha += fmt_txt(dados['viagem'], 10)
    
    # Tratamento do Peso (Float para String sem ponto)
    # Ex: 15000.50 -> "1500050"
    peso_str = f"{dados['peso']:.2f}" 
    linha += fmt_num(peso_str, 15)
    
    linha += fmt_txt(dados['origem'], 40)
    linha += fmt_txt(dados['destino'], 40)
    
    # Campos Financeiros
    linha += fmt_txt(dados['moeda'], 3)
    
    frete_str = f"{dados['valor_frete']:.2f}"
    linha += fmt_num(frete_str, 15)
    
    linha += fmt_txt(dados['cond_frete'], 1)
    
    # Preenchimento final de segurança
    linha += " " * 100
    
    buffer.write(linha)
    return buffer.getvalue()

# ==============================================================================
# 2. INTERFACE DO USUÁRIO (STREAMLIT)
# ==============================================================================
st.set_page_config(page_title="Gerador IN_Conhecimento", page_icon="🚢")

st.title("🚢 Gerador de Arquivo: Abertura de Processo")
st.markdown("Preencha os dados abaixo para gerar o arquivo **.TXT** padrão Softway/OSGT.")

with st.sidebar:
    st.header("Configurações Fixas")
    cnpj_filial = st.text_input("CNPJ Filial (Importador)", value="59104273000129")
    tipo_conhec = st.selectbox("Tipo Conhecimento", ["10", "20"], index=0, help="10=Marítimo, 20=Aéreo")

# Formulário Principal
with st.form("form_bl"):
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Dados do Documento")
        bl_number = st.text_input("Número do BL / Conhecimento", max_chars=20, placeholder="Ex: HLCUHAM...")
        data_emissao = st.date_input("Data de Emissão")
        shipper = st.text_input("Exportador (Shipper)", max_chars=60)
        
    with col2:
        st.subheader("Logística")
        navio = st.text_input("Nome do Navio", max_chars=40)
        viagem = st.text_input("Número da Viagem", max_chars=10)
        port_origem = st.text_input("Porto de Origem", max_chars=40)
        port_destino = st.text_input("Porto de Destino", max_chars=40, value="SANTOS")

    st.divider()
    
    col3, col4, col5 = st.columns(3)
    with col3:
        peso_bruto = st.number_input("Peso Bruto (Kg)", min_value=0.0, format="%.2f")
    with col4:
        moeda = st.selectbox("Moeda Frete", ["USD", "EUR", "BRL"])
    with col5:
        cond_frete = st.radio("Condição Frete", ["C", "P"], captions=["Collect", "Prepaid"])
        valor_frete = st.number_input("Valor Frete", min_value=0.0, format="%.2f")

    # Botão de Envio
    submitted = st.form_submit_button("🔨 Gerar Arquivo TXT")

# ==============================================================================
# 3. LÓGICA DE GERAÇÃO E DOWNLOAD
# ==============================================================================
if submitted:
    if not bl_number:
        st.error("O Número do BL é obrigatório!")
    else:
        # Dicionário de dados
        dados_input = {
            'cnpj': cnpj_filial,
            'bl': bl_number,
            'emissao': data_emissao,
            'tipo_conhec': tipo_conhec,
            'shipper': shipper,
            'navio': navio,
            'viagem': viagem,
            'peso': peso_bruto,
            'origem': port_origem,
            'destino': port_destino,
            'moeda': moeda,
            'valor_frete': valor_frete,
            'cond_frete': cond_frete
        }

        # Gera o texto
        txt_conteudo = gerar_conteudo_arquivo(dados_input)
        
        # Nome do arquivo
        nome_arq = f"CONHECIMENTO_{bl_number.strip()}.txt"

        st.success("Arquivo gerado com sucesso! Baixe abaixo:")
        
        # Botão de Download
        # encoding='latin-1' é CRUCIAL para o OSGT aceitar o arquivo
        st.download_button(
            label="⬇️ Baixar Arquivo TXT",
            data=txt_conteudo.encode('latin-1'),
            file_name=nome_arq,
            mime="text/plain"
        )
        
        # Preview para conferência
        with st.expander("Ver conteúdo do arquivo (Preview)"):
            st.code(txt_conteudo, language="text")
