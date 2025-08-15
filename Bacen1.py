import xml.etree.ElementTree as ET

def criar_xml_demonstrativo(dados):
    """
    Cria um objeto ElementTree XML com a estrutura de Demonstrativo.
    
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
    ET.SubElement(demonstrativo, "DataInicioPeriodoCalculo").text = dados["data_inicio"]
    ET.SubElement(demonstrativo, "DataFimPeriodoCalculo").text = dados["data_fim"]

    # 3. Adiciona o grupo "Demonstrativo" (pode ser [1..n])
    # Neste exemplo, criaremos apenas um grupo para simplificar.
    grupo_demonstrativo = ET.SubElement(demonstrativo, "GrupoDemonstrativo")
    ET.SubElement(grupo_demonstrativo, "DataReferenciaDemonstrativo").text = dados["data_referencia"]
    ET.SubElement(grupo_demonstrativo, "IndicadorInclusaoOuAlteracao").text = dados["indicador_acao"]

    # 4. Adiciona o grupo "ItemIncidencia" (pode ser [1..n])
    # Percorremos a lista de itens para criar múltiplos nós.
    for item in dados["itens_incidencia"]:
        grupo_item = ET.SubElement(grupo_demonstrativo, "GrupoItemIncidencia")
        ET.SubElement(grupo_item, "CodigoItemBaseIncidencia").text = item["codigo_item"]
        ET.SubElement(grupo_item, "ValorItemDemonstrativo").text = str(item["valor"])

    # 5. Adiciona a data de movimento
    ET.SubElement(demonstrativo, "DataMovimento").text = dados["data_movimento"]

    return demonstrativo

def salvar_xml(elemento_raiz, nome_arquivo):
    """
    Salva o objeto ElementTree em um arquivo XML formatado.
    
    Args:
        elemento_raiz (ET.Element): O elemento raiz do XML.
        nome_arquivo (str): O nome do arquivo para salvar.
    """
    # Cria uma árvore ElementTree a partir do elemento raiz
    arvore = ET.ElementTree(elemento_raiz)
    
    # Salva o arquivo XML com indentação para facilitar a leitura
    arvore.write(nome_arquivo, encoding="utf-8", xml_declaration=True)
    
    print(f"Arquivo XML '{nome_arquivo}' criado com sucesso!")

# --- Dados de exemplo para o XML ---
dados_exemplo = {
    "codigo_mensagem": "MSN001",
    "numero_controle_if": "1234567890",
    "ispb_if": "12345678",
    "codigo_rco": "RCO999",
    "data_inicio": "2025-01-01",
    "data_fim": "2025-01-31",
    "data_referencia": "2025-01-31",
    "indicador_acao": "I", # "I" para Inclusão, "A" para Alteração
    "itens_incidencia": [
        {"codigo_item": "ITM001", "valor": 1000.50},
        {"codigo_item": "ITM002", "valor": 250.75},
        {"codigo_item": "ITM003", "valor": 50.00}
    ],
    "data_movimento": "2025-02-05"
}

# --- Execução do programa ---
# 1. Cria o objeto XML com os dados de exemplo
xml_criado = criar_xml_demonstrativo(dados_exemplo)
print(xml_criado)

# 2. Salva o objeto em um arquivo chamado "demonstrativo.xml"
salvar_xml(xml_criado, "demonstrativo.xml")