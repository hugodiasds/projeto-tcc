#include <WiFi.h> // Biblioteca para conectar o ESP32 à rede Wi-Fi
#include <PubSubClient.h> // Biblioteca para comunicação via MQTT

const char* ssid = "Hugo"; // Nome da rede Wi-Fi
const char* password = "32242144"; // Senha da rede Wi-Fi

const char* mqtt_server = "test.mosquitto.org"; // Endereço do broker MQTT público
const int mqtt_port = 1883; // Porta padrão do MQTT
const char* mqtt_topic = "Mosquito1/teste"; // Tópico usado para enviar e receber mensagens

const int RECTANGLE_PIN = 15; // Pino para forma retangular
const int TRIANGLE_PIN = 16; // Pino para forma triangular
const int DIVERSE_PIN = 17; // Pino para formas diversas
const int SENSOR_ESTEIRA_PIN = 18; // Pino do sensor da esteira
const int SENSOR_METAL_PIN = 19; // Pino do sensor de metal

unsigned long ultimoTempoLeitura = 0; // Controle de tempo para leitura do sensor da esteira
const unsigned long intervaloLeitura = 100; // Intervalo entre leituras (100 ms)

unsigned long ultimoTempoLeitura1 = 0; // Controle de tempo para leitura do sensor de metal
const unsigned long intervaloLeitura1 = 1000; // Intervalo entre leituras (1 segundo)

WiFiClient espClient; // Cliente Wi-Fi
PubSubClient client(espClient); // Cliente MQTT usando a conexão Wi-Fi

int pinPinToControl = 0; // Armazena qual pino está acionado
unsigned long pinTurnOnTime = 0; // Tempo em que o pino foi acionado
const long pinOnDuration = 2000; // Duração que o pino deve permanecer acionado (2 segundos)

void callback(char* topic, byte* payload, unsigned int length) { //Executada quando uma mensagem MQTT é recebida.
  Serial.println("\n--- Mensagem MQTT Recebida ---"); // Imprime separador no console

  String message; // Cria uma string para armazenar a mensagem recebida
  for (int i = 0; i < length; i++) { // Concatena cada byte recebido na string
    message += (char)payload[i]; // Converte o payload em string
  }
  Serial.print("Conteúdo: '"); // Imprime início da mensagem
  Serial.print(message); // Imprime o conteúdo da mensagem
  Serial.println("'"); // Fecha a linha

  // Todos os pinos ficam com o status LOW.
  digitalWrite(RECTANGLE_PIN, LOW);
  digitalWrite(TRIANGLE_PIN, LOW);
  digitalWrite(DIVERSE_PIN, LOW);

  int pinToUp = 0; // Variável para armazenar qual pino será acionado

  if (message == "rectangle") { // Se a mensagem for "rectangle"
    pinToUp = RECTANGLE_PIN; // Define pino retangular como alvo
  } else if (message == "triangle") { // Se for "triangle"
    pinToUp = TRIANGLE_PIN; // Define pino triangular como alvo
  } else if (message == "diverse") { // Se for "diverse"
    pinToUp = DIVERSE_PIN; // Define pino diverso como alvo
  }

  if (pinToUp != 0) { // Se algum pino foi definido
    Serial.print("Ação: Acionar pino"); // Imprime ação
    Serial.println(pinToUp); // Imprime número do pino
    
    digitalWrite(pinToUp, HIGH); // Aciona o pino correspondente
    
    pinPinToControl = pinToUp; // Armazena qual pino está ativo
    pinTurnOnTime = millis(); // Registra o tempo atual
  } else { // Se nenhum pino foi reconhecido
    Serial.println("Ação: Comando desconhecido. Nenhum pino acionado."); // Mensagem de erro
    pinPinToControl = 0; // Reseta controle
  }
}

void reconnect() { // Função para reconectar ao broker MQTT
  while (!client.connected()) { // Enquanto não estiver conectado
    Serial.print("Tentando conectar ao MQTT Broker..."); // Mensagem de tentativa
    if (client.connect("ESP32_pin_Client")) { // Tenta conectar com ID específico
      Serial.println("Conectado!"); // Sucesso
      client.subscribe(mqtt_topic); // Inscreve no tópico
      Serial.print("Inscrito no tópico: "); // Confirma inscrição
      Serial.println(mqtt_topic); // Imprime nome do tópico
    } else { // Se falhar
      Serial.print("falhou, rc="); // Imprime código de erro
      Serial.print(client.state()); // Estado da conexão
      Serial.println(" | Tentando novamente em 5 segundos"); // Mensagem de espera
      delay(5000); // Aguarda 5 segundos antes de tentar novamente
    }
  }
}

void setup() { // Função de configuração inicial
  Serial.begin(115200); // Inicializa comunicação serial
  pinMode(RECTANGLE_PIN, OUTPUT); // Define pino retangular como saída
  pinMode(TRIANGLE_PIN, OUTPUT); // Define pino triangular como saída
  pinMode(DIVERSE_PIN, OUTPUT); // Define pino diverso como saída
  pinMode(SENSOR_ESTEIRA_PIN,INPUT); // Define sensor da esteira como entrada
  pinMode(SENSOR_METAL_PIN,INPUT); // Define sensor de metal como entrada
  
  digitalWrite(RECTANGLE_PIN, LOW); // Garante que o pino retangular comece com status low
  digitalWrite(TRIANGLE_PIN, LOW); // Garante que pino triangular comece com status low
  digitalWrite(DIVERSE_PIN, LOW); // Garante que pino diverso comece com status low
  
  Serial.println(); // Linha em branco
  Serial.print("Conectando-se a "); // Mensagem de conexão
  Serial.println(ssid); // Imprime nome da rede
  
  WiFi.begin(ssid, password); // Inicia conexão Wi-Fi

  while (WiFi.status() != WL_CONNECTED) { // Aguarda conexão
    delay(500); // Espera meio segundo
    Serial.print("."); // Imprime ponto de progresso
  }

  Serial.println(""); // Linha em branco
  Serial.println("WiFi conectado!"); // Confirma conexão
  Serial.print("Endereço IP: "); // Imprime IP
  Serial.println(WiFi.localIP()); // Mostra IP local

  client.setServer(mqtt_server, mqtt_port); // Define servidor MQTT
  client.setCallback(callback); // Define função de callback para mensagens recebidas
}

void loop() { // Função principal que roda continuamente
  if (!client.connected()) { // Se não estiver conectado ao MQTT
    reconnect(); // Tenta reconectar
  }
  client.loop(); // Mantém a conexão MQTT ativa

  if (pinPinToControl != 0) { // Se algum pino estiver ativo
    unsigned long currentTime = millis(); // Obtém tempo atual
    
    if (currentTime - pinTurnOnTime >= pinOnDuration) { // Se passou o tempo de acionamento
      Serial.println("--- Timer Finalizado ---"); // Mensagem de fim
      Serial.print("Ação: Desligando pin no pino "); // Mensagem de desligamento
      Serial.println(pinPinToControl); // Imprime pino
      
      digitalWrite(pinPinToControl, LOW); // Desliga o pin
      
      pinPinToControl = 0; // Reseta controle
    }
  }

unsigned long tempoAtual = millis(); // Tempo atual para leitura da esteira

if (tempoAtual - ultimoTempoLeitura >= intervaloLeitura) { // Se passou o intervalo de leitura
  ultimoTempoLeitura = tempoAtual; // Atualiza tempo da última leitura

  static int ultimoEstadoSensor = -1; // Armazena último estado do sensor
  static unsigned long ultimoAcionamento = 0; // Armazena tempo do último acionamento
  const unsigned long intervaloDebounce = 200; // Tempo mínimo entre mudanças (evita ruído)

  int estadoSensor = digitalRead(SENSOR_ESTEIRA_PIN); // Lê estado atual do sensor

  if (estadoSensor != ultimoEstadoSensor && tempoAtual - ultimoAcionamento > intervaloDebounce) {
    ultimoEstadoSensor = estadoSensor; // Atualiza estado
    ultimoAcionamento = tempoAtual; // Atualiza estado

    if (estadoSensor == HIGH) { // Se sensor foi ativado
      client.publish(mqtt_topic, "ON"); // Publica "ON" no tópico
      Serial.println("ON"); // Imprime no console
    } else {
      client.publish(mqtt_topic, "OFF"); // Publica "OFF"
      Serial.println("OFF"); // Imprime no console
    }
  }
}

unsigned long tempoAtual1 = millis(); // Tempo atual para leitura do sensor de metal

if (tempoAtual1 - ultimoTempoLeitura1 >= intervaloLeitura1) { // Verifica se passou o intervalo de leitura do sensor de metal
  ultimoTempoLeitura1 = tempoAtual1; // Atualiza o tempo da última leitura

  static int ultimoEstadoSensor1 = -1; // Armazena o último estado do sensor de metal (inicialmente indefinido)
  const unsigned long intervaloDebounce1 = 300; // Define um intervalo mínimo entre mudanças para evitar ruído (300 ms)
  static unsigned long tempoUltimaMudanca = 0; // Armazena o tempo da última mudança de estado do sensor

  int estadoAtual = digitalRead(SENSOR_METAL_PIN); // Lê o estado atual do sensor de metal (HIGH ou LOW)

  if (estadoAtual != ultimoEstadoSensor1 && tempoAtual1 - tempoUltimaMudanca > intervaloDebounce1) { // Verifica se houve mudança de estado e se respeitou o intervalo de debounce
    ultimoEstadoSensor1 = estadoAtual; // Atualiza o estado armazenado
    tempoUltimaMudanca = tempoAtual1; // Atualiza o tempo da última mudança

    if (estadoAtual == HIGH) { // Se o sensor de metal foi ativado (detectou metal)
      client.publish("Mosquito1/teste", "METAL"); // Publica a mensagem "METAL" no tópico MQTT
      Serial.println("METAL"); // Imprime "METAL" no console para depuração
    }
  }
}
}
