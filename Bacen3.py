import xml.etree.ElementTree as ET
from datetime import date, timedelta
import holidays

def criar_xml_demonstrativo_dias_uteis(dados):
    """
    Cria um objeto ElementTree XML com a estrutura de Demonstrativo,
    gerando um GrupoDemonstrativo para cada dia útil no período.
    
    Args:
        dados (dict): Um dicionário contendo os dados para preencher o XML.
    
    Returns:
        ET.Element: O elemento raiz do XML.
    """
    # 1. Cria o elemento raiz
    demonstrativo = ET.Element("Demonstrativo")

    # 2. Adiciona os elementos de nível superior
    ET.SubElement(demonstrativo, "CodigoMensagem").text = dados["codigo_mensagem"]
    ET.SubElement(demonstrativo, "NumeroControleIF").text = dados["numero_controle_if"]
    ET.SubElement(demonstrativo, "ISPBIF").text = dados["ispb_if"]
    ET.SubElement(demonstrativo, "CodigoRCO").text = dados["codigo_rco"]
    
    # 3. Define o período e as listas de feriados
    data_inicio_str = dados["data_inicio"]
    data_fim_str = dados["data_fim"]
    ET.SubElement(demonstrativo, "DataInicioPeriodoCalculo").text = data_inicio_str
    ET.SubElement(demonstrativo, "DataFimPeriodoCalculo").text = data_fim_str

    data_atual = date.fromisoformat(data_inicio_str)
    data_final = date.fromisoformat(data_fim_str)
    
    # Cria os objetos de feriados para o Brasil e São Paulo
    feriados_br = holidays.CountryHoliday("BR")
    feriados_sp = holidays.CountryHoliday("BR", state="SP")

    # 4. Loop para gerar um GrupoDemonstrativo para cada dia útil
    while data_atual <= data_final:
        # Verifica se o dia é um dia útil (não é fim de semana)
        if data_atual.weekday() < 5:  # Segunda (0) a Sexta (4)
            # Verifica se o dia não é feriado
            # A data precisa não estar nem na lista de feriados nacionais nem na de SP
            if data_atual not in feriados_br and data_atual not in feriados_sp:
                # O dia é útil, então cria o grupo demonstrativo
                
                # A data de referência é a data do dia atual
                data_referencia_str = data_atual.isoformat()
                
                grupo_demonstrativo = ET.SubElement(demonstrativo, "GrupoDemonstrativo")
                ET.SubElement(grupo_demonstrativo, "DataReferenciaDemonstrativo").text = data_referencia_str
                ET.SubElement(grupo_demonstrativo, "IndicadorInclusaoOuAlteracao").text = dados["indicador_acao"]

                # Adiciona o grupo de itens de incidência
                for item in dados["itens_incidencia"]:
                    grupo_item = ET.SubElement(grupo_demonstrativo, "GrupoItemIncidencia")
                    ET.SubElement(grupo_item, "CodigoItemBaseIncidencia").text = item["codigo_item"]
                    ET.SubElement(grupo_item, "ValorItemDemonstrativo").text = str(item["valor"])
        
        # Avança para o próximo dia
        data_atual += timedelta(days=1)

    # 5. Adiciona a data de movimento
    ET.SubElement(demonstrativo, "DataMovimento").text = dados["data_movimento"]

    return demonstrativo

def salvar_xml(elemento_raiz, nome_arquivo):
    """
    Salva o objeto ElementTree em um arquivo XML formatado.
    """
    arvore = ET.ElementTree(elemento_raiz)
    ET.indent(arvore, space="  ")
    arvore.write(nome_arquivo, encoding="utf-8", xml_declaration=True)
    
    print(f"Arquivo XML '{nome_arquivo}' criado com sucesso!")

# --- Dados de exemplo para o XML ---
dados_exemplo = {
    "codigo_mensagem": "MSN001",
    "numero_controle_if": "1234567890",
    "ispb_if": "12345678",
    "codigo_rco": "RCO999",
    "data_inicio": "2025-01-20",
    "data_fim": "2025-01-30",
    "indicador_acao": "I",
    "itens_incidencia": [
        {"codigo_item": "ITM001", "valor": 1000.50},
        {"codigo_item": "ITM002", "valor": 250.75},
    ],
    "data_movimento": "2025-02-05"
}

# --- Execução do programa ---
xml_criado = criar_xml_demonstrativo_dias_uteis(dados_exemplo)
salvar_xml(xml_criado, "demonstrativo_dias_uteis.xml")