#%% Raspagem de dados
# print("Iniciando raspagem de dados...")
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
from datetime import datetime
import pytz
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


# Define o fuso horário correto (exemplo: São Paulo)
fuso_horario = pytz.timezone("America/Sao_Paulo")

# Configuração
EMAIL_REMETENTE = "<EMAIL REMETENTE"
EMAIL_SENHA = "SENHA CRIADA PARA APPS NO GMAIL" 
EMAIL_DESTINO = "EMAIL DESTINO"

#%%
def enviar_email( mensagem):
    # Criar mensagem
    msg = MIMEMultipart()
    msg['From'] = EMAIL_REMETENTE
    msg['To'] = EMAIL_DESTINO
    msg['Subject'] = "Leilao da Kombi"
    mensagem = mensagem
    msg.attach(MIMEText(mensagem, 'plain'))

    try:
        # Conectar ao servidor SMTP do Gmail
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()  # Segurança
        server.login(EMAIL_REMETENTE, EMAIL_SENHA)
        
        # Enviar e-mail
        server.send_message(msg)
        server.quit()

        print("E-mail enviado com sucesso!")

    except Exception as e:
        print(f"Erro ao enviar e-mail: {e}")

#%%
# Configurar o Selenium para rodar sem abrir uma janela do navegador (modo headless)
# print("Configurando o Selenium...")
chrome_options = Options()
chrome_options.add_argument("--headless")  # Executa o Chrome sem interface gráfica
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")

# Inicializar o WebDriver
# print("Inicializando o WebDriver...")
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)

# URL da página que contém a tabela
url = 'https://www.maxterleiloes.com.br/pregao/67b4e93c0840af003e495773/67b61a18279d1a9d1062c019'

# Acessar a página
# print(f"Acessando a página {url}...")
driver.get(url)

# Aguardar o carregamento do conteúdo dinâmico
# print("Aguardando carregamento da página...")
time.sleep(5)  # Ajuste conforme necessário


# %%

# Encontrar as linhas da tabela dentro do <app-lances>
# print("Extraindo dados...")
rows = driver.find_elements(By.CSS_SELECTOR, "app-lances table tbody tr")

# Extrair os dados das colunas
data_list = []
for row in rows:
    columns = row.find_elements(By.TAG_NAME, "td")
    if len(columns) >= 4:
        data = {
            "Data": columns[1].text.strip(),
            "Valor": columns[2].text.strip(),
            "Licitante": columns[3].text.strip(),
        }
        data_list.append(data)

tamanho = len(data_list)
print("DADO:",  len(data_list))

driver.quit()

agora = datetime.now(fuso_horario)


data_formatada = agora.strftime("%d, %B - %H:%M")

mensagem = f"{data_list[tamanho-1].get('Data')} - {data_list[tamanho-1].get('Valor')} - {data_list[tamanho-1].get('Licitante')}"
print(mensagem)

for entry in data_list:
    print(f'{data_formatada} || Data: {entry["Data"]}, Valor: {entry["Valor"]}, Licitante: {entry["Licitante"]}')

# if tamanho == 1:
#     print(f"{data_formatada} - Nenhum novo lance encontrado.")
#     # enviar_email(mensagem)
# else:
#     enviar_email(mensagem)

# %% Comando para rodar o script a cada 30 minutos  
#  while true; do
#   gtimeout 30m python script.py;
#   sleep 1800s;                                             
# done;