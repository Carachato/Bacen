import xml.etree.ElementTree as ET
from datetime import date, timedelta

def criar_xml_demonstrativo_com_loop(dados):
    """
    Cria um objeto ElementTree XML com a estrutura de Demonstrativo,
    gerando um GrupoDemonstrativo para cada mês no período.
    
    Args:
        dados (dict): Um dicionário contendo os dados para preencher o XML.
    
    Returns:
        ET.Element: O elemento raiz do XML.
    """
    # 1. Cria o elemento raiz com o nome do nó principal
    demonstrativo = ET.Element("Demonstrativo")

    # 2. Adiciona os elementos de nível superior
    ET.SubElement(demonstrativo, "CodigoMensagem").text = dados["codigo_mensagem"]
    ET.SubElement(demonstrativo, "NumeroControleIF").text = dados["numero_controle_if"]
    ET.SubElement(demonstrativo, "ISPBIF").text = dados["ispb_if"]
    ET.SubElement(demonstrativo, "CodigoRCO").text = dados["codigo_rco"]
    
    # Adiciona as datas de início e fim do período
    data_inicio_str = dados["data_inicio"]
    data_fim_str = dados["data_fim"]
    ET.SubElement(demonstrativo, "DataInicioPeriodoCalculo").text = data_inicio_str
    ET.SubElement(demonstrativo, "DataFimPeriodoCalculo").text = data_fim_str

    # Converte as strings de data para objetos date para manipulação
    data_atual = date.fromisoformat(data_inicio_str)
    data_final = date.fromisoformat(data_fim_str)

    # 3. Loop para gerar um GrupoDemonstrativo para cada mês
    while data_atual <= data_final:
        # A data de referência é o último dia do mês atual
        # Para isso, avançamos para o próximo mês e voltamos um dia
        proximo_mes = date(data_atual.year + (data_atual.month // 12), (data_atual.month % 12) + 1, 1)
        data_referencia_str = (proximo_mes - timedelta(days=1)).isoformat()
        
        # Cria o grupo Demonstrativo
        grupo_demonstrativo = ET.SubElement(demonstrativo, "GrupoDemonstrativo")
        ET.SubElement(grupo_demonstrativo, "DataReferenciaDemonstrativo").text = data_referencia_str
        ET.SubElement(grupo_demonstrativo, "IndicadorInclusaoOuAlteracao").text = dados["indicador_acao"]

        # Adiciona o grupo de itens de incidência
        for item in dados["itens_incidencia"]:
            grupo_item = ET.SubElement(grupo_demonstrativo, "GrupoItemIncidencia")
            ET.SubElement(grupo_item, "CodigoItemBaseIncidencia").text = item["codigo_item"]
            ET.SubElement(grupo_item, "ValorItemDemonstrativo").text = str(item["valor"])
        
        # Avança para o próximo mês
        data_atual = proximo_mes

    # 4. Adiciona a data de movimento
    ET.SubElement(demonstrativo, "DataMovimento").text = dados["data_movimento"]

    return demonstrativo

def salvar_xml(elemento_raiz, nome_arquivo):
    """
    Salva o objeto ElementTree em um arquivo XML formatado.
    """
    arvore = ET.ElementTree(elemento_raiz)
    ET.indent(arvore, space="  ") # Adiciona indentação para melhor leitura
    arvore.write(nome_arquivo, encoding="utf-8", xml_declaration=True)
    
    print(f"Arquivo XML '{nome_arquivo}' criado com sucesso!")

# --- Dados de exemplo para o XML ---
# O range de datas agora é o período que o loop irá percorrer
dados_exemplo = {
    "codigo_mensagem": "MSN001",
    "numero_controle_if": "1234567890",
    "ispb_if": "12345678",
    "codigo_rco": "RCO999",
    "data_inicio": "2024-11-01",  # Início do período
    "data_fim": "2025-01-31",      # Fim do período
    "indicador_acao": "I",
    "itens_incidencia": [
        {"codigo_item": "ITM001", "valor": 1000.50},
        {"codigo_item": "ITM002", "valor": 250.75},
    ],
    "data_movimento": "2025-02-05"
}

# --- Execução do programa ---
# 1. Cria o objeto XML com o loop para o período
xml_criado = criar_xml_demonstrativo_com_loop(dados_exemplo)

# 2. Salva o objeto em um arquivo chamado "demonstrativo.xml"
salvar_xml(xml_criado, "demonstrativo.xml")