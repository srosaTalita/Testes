from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import date, timedelta
import time

driver = webdriver.Chrome()

URL_SITE = "https://www.booking.com/"
TEMPO_LIMITE = 5

def configurar_ambiente():
    driver.get(URL_SITE)
    driver.maximize_window()
    try:
        botao_fechar_popup = WebDriverWait(driver, TEMPO_LIMITE).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'button[aria-label="Ignorar notificação"]'))
        )
        botao_fechar_popup.click()
    except Exception:
        pass

def executar_teste(funcao_teste, nome_teste):
    print(f"\n=======================================================")
    print(f"EXECUTANDO: {nome_teste}")
    print(f"=======================================================")
    try:
        global driver
        configurar_ambiente()
        funcao_teste()
        print(f"STATUS: ✅ SUCESSO - {nome_teste} funcionou como esperado.")
    except Exception as erro:
        print(f"STATUS: ❌ FALHA - {nome_teste} falhou.")
        print(f"ERRO: {erro}")
    finally:
        try:
            driver.quit()
        except:
            pass
        driver = webdriver.Chrome()


# TESTE 1: Pesquisa de Acomodação com Destino Válido e Datas
def teste_1_pesquisa_valida():
    destino = "Rio de Janeiro"
    data_checkin = date.today() + timedelta(days=7)
    data_checkout = data_checkin + timedelta(days=2)

    campo_destino = WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.presence_of_element_located((By.NAME, 'ss'))
    )
    campo_destino.send_keys(destino)
    time.sleep(1)
    campo_destino.send_keys(Keys.ENTER)

    string_checkin = data_checkin.strftime("%Y-%m-%d")
    string_checkout = data_checkout.strftime("%Y-%m-%d")

    try:
        elemento_checkin = WebDriverWait(driver, TEMPO_LIMITE).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, f'span[data-date="{string_checkin}"]'))
        )
        elemento_checkin.click()

        elemento_checkout = WebDriverWait(driver, TEMPO_LIMITE).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, f'span[data-date="{string_checkout}"]'))
        )
        elemento_checkout.click()

    except Exception:
        raise

    botao_busca = driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
    botao_busca.click()

    WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, 'div[data-testid="property-card"]'))
    )
    print("Sucesso! A página de resultados foi carregada.")

# TESTE 2: Pesquisa com apenas 1 hóspede
def teste_2_busca_um_hospede():
    destino = "Rio de Janeiro"
    campo_destino = WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.presence_of_element_located((By.NAME, 'ss'))
    )
    campo_destino.send_keys(destino)
    time.sleep(1)
    campo_destino.send_keys(Keys.ENTER)


    seletor_hospedes = WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.element_to_be_clickable((By.XPATH, '/html/body/div[4]/div/div/div/div[1]/div/form/div/div[3]/div/button'))
    )
    seletor_hospedes.click()


    botao_menos_adultos = WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.element_to_be_clickable((By.XPATH, '/html/body/div[4]/div/div/div/div[1]/div/form/div/div[3]/div/div/div/div/div[1]/div[2]/button[1]'))
    )
    botao_menos_adultos.click()
    print("Número de adultos ajustado para 1.")

    
    botao_busca = driver.find_element(By.XPATH, '/html/body/div[4]/div/div/div/div[1]/div/form/div/div[4]/button/span')
    botao_busca.click()
    print("Busca iniciada para 1 hóspede.")
        
        
    WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.url_contains("searchresults")
    )
    
    url_apos_busca = driver.current_url
    
    assert "group_adults=1" in url_apos_busca, \
        f"FALHA! O parâmetro de 1 adulto não está presente no URL. URL: {url_apos_busca}"
        
    print("Sucesso! A busca foi realizada e o parâmetro 'group_adults=1' foi confirmado no URL.")


# TESTE 3: Filtragem de Resultados Após a Pesquisa
def teste_3_aplicar_filtro():
    teste_1_pesquisa_valida()

    contador_inicial_elemento = WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, 'h1[aria-live="assertive"]'))
    )
    contador_inicial_texto = contador_inicial_elemento.text
    print(f"Contador inicial: {contador_inicial_texto}")

    filtro_5_estrelas = WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.presence_of_element_located((By.XPATH, "//div[contains(text(), '5 estrelas')]"))
    )
    filtro_5_estrelas.click()

    time.sleep(3)
    WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.presence_of_element_located((By.XPATH, '/html/body/div[4]/div/div/div/div[2]/div[3]/div[2]/div[2]/div[1]/div/div[2]/button/span/span[1]/span/span'))
    )

    contador_final_elemento = WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, 'h1[aria-live="assertive"]'))
    )
    contador_final_texto = contador_final_elemento.text
    print(f"Contador final: {contador_final_texto}")

    assert contador_inicial_texto != contador_final_texto, \
           "A contagem de resultados não mudou após a aplicação do filtro."
    print("Sucesso! O filtro foi aplicado e a lista de resultados foi atualizada.")


# TESTE 4: Navegação para a Página de Informações e Preços da propriedade
def teste_4_navegar_para_detalhes():
    teste_1_pesquisa_valida()

    try:
        botao_fechar_popup = WebDriverWait(driver, TEMPO_LIMITE).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'button[aria-label="Ignorar notificação"]'))
        )
        botao_fechar_popup.click()
    except Exception:
        pass

    primeira_propriedade = WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.presence_of_element_located((By.XPATH, '//html/body/div[4]/div/div/div/div[2]/div[3]/div[2]/div[2]/div[3]/div[1]/div[1]/div[2]/div/div[1]/div[1]/div/div[1]/div/h3/a/div[1]'))
    )
    nome_propriedade = primeira_propriedade.text
    print(f"Clicando na propriedade: {nome_propriedade}")

    primeira_propriedade.click()

    driver.switch_to.window(driver.window_handles[-1])

    titulo_pagina = WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.presence_of_element_located((By.XPATH, '/html/body/div[4]/div/div[5]/main/div[1]/div[1]/div[1]/div[2]/div[4]/div[2]/div/div/h2'))
    )

    assert nome_propriedade in titulo_pagina.text, \
           f"O título da página de detalhes ({titulo_pagina.text}) não corresponde ao nome da propriedade clicada ({nome_propriedade})."

    print("Sucesso! Navegação para a página de detalhes da propriedade funcionou.")


# TESTE 5: Tentativa de Pesquisa sem Preencher o Destino
def teste_5_pesquisa_sem_destino():
    

    data_checkin = date.today() + timedelta(days=10)
    data_checkout = data_checkin + timedelta(days=2)
    string_checkin = data_checkin.strftime("%Y-%m-%d")
    string_checkout = data_checkout.strftime("%Y-%m-%d")

    data = WebDriverWait(driver, TEMPO_LIMITE).until(
           EC.presence_of_element_located((By.XPATH, '/html/body/div[3]/div[2]/div/form/div/div[2]/div/button'))
        )
    data.click()

    try:
        elemento_checkin = WebDriverWait(driver, TEMPO_LIMITE).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, f'span[data-date="{string_checkin}"]'))
        )
        elemento_checkin.click()

        elemento_checkout = WebDriverWait(driver, TEMPO_LIMITE).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, f'span[data-date="{string_checkout}"]'))
        )
        elemento_checkout.click()

    except Exception:
        raise

    botao_busca = WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.presence_of_element_located((By.XPATH, '/html/body/div[3]/div[2]/div/form/div/div[4]/button/span'))
    )
    botao_busca.click()

    mensagem_alerta = WebDriverWait(driver, TEMPO_LIMITE).until(
        EC.presence_of_element_located((By.XPATH, "//div[contains(text(), 'Por favor, insira um destino para começar a pesquisar.')]"))
    )

    assert "Por favor, insira um destino para começar a pesquisar." in mensagem_alerta.text, \
           f"Esperado: alerta de destino obrigatório, Recebido: {mensagem_alerta.text}"

    print("Sucesso! Alerta de campo de destino obrigatório exibido.")


testes_a_executar = [
    (teste_1_pesquisa_valida, "Teste 1: Pesquisa Válida de Acomodação"),
    (teste_2_busca_um_hospede, "Teste 2: Pesquisa com 1 Hóspede"),
    (teste_3_aplicar_filtro, "Teste 3: Aplicação de Filtro de Resultados"),
    (teste_4_navegar_para_detalhes, "Teste 4: Navegação para Detalhes da Propriedade"),
    (teste_5_pesquisa_sem_destino, "Teste 5: Pesquisa sem Destino Preenchido"),
]

for funcao_teste, nome_teste in testes_a_executar:
    executar_teste(funcao_teste, nome_teste)

try:
    driver.quit()
except:
    pass