import xml.etree.ElementTree as ET
from datetime import date, timedelta
import holidays

def get_semana_anterior_seg_a_sex(data_referencia):
    """
    Calcula o intervalo de datas (segunda a sexta) da semana anterior
    com base em uma data de referência.
    """
    dia_da_semana = data_referencia.weekday() # 0 = segunda, 6 = domingo
    
    dias_para_domingo_anterior = dia_da_semana + 1
    domingo_semana_anterior = data_referencia - timedelta(days=dias_para_domingo_anterior)
    
    segunda_semana_anterior = domingo_semana_anterior - timedelta(days=6)
    sexta_semana_anterior = domingo_semana_anterior - timedelta(days=2)
    
    return segunda_semana_anterior, sexta_semana_anterior

def criar_xml_semana_util(dados):
    """
    Cria um objeto ElementTree XML com a estrutura de Demonstrativo
    para os dias úteis da semana anterior (segunda a sexta).
    """
    demonstrativo = ET.Element("Demonstrativo")

    ET.SubElement(demonstrativo, "CodigoMensagem").text = dados["codigo_mensagem"]
    ET.SubElement(demonstrativo, "NumeroControleIF").text = dados["numero_controle_if"]
    ET.SubElement(demonstrativo, "ISPBIF").text = dados["ispb_if"]
    ET.SubElement(demonstrativo, "CodigoRCO").text = dados["codigo_rco"]
    
    data_referencia = date.fromisoformat(dados["data_referencia"])
    data_inicio_periodo, data_fim_periodo = get_semana_anterior_seg_a_sex(data_referencia)
    
    ET.SubElement(demonstrativo, "DataInicioPeriodoCalculo").text = data_inicio_periodo.isoformat()
    ET.SubElement(demonstrativo, "DataFimPeriodoCalculo").text = data_fim_periodo.isoformat()

    feriados_br = holidays.CountryHoliday("BR")
    feriados_sp = holidays.CountryHoliday("BR", state="SP")

    data_atual = data_inicio_periodo
    while data_atual <= data_fim_periodo:
        if data_atual not in feriados_br and data_atual not in feriados_sp:
            data_referencia_diaria = data_atual.isoformat()
            
            grupo_demonstrativo = ET.SubElement(demonstrativo, "GrupoDemonstrativo")
            ET.SubElement(grupo_demonstrativo, "DataReferenciaDemonstrativo").text = data_referencia_diaria
            ET.SubElement(grupo_demonstrativo, "IndicadorInclusaoOuAlteracao").text = dados["indicador_acao"]

            for item in dados["itens_incidencia"]:
                grupo_item = ET.SubElement(grupo_demonstrativo, "GrupoItemIncidencia")
                ET.SubElement(grupo_item, "CodigoItemBaseIncidencia").text = item["codigo_item"]
                ET.SubElement(grupo_item, "ValorItemDemonstrativo").text = str(item["valor"])
        
        data_atual += timedelta(days=1)

    ET.SubElement(demonstrativo, "DataMovimento").text = dados["data_movimento"]

    return demonstrativo

def gerar_dados_parametrizados(codigo_mensagem, numero_controle, ispb, codigo_rco, 
                               data_referencia, indicador_acao, data_movimento, 
                               quantidade_itens):
    """
    Monta o dicionário de dados de forma parametrizada.
    """
    itens = []
    for i in range(1, quantidade_itens + 1):
        itens.append({
            "codigo_item": f"ITM{i:03d}",
            "valor": 1000.00 / i
        })

    dados = {
        "codigo_mensagem": codigo_mensagem,
        "numero_controle_if": numero_controle,
        "ispb_if": ispb,
        "codigo_rco": codigo_rco,
        "data_referencia": data_referencia,
        "indicador_acao": indicador_acao,
        "itens_incidencia": itens,
        "data_movimento": data_movimento
    }
    return dados

# --- Nova função para converter o XML em uma string ---
def converter_xml_para_string(elemento_raiz):
    """
    Converte um objeto ElementTree XML em uma string formatada.
    
    Args:
        elemento_raiz (ET.Element): O elemento raiz do XML.
        
    Returns:
        str: A string XML completa.
    """
    # Adiciona indentação para melhor leitura
    ET.indent(elemento_raiz, space="  ")
    
    # Converte o objeto XML para bytes e depois para string
    # usando a codificação utf-8 e com a declaração XML
    xml_string_bytes = ET.tostring(elemento_raiz, encoding="utf-8", xml_declaration=True)
    xml_string = xml_string_bytes.decode("utf-8")
    
    return xml_string

# --- Execução do programa ---
# 1. Define os parâmetros para a geração do XML
CODIGO_MENSAGEM = "MSN003"
NUMERO_CONTROLE = "9876543210"
ISPB = "87654321"
CODIGO_RCO = "RCO123"
DATA_REFERENCIA = "2025-08-14"
INDICADOR_ACAO = "I"
DATA_MOVIMENTO = "2025-08-14"
QUANTIDADE_ITENS = 2

# 2. Gera o dicionário de dados de forma parametrizada
dados_parametrizados = gerar_dados_parametrizados(
    CODIGO_MENSAGEM, 
    NUMERO_CONTROLE, 
    ISPB, 
    CODIGO_RCO, 
    DATA_REFERENCIA, 
    INDICADOR_ACAO, 
    DATA_MOVIMENTO, 
    QUANTIDADE_ITENS
)

# 3. Cria o objeto XML
xml_criado = criar_xml_semana_util(dados_parametrizados)

# 4. Converte o objeto XML em uma string e a armazena em uma variável
xml_resultante = converter_xml_para_string(xml_criado)

# 5. Exibe a string (ou a envia para o Data Mesh)
print("--- XML Gerado como String ---")
print(xml_resultante)
print("--- Fim da String XML ---")
print(f"\nO XML foi armazenado na variável 'xml_resultante' com um total de {len(xml_resultante)} caracteres.")