Esteira Seletora Inteligente com Visão Computacional e IoT
Autor: Hugo Dias Deolindo da Silva
Instituição: USP - ESALQ (MBA em Engenharia de Software)
Ano: 2024/2026

Este projeto foi desenvolvido como parte do Trabalho de Conclusão de Curso (TCC) de Pós-Graduação em Engenharia de Software da USP/ESALQ. O sistema implementa uma solução de automação industrial para o monitoramento e classificação de objetos em tempo real.

1. Descrição do Projeto
O sistema foca no monitoramento inteligente de esteiras industriais, utilizando Inteligência Artificial (YOLOv8) para classificar objetos por forma geométrica (Retângulos, Triângulos ou Diversos) e integração com sensores para detecção de componentes metálicos. Todos os dados são registrados em um banco de dados SQL para fins de auditoria, rastreabilidade e Business Intelligence (BI).

2. Funcionalidades Principais
- Detecção em Tempo Real: Processamento de vídeo via OpenCV com inferência do modelo YOLO (best.pt).
- Classificação Híbrida: Identifica simultaneamente o formato geométrico e o status metálico (com/sem metal).
- Comunicação IoT: Utiliza o protocolo MQTT para receber gatilhos de sensores (ESP32/Relé Programável) e publicar resultados de detecção.
- Interface Web Responsiva: Dashboard em Flask com contadores dinâmicos e stream de vídeo ao vivo.
- Persistência de Dados: Registro automático de cada peça processada em banco de dados MySQL.
- Resiliência Industrial: Sistema de tratamento de erros com reconexão automática em caso de falha física da câmera.

3. Requisitos do Sistema
- Tecnologias e Bibliotecas
    Linguagem: Python 3.x
    Bibliotecas Python:
    ultralytics (YOLOv8)
    opencv-python (cv2)
    flask (Servidor Web)
    paho-mqtt (Comunicação IoT)
    mysql-connector-python (Conector de Banco de Dados)
    numpy (Processamento matricial)

- Banco de Dados (MySQL)
    Certifique-se de que o servidor MySQL esteja rodando localmente com as seguintes configurações:
    Database: detector_formas
    Tabela: deteccoes
    Estrutura:
        id: INT (Auto Increment / Primary Key)
        formato: VARCHAR(50)
        com_metal: BOOLEAN
        precisao: FLOAT
        data_hora: TIMESTAMP (Default Current Timestamp)

4. Configuração e Instalação
- Instale as dependências:
    pip install ultralytics opencv-python flask paho-mqtt mysql-connector-python numpy
- Arquivos Necessários:
    Coloque o modelo treinado (best.pt) na pasta raiz do projeto.
    Certifique-se de que o arquivo index.html esteja dentro do diretório /templates.
- Estrutura de Pastas Sugerida:
    /projeto
    │-- app.py (arquivo principal)
    │-- best.pt (modelo YOLO)
    ├── /templates
    │   └── index.html

5. Como Executar
- Inicie o seu servidor MySQL.
- Execute o script principal:
    python app.py
- Acesse a interface de monitoramento no navegador através do endereço:
    http://127.0.0.1:5000