import xml.etree.ElementTree as ET
from datetime import date, timedelta
import holidays

def get_semana_anterior_seg_a_sex(data_referencia):
    """
    Calcula o intervalo de datas (segunda a sexta) da semana anterior
    com base em uma data de referência.
    """
    dia_da_semana = data_referencia.weekday() # 0 = segunda, 6 = domingo
    
    # Encontra o último dia da semana anterior (domingo)
    # A lógica aqui é simples: se a data de referência é hoje,
    # precisamos voltar a quantidade de dias da semana atual + 1 para chegar no domingo anterior.
    dias_para_domingo_anterior = dia_da_semana + 1
    domingo_semana_anterior = data_referencia - timedelta(days=dias_para_domingo_anterior)
    
    # A partir do domingo, calculamos a segunda-feira e a sexta-feira da semana anterior.
    segunda_semana_anterior = domingo_semana_anterior - timedelta(days=6)
    sexta_semana_anterior = domingo_semana_anterior - timedelta(days=2)
    
    return segunda_semana_anterior, sexta_semana_anterior

def criar_xml_semana_util(dados):
    """
    Cria um objeto ElementTree XML com a estrutura de Demonstrativo
    para os dias úteis da semana anterior (segunda a sexta).
    """
    # 1. Cria o elemento raiz
    demonstrativo = ET.Element("Demonstrativo")

    # 2. Adiciona os elementos de nível superior
    ET.SubElement(demonstrativo, "CodigoMensagem").text = dados["codigo_mensagem"]
    ET.SubElement(demonstrativo, "NumeroControleIF").text = dados["numero_controle_if"]
    ET.SubElement(demonstrativo, "ISPBIF").text = dados["ispb_if"]
    ET.SubElement(demonstrativo, "CodigoRCO").text = dados["codigo_rco"]
    
    # 3. Define o período de referência (semana anterior)
    data_referencia = date.fromisoformat(dados["data_referencia"])
    data_inicio_periodo, data_fim_periodo = get_semana_anterior_seg_a_sex(data_referencia)
    
    ET.SubElement(demonstrativo, "DataInicioPeriodoCalculo").text = data_inicio_periodo.isoformat()
    ET.SubElement(demonstrativo, "DataFimPeriodoCalculo").text = data_fim_periodo.isoformat()

    # Cria os objetos de feriados para o Brasil e São Paulo
    feriados_br = holidays.CountryHoliday("BR")
    feriados_sp = holidays.CountryHoliday("BR", state="SP")

    # 4. Loop para gerar um GrupoDemonstrativo para cada dia útil da semana
    data_atual = data_inicio_periodo
    while data_atual <= data_fim_periodo:
        # Verifica se o dia não é feriado
        if data_atual not in feriados_br and data_atual not in feriados_sp:
            # O dia é útil (já sabemos que é de segunda a sexta pelo loop), então cria o grupo
            data_referencia_diaria = data_atual.isoformat()
            
            grupo_demonstrativo = ET.SubElement(demonstrativo, "GrupoDemonstrativo")
            ET.SubElement(grupo_demonstrativo, "DataReferenciaDemonstrativo").text = data_referencia_diaria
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
# Se a data de referência for 14/08/2025 (quinta-feira),
# o relatório será da semana de 04/08/2025 a 08/08/2025.
dados_exemplo = {
    "codigo_mensagem": "MSN001",
    "numero_controle_if": "1234567890",
    "ispb_if": "12345678",
    "codigo_rco": "RCO999",
    "data_referencia": "2025-08-14",
    "indicador_acao": "I",
    "itens_incidencia": [
        {"codigo_item": "ITM001", "valor": 1000.50},
        {"codigo_item": "ITM002", "valor": 250.75},
    ],
    "data_movimento": "2025-08-14"
}

# --- Execução do programa ---
xml_criado = criar_xml_semana_util(dados_exemplo)
salvar_xml(xml_criado, "demonstrativo_semanal_seg_a_sex.xml")