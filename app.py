# Importação de bibliotecas

import cv2  # Importa a biblioteca OpenCV, usada para processamento de imagem e vídeo. A OpenCV (Open Source Computer Vision Library) é uma biblioteca utilizada para processamento de imagens e visão computacional. Possui as funções de Leitura e escrita de imagens e vídeos; Manipulação de imagens (redimensionamento, rotação, filtros); Detecção de objetos, rostos, bordas, etc; Trabalhos com câmeras em tempo real.

import numpy as np # Importa a biblioteca NumPy, fundamental para operações numéricas, especialmente com arrays. Ela oferece suporte para   Arrays multidimensionais (como matrizes e vetores); Operações matemáticas e estatísticas eficientes; Funções de álgebra linear, transformadas de Fourier, geração de números aleatórios, etc. Essa biblioteca é frequentemente usada junto com OpenCV (cv2) para manipular imagens como arrays numéricos.

import paho.mqtt.client as mqtt # Biblioteca utilizada para implementar clientes MQTT(Message Queuing Telemetry Transport) em Python. MQTT (Message Queuing Telemetry Transport) é um protocolo de mensagens, ideal para comunicação entre dispositivos em redes instáveis ou com largura de banda limitada, usado em IoT (Internet das Coisas).

from flask import Flask, render_template, Response, request # Flask: Classe principal que representa a aplicação web. Com ela, você pode criar rotas, configurar o servidor, lidar com requisições HTTP, etc. render_templete: Função que permite renderizar arquivos HTML usando o mecanismo de templates Jinja2. Exemplo: render_template('index.html') retorna o conteúdo do arquivo index.html com variáveis dinâmicas se necessário. Response: Classe que representa uma resposta HTTP personalizada. Permite controlar o conteúdo, tipo MIME, cabeçalhos, status da resposta, etc. Exemplo: Response("Olá mundo", mimetype='text/plain') envia uma resposta de texto puro. request: é um objeto fornecido pelo Flask que contém todos os dados enviados pelo navegador ou outro cliente HTTP. Permite acessar: Dados de formulários; Parâmetros da URL (query string); Dados JSON enviados; Headers da requisição; Arquivos enviados; 

import threading # Importa a biblioteca threading para lidar com concorrência (múltiplas tarefas ao mesmo tempo). Isso é útil quando você quer que partes do seu código rodem em paralelo, como: Captura de vídeo enquanto envia dados via MQTT; Servidor Flask rodando enquanto escuta sensores; - Processamento de imagem em tempo real sem travar a interface.

import time # Importa a biblioteca time para funções relacionadas a tempo, como pausas e contagem de tempo. Por exemplo: Medir intervalos de tempo; Pausar a execução do programa; Trabalhar com timestamps e horários.

import mysql.connector # Importa a biblioteca para conectar aplicações Python a servidores MySQL.

from ultralytics import YOLO # Importa a classe YOLO da biblioteca Ultralytics, usada para detecção de objetos com modelos YOLO.

#Configurações iniciais

CAMERA_INDEX = 0 # Define o índice da câmera a ser usada (0 é a câmera webcam).

MQTT_BROKER = "test.mosquitto.org" # Endereço do broker MQTT público que será usado para a comunicação.

MQTT_PORT = 1883 # Porta para comunicação MQTT.

MQTT_TOPIC_SHAPE = "Mosquito1/teste" # Tópico MQTT onde as formas detectadas serão publicadas.

MODEL_PATH = 'best.pt' # Caminho para o arquivo do modelo YOLO treinado.

# Variáveis globais para controle da lógica de detecção.

forma_em_analise = None # Armazena a forma detectada.
tempo_inicio_analise = 0 # Marca o início da janela de verificação.
metal_detectado = False # Indica se foi detectado metal.

try:
    model = YOLO(MODEL_PATH) # Tenta carregar o modelo YOLO do caminho especificado.
    CLASS_NAMES = model.names # Obtém os nomes das classes que o modelo YOLO foi treinado para detectar.
    print(f"Modelo de IA (YOLO) carregado com sucesso de: {MODEL_PATH}") # Imprime mensagem de sucesso no carregamento do modelo.
    print(f"Este modelo consegue detectar as seguintes classes: {CLASS_NAMES}") # Imprime as classes que o modelo pode detectar.
except Exception as e: # Captura qualquer erro que ocorra durante o carregamento do modelo.
    print(f"ERRO ao carregar o modelo de IA (YOLO): {e}") # Imprime uma mensagem de erro com detalhes.
    print("Verifique se o caminho em MODEL_PATH está correto e se o arquivo do modelo existe.") # Sugere verificação do caminho do modelo.
    print("O programa continuará, mas a detecção por IA estará DESABILITADA.") # Informa que o programa continuará sem IA.
    model = None # Define o modelo como None para indicar que não foi carregado.
    CLASS_NAMES = {} # Define CLASS_NAMES como um dicionário vazio.

# Inicializa o Flask para interface web

app = Flask(__name__) # Inicializa a aplicação Flask.
video_capture = cv2.VideoCapture(CAMERA_INDEX) # Cria um objeto VideoCapture para acessar a câmera.

if not video_capture.isOpened():
    print(f"Erro: não foi possível abrir a câmera com índice {CAMERA_INDEX}.")
    exit()

# Variáveis de controle do sensor da esteira

sensor_esteira_acionado = False  # Estado do sensor da esteira
tempo_acionamento_sensor = 0 # Armazena o momento em que o sensor foi acionado.
DELAY_DETECCAO_SEGUNDOS = 3 # Tempo de espera após acionamento

# Contadores de formas com e sem metal

shape_counters = {
    "rectangle_sem_metal": 0,
    "rectangle_com_metal": 0,
    "triangle_sem_metal": 0,
    "triangle_com_metal": 0,
    "diverse_sem_metal": 0,
    "diverse_com_metal": 0,
}
metal_counter = 0 # Contador total de peças metálicas

last_raw_yolo_detection = None # Armazena a última forma detectada pelo YOLO para evitar contagens duplicadas.
lock = threading.Lock() # Cria um lock de threading para proteger o acesso a recursos compartilhados (como `shape_counters`).

# MQTT

mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, client_id="shape_detector_py_ai") # Inicializa o cliente MQTT com um ID.

# Função chamada ao conectar ao broker MQTT

def on_connect(client, userdata, flags, rc): # Função de callback chamada quando o cliente MQTT se conecta ao broker.
    if rc == 0: # Verifica se a conexão foi bem-sucedida (código 0).
        print("Conectado com sucesso ao Broker MQTT!") # Mensagem de conexão bem-sucedida.
    else: # Se a conexão falhar.
        print(f"Falha ao conectar ao MQTT. Código do erro: {rc}") # Mensagem de erro com o código da falha.

# Função chamada ao publicar uma mensagem

def on_publish(client, userdata, mid): # Função de callback chamada quando uma mensagem é publicada via MQTT.
    pass # Interface cumprir do Paho-MQTT.

# Função chamada ao receber uma mensagem MQTT

def on_message(client, userdata, msg): # Função de callback chamada quando uma mensagem MQTT é recebida.
    global sensor_esteira_acionado, tempo_acionamento_sensor, metal_detectado # Declara variáveis globais que serão atualizadas.
    payload = msg.payload.decode().strip().upper() # Decodifica o conteúdo da mensagem, remove espaços e converte para maiúsculas.
    if msg.topic == "Mosquito1/teste": # Verifica se a mensagem veio do tópico esperado.
        if payload == "ON": # Se o conteúdo da mensagem for "ON", indica que o sensor foi acionado.
            sensor_esteira_acionado = True # Atualiza o estado do sensor para acionado.
            tempo_acionamento_sensor = time.time() # Registra o momento exato do acionamento.
            print("Sensor acionado — aguardando detecção") # Mensagem informativa no console.
        elif payload == "METAL": # Se o conteúdo da mensagem for "METAL", indica que foi detectado metal.
            metal_detectado = True # Atualiza a variável para indicar que há metal presente.
            print("Metal detectado durante janela de análise") # Mensagem informativa no console.

# Configura o cliente MQTT

mqtt_client.on_connect = on_connect # Atribui a função `on_connect` ao evento de conexão do cliente MQTT.
mqtt_client.on_publish = on_publish # Atribui a função `on_publish` ao evento de publicação do cliente MQTT.
mqtt_client.on_message = on_message # Atribui a função `on_message` ao evento de recebimento de mensagens.

# Tenta conectar ao broker MQTT

try:
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60) # Tenta conectar ao broker MQTT.
    mqtt_client.subscribe(MQTT_TOPIC_SHAPE) # Inscreve o cliente no tópico MQTT definido para receber mensagens relacionadas à detecção de formas.
    mqtt_client.loop_start() # Inicia um thread em segundo plano para lidar com o tráfego MQTT.
except Exception as e: # Captura erros durante a tentativa de conexão MQTT.
    print(f"Erro ao tentar conectar ao MQTT: {e}") # Imprime a mensagem de erro da conexão MQTT.
    pass # Continua a execução do programa mesmo que a conexão MQTT falhe.

# Função que realiza a detecção da forma com YOLO

def detect_shape_ai(frame_da_camera):
    global forma_em_analise, tempo_inicio_analise, metal_detectado # Declara variáveis globais que serão atualizadas.
    forma_detectada_pelo_yolo_neste_frame = "none" # Inicializa a forma detectada como "nenhuma".
    precisao = 0.0  # Inicializa a precisão da detecção como zero.
    if model is None: # Verifica se o modelo YOLO foi carregado corretamente.
        return frame_da_camera, "none" # Se não foi, retorna o frame original e "none" como forma.
    try:
        resultados_da_ia = model(frame_da_camera, verbose=False, conf=0.5) # Executa a detecção com confiança mínima de 50%.
        imagem_com_desenhos = resultados_da_ia[0].plot() # Gera imagem com as caixas desenhadas.
    except Exception as e: # Captura erros durante a detecção
        print(f"Erro na detecção com YOLO: {e}") # Imprime o erro ocorrido.
        return frame_da_camera, "none" # Retorna o frame original e "none" como forma.

    area_da_forma_dominante = 0 # Inicializa a maior área detectada como zero.

    for deteccao in resultados_da_ia[0].boxes: # Itera sobre todas as detecções feitas pelo modelo.
        id_da_classe = int(deteccao.cls) # Obtém o ID da classe detectada.
        caixa = deteccao.xyxy[0].cpu().numpy().astype(int) # Converte coordenadas da caixa para inteiros.
        nome_da_forma_yolo_atual = CLASS_NAMES.get(id_da_classe, "desconhecido") # Obtém o nome da classe a partir do ID.
        largura_caixa = caixa[2] - caixa[0] # Calcula a largura da caixa.
        altura_caixa = caixa[3] - caixa[1] # Calcula a altura da caixa.
        area_atual = largura_caixa * altura_caixa # Calcula a área da caixa.
        if area_atual > area_da_forma_dominante: # Verifica se essa é a maior área até agora.
            area_da_forma_dominante = area_atual # Atualiza a maior área.
            forma_detectada_pelo_yolo_neste_frame = nome_da_forma_yolo_atual # Atualiza a forma dominante.
            precisao = float(deteccao.conf.cpu().numpy()) # Atualiza a precisão da detecção.
        if forma_detectada_pelo_yolo_neste_frame not in ["rectangle", "triangle"]: # Se a forma não for conhecida classifica como diverse
            forma_detectada_pelo_yolo_neste_frame = "diverse"
            cv2.putText(imagem_com_desenhos, f"Forma: {forma_detectada_pelo_yolo_neste_frame}", (10, 30), 
            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2) # Escreve o nome da forma na imagem.
            cv2.putText(imagem_com_desenhos, f"Confiança: {precisao:.2f}", (10, 60),
            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2) # Escreve a confiança da detecção na imagem.
            forma_em_analise = forma_detectada_pelo_yolo_neste_frame # Atualiza a variável global com a forma detectada.
            tempo_inicio_analise = time.time() # Registra o tempo atual para controle de janela de verificação.
            metal_detectado = False # Reinicia a variável de detecção de metal.
            print(f"Forma detectada: {forma_em_analise} — aguardando 2 segundos para verificação de metal") # Mensagem informativa no console.
        try:
            mqtt_client.publish(MQTT_TOPIC_SHAPE, forma_em_analise) # Publica a forma detectada no tópico MQTT.
            print(f"Formato publicado no MQTT: {forma_em_analise}") # Confirma publicação no console.
        except Exception as e: # Captura erro na publicação.
            print(f"Erro ao publicar formato no MQTT: {e}") # Imprime mensagem de erro.
            registrar_deteccao(forma_detectada_pelo_yolo_neste_frame, metal_detectado, precisao) # Registra a detecção.
    return imagem_com_desenhos, forma_detectada_pelo_yolo_neste_frame # Retorna a imagem anotada e a forma detectada.

# Função que gera os frames para o stream de vídeo

def generate_frames():
    global video_capture, shape_counters, lock, model, CLASS_NAMES, sensor_esteira_acionado # Variáveis globais usadas para controle e detecção.
    global forma_em_analise, tempo_inicio_analise, metal_detectado, metal_counter # Variáveis de estado da análise e contagem.

    last_annotated_frame_for_display = None # Armazena o último frame anotado para exibição.
    ultimo_log = 0 # Marca o tempo da última mensagem de log.

    while True: # Loop infinito para capturar e processar frames continuamente.
        sucesso, frame_original = video_capture.read() # Tenta capturar um frame da câmera.

        # Log controlado: imprime a cada 5 segundos
        if time.time() - ultimo_log >= 5: # Se passaram 5 segundos desde o último log.
            print("Capturando frames normalmente...") # Imprime mensagem de status.
            ultimo_log = time.time() # Atualiza o tempo do último log.

        if not sucesso: # Se falhar ao capturar o frame.
            print("Falha ao capturar frame da câmera. Iniciando tentativa de reconexão...") # Informa falha e inicia reconexão.

            MAX_TENTATIVAS_RECONEXAO = 5 # Número máximo de tentativas de reconexão.
            INTERVALO_ENTRE_TENTATIVAS = 2  # Tempo de espera entre tentativas (em segundos).

            tentativas = 0 # Contador de tentativas.
            sucesso = False # Reinicia o estado de sucesso.

            while tentativas < MAX_TENTATIVAS_RECONEXAO and not sucesso: # Tenta reconectar até atingir o limite.
                print(f"Tentando reconectar à câmera... (tentativa {tentativas + 1})") # Imprime tentativa atual.
                video_capture.release() # Libera o recurso da câmera.
                time.sleep(INTERVALO_ENTRE_TENTATIVAS) # Aguarda antes de tentar novamente.
                video_capture = cv2.VideoCapture(CAMERA_INDEX) # Tenta reabrir a câmera.
                sucesso, frame_original = video_capture.read() # Tenta capturar novo frame.
                tentativas += 1 # Incrementa o número de tentativas.

            if not sucesso: # Se ainda não conseguiu reconectar...
                print("Erro crítico: não foi possível reconectar à câmera após múltiplas tentativas.") # Imprime erro crítico.
                break # Encerra o loop.
            else: # Se reconectou com sucesso.
                print("Reconexão bem-sucedida com a câmera.") # Informa sucesso.
            continue # Volta ao início do loop.

        frame_para_exibir = frame_original.copy() # Cria uma cópia do frame para exibição.

        # Se o sensor for acionado, faz a detecção
        if sensor_esteira_acionado: # Verifica se o sensor da esteira foi ativado.
            tempo_atual = time.time() # Obtém o tempo atual.
            if tempo_atual - tempo_acionamento_sensor >= DELAY_DETECCAO_SEGUNDOS: # Verifica se passou o tempo de espera.
                print("Sensor acionado — iniciando detecção de imagem") # Informa início da detecção.
                try:
                    processed_frame_from_ia, _ = detect_shape_ai(frame_original.copy()) # Chama a função de IA para detectar forma.
                    frame_para_exibir = processed_frame_from_ia # Atualiza o frame para exibição com anotações.
                    last_annotated_frame_for_display = frame_para_exibir.copy() # Salva o frame anotado.
                except Exception as e: # Se ocorrer erro na detecção
                    print(f"Erro durante a detecção: {e}") # Imprime o erro.
                    frame_para_exibir = frame_original.copy() # Usa o frame original sem anotações.
                sensor_esteira_acionado = False # Reseta o estado do sensor.

        # Verifica se passou o tempo de análise da forma

        if forma_em_analise and time.time() - tempo_inicio_analise >= 7: # Se há forma em análise e passou 7 segundos.
            chave = f"{forma_em_analise}_{'com_metal' if metal_detectado else 'sem_metal'}" # Cria chave para contagem.
            with lock: # Garante acesso exclusivo às variáveis compartilhadas.
                shape_counters[chave] += 1 # Incrementa o contador da forma.
                if metal_detectado: # Se foi detectado metal
                    metal_counter += 1 # Incrementa o contador de peças metálicas.
                print(f"Contador atualizado: {chave} | Total de peças metálicas: {metal_counter}") # Imprime atualização.

            forma_em_analise = None # Reseta forma em análise.
            tempo_inicio_analise = 0 # Reseta tempo de análise.
            metal_detectado = False # Reseta detecção de metal.

        ret_jpeg, buffer_jpeg = cv2.imencode('.jpg', frame_para_exibir) # Codifica o frame para formato JPEG.
        if not ret_jpeg: # Se falhar na codificação.
            print("Falha ao codificar o frame para JPEG.") # Imprime erro.
            continue # Pula para o próximo frame.

        frame_em_bytes = buffer_jpeg.tobytes() # Converte o buffer JPEG para bytes.

        yield (b'--frame\r\n' # Início do bloco de frame no formato multipart.
               b'Content-Type: image/jpeg\r\n\r\n' + frame_em_bytes + b'\r\n') # Envia o frame como parte do stream.

def registrar_deteccao(formato, com_metal, precisao): # Função que registra uma detecção no banco de dados MySQL.
    if precisao <= 0: #Irá registrar somente se a presição for maior que 0.
        print("Detecção ignorada: precisão igual ou inferior a zero.")
        return  # Sai da função sem registrar no banco
    
    try:
        conexao = mysql.connector.connect( # Tenta abrir uma conexão com o banco de dados MySQL.
            host="localhost", # Endereço do servidor do banco (localhost = máquina local).
            user="root", # Nome de usuário para acessar o banco.
            password="123", # Senha do usuário.
            database="detector_formas" # Nome do banco de dados onde os dados serão armazenados.
        )
        cursor = conexao.cursor() # Cria um cursor para executar comandos SQL.
        query = "INSERT INTO deteccoes (formato, com_metal, precisao) VALUES (%s, %s, %s)" # Comando SQL para inserir dados.
        valores = (formato, com_metal, precisao) # Prepara os valores que serão inseridos na tabela.
        cursor.execute(query, valores) # Executa o comando SQL com os valores fornecidos.
        conexao.commit() # Confirma a transação, salvando os dados no banco.
        cursor.close() # Fecha o cursor.
        conexao.close() # Fecha a conexão com o banco de dados.
        print("Detecção registrada no banco de dados.") # Mensagem de sucesso no console.
    except Exception as e: # Se ocorrer algum erro durante o processo.
        print(f"Erro ao registrar no banco: {e}") # Imprime a mensagem de erro.

# Rota principal: renderiza a página HTML com os contadores

@app.route('/') # Define a rota para a página principal da aplicação web.
def pagina_principal(): # Função para renderizar a página principal.
    with lock: # Adquire o lock para acesso seguro aos contadores.
        contadores_atuais = shape_counters.copy() # Cria uma cópia dos contadores para evitar problemas de concorrência.
    return render_template('index.html', counters=contadores_atuais) # Renderiza o template HTML `index.html` passando os contadores.

# Rota do stream de vídeo: envia os frames da câmera

@app.route('/video_feed') # Define a rota para o stream de vídeo.
def stream_de_video(): # Função para servir o stream de vídeo.
    return Response(generate_frames(), # Retorna uma resposta Flask com o gerador de frames.
                    mimetype='multipart/x-mixed-replace; boundary=frame') # Define o tipo MIME para um stream multipart, necessário para vídeo.

# Rota que retorna os contadores de formas em formato JSON

@app.route('/get_counters') # Define a rota para obter os contadores via JSON.
def obter_contadores_json(): # Função para retornar os contadores em formato JSON.
    with lock: # Adquire o lock para acesso seguro aos contadores.
        return shape_counters.copy() # Retorna uma cópia dos contadores. O Flask automaticamente converte dicionários em JSON.

# Rota que retorna o contador total de peças metálicas

@app.route('/get_metal_counter') # Define uma rota Flask que retorna o contador de peças metálicas.
def get_metal_counter(): # Função que será executada quando a rota acima for acessada.
    global metal_counter # Acessa a variável global que armazena o total de peças metálicas.
    return {"metal_count": metal_counter} # Retorna um dicionário com o contador, que será convertido automaticamente em JSON pelo Flask.


if __name__ == '__main__': # Verifica se o script está sendo executado diretamente (não importado como módulo).
    if model is None: # Verifica se o modelo de IA (YOLO) foi carregado corretamente.
        print("\nAVISO IMPORTANTE:") # Imprime título de alerta.
        print("O modelo de Inteligência Artificial (YOLO) não pôde ser carregado.") # Informa falha no carregamento.
        print("Verifique o caminho em MODEL_PATH e o arquivo do modelo.\n") # Sugere verificar o caminho do modelo.

    # Silencia os logs HTTP do Flask
    import logging # Importa o módulo de logging para controlar mensagens do servidor.
    log = logging.getLogger('werkzeug') # Acessa o logger interno do Flask (Werkzeug).
    log.setLevel(logging.ERROR) # Define que apenas mensagens de erro serão exibidas.

    print("Para ver a interface, abra seu navegador e acesse: http://127.0.0.1:5000") # Informa ao usuário como acessar a interface web.

    try:
        app.run(debug=False, host='0.0.0.0', port=5000, threaded=True) # Inicia o servidor Flask na porta 5000, acessível por qualquer IP.
    except KeyboardInterrupt:
        print("Servidor interrompido manualmente.") # Mensagem de encerramento amigável.
    finally: # Executa sempre ao final, mesmo se houver erro ou interrupção.
        print("Encerrando o programa...") # Mensagem de encerramento.
        if video_capture.isOpened(): # Verifica se a câmera está aberta.
            video_capture.release() # Libera o recurso da câmera.
        cv2.destroyAllWindows() # Fecha todas as janelas abertas pelo OpenCV.
        if mqtt_client.is_connected(): # Verifica se o cliente MQTT está conectado.
            mqtt_client.loop_stop() # Para o loop de escuta MQTT.
            mqtt_client.disconnect() # Desconecta do broker MQTT.
        print("Programa encerrado.") # Confirma que tudo foi finalizado corretamente.