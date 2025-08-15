import xml.etree.ElementTree as ET
from datetime import date, timedelta
import holidays
from typing import Dict, List, Any

# ====================================================================
# FUNÇÕES DE LÓGICA DE NEGÓCIO E AUXILIARES
# ====================================================================

def get_semana_anterior_seg_a_sex(data_referencia: date) -> tuple[date, date]:
    """
    Calcula o intervalo de datas (segunda a sexta) da semana anterior
    com base em uma data de referência.
    """
    dia_da_semana = data_referencia.weekday()
    
    dias_para_domingo_anterior = dia_da_semana + 1
    domingo_semana_anterior = data_referencia - timedelta(days=dias_para_domingo_anterior)
    
    segunda_semana_anterior = domingo_semana_anterior - timedelta(days=6)
    sexta_semana_anterior = domingo_semana_anterior - timedelta(days=2)
    
    return segunda_semana_anterior, sexta_semana_anterior

def gerar_dados_parametrizados(codigo_mensagem: str, numero_controle: str, ispb: str, 
                               codigo_rco: str, data_referencia: str, indicador_acao: str, 
                               data_movimento: str, quantidade_itens: int) -> Dict[str, Any]:
    """
    Monta o dicionário de dados de forma parametrizada.
    """
    itens = []
    for i in range(1, quantidade_itens + 1):
        itens.append({
            "codigo_item": f"ITM{i:03d}",
            "valor": 1000.00 + (i * 10.5)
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

def criar_xml_semana_util(dados: Dict[str, Any]) -> ET.Element:
    """
    Cria um objeto ElementTree XML com a estrutura de Demonstrativo
    para os dias úteis da semana anterior.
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

# ====================================================================
# FUNÇÕES DE SAÍDA (Onde o resultado final será entregue)
# ====================================================================

def converter_xml_para_string(elemento_raiz: ET.Element) -> str:
    """
    Converte um objeto ElementTree XML em uma string formatada.
    """
    ET.indent(elemento_raiz, space="  ")
    xml_string_bytes = ET.tostring(elemento_raiz, encoding="utf-8", xml_declaration=True)
    return xml_string_bytes.decode("utf-8")

def salvar_xml_em_arquivo(elemento_raiz: ET.Element, nome_arquivo: str):
    """
    Salva o objeto ElementTree em um arquivo XML formatado.
    """
    arvore = ET.ElementTree(elemento_raiz)
    ET.indent(arvore, space="  ")
    arvore.write(nome_arquivo, encoding="utf-8", xml_declaration=True)
    print(f"Arquivo XML '{nome_arquivo}' criado com sucesso!")

# ====================================================================
# FUNÇÃO PRINCIPAL
# ====================================================================

def main(codigo_mensagem: str, numero_controle: str, ispb: str, 
         codigo_rco: str, data_referencia: str, indicador_acao: str, 
         data_movimento: str, quantidade_itens: int, salvar_em_arquivo: bool = True):
    """
    Função principal que orquestra a geração do XML.
    
    Args:
        codigo_mensagem (str): Código da mensagem.
        ...
        quantidade_itens (int): Número de itens a serem gerados.
        salvar_em_arquivo (bool): Se True, salva em arquivo. Caso contrário, retorna a string.
    """
    # 1. Preparação dos dados
    dados = gerar_dados_parametrizados(
        codigo_mensagem, numero_controle, ispb, codigo_rco, 
        data_referencia, indicador_acao, data_movimento, quantidade_itens
    )

    # 2. Geração do objeto XML
    xml_object = criar_xml_semana_util(dados)
    
    # 3. Entrega do resultado
    if salvar_em_arquivo:
        nome_arquivo = f"demonstrativo_{data_referencia}.xml"
        salvar_xml_em_arquivo(xml_object, nome_arquivo)
    else:
        xml_string = converter_xml_para_string(xml_object)
        print("--- XML Gerado como String ---")
        print(xml_string)
        return xml_string

# ====================================================================
# EXECUÇÃO DO PROGRAMA
# ====================================================================

if __name__ == "__main__":
    # Exemplo de uso para salvar o XML em um arquivo
    print("Gerando XML e salvando em um arquivo...")
    main(
        codigo_mensagem="MSN004",
        numero_controle="11122233344",
        ispb="12345678",
        codigo_rco="RCO555",
        data_referencia="2025-08-14",
        indicador_acao="I",
        data_movimento="2025-08-14",
        quantidade_itens=2,
        salvar_em_arquivo=True
    )

    print("\n" + "="*50 + "\n")

    # Exemplo de uso para retornar o XML como uma string (para um Data Mesh)
    print("Gerando XML e armazenando em uma variável (não salva arquivo)...")
    xml_para_datamesh = main(
        codigo_mensagem="MSN005",
        numero_controle="99988877766",
        ispb="87654321",
        codigo_rco="RCO666",
        data_referencia="2025-08-21",
        indicador_acao="I",
        data_movimento="2025-08-21",
        quantidade_itens=5,
        salvar_em_arquivo=False
    )

    if xml_para_datamesh:
        print(f"\nO XML foi armazenado na variável 'xml_para_datamesh' com um total de {len(xml_para_datamesh)} caracteres.")