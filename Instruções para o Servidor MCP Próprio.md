# Instruções para o Servidor MCP Próprio

O arquivo `mcp_server.py` contém o código-fonte Python para um servidor Model Context Protocol (MCP) básico, implementado com **FastAPI** e **Uvicorn**.

Este servidor simula as ferramentas de agendamento (`listar_eventos`, `criar_evento`, `reagendar`, `deletar_evento`) que o seu workflow do n8n espera.

## 1. Pré-requisitos

Para rodar este servidor, você precisará ter o **Python 3.8+** e as seguintes bibliotecas instaladas no seu ambiente de hospedagem:

```bash
pip install fastapi uvicorn pydantic
```

## 2. Como Rodar o Servidor

1.  Salve o código fornecido (`mcp_server.py`) em um arquivo.
2.  Execute o servidor usando o Uvicorn:

```bash
uvicorn mcp_server:app --host 0.0.0.0 --port 8000
```

O servidor estará rodando na porta `8000`.

## 3. Configuração no n8n

Para que o seu workflow do n8n se conecte a este novo servidor, você precisará **alterar o Endpoint** no nó `agendamentos` (o cliente MCP) para o endereço do seu servidor.

### Endereço de Exemplo

Se você hospedar este servidor em um domínio acessível publicamente (ex: `meu-servidor-mcp.com`) e expor a porta 8000, o novo Endpoint será:

```
http://meu-servidor-mcp.com:8000/mcp/clinica-x/sse
```

**Importante:** Se você estiver usando um serviço de hospedagem que fornece um domínio e porta, use o endereço fornecido por eles.

## 4. Próximos Passos (Desenvolvimento Real)

O código fornecido é um **stub** (simulação). Para que ele funcione de verdade, você precisará substituir as funções `listar_eventos`, `criar_evento`, `reagendar` e `deletar_evento` dentro de `mcp_server.py` pela lógica real de integração com a API do Google Calendar.

Você precisará:
1.  Obter as credenciais da API do Google Calendar.
2.  Usar uma biblioteca Python (como `google-api-python-client`) para fazer as chamadas reais à API.
3.  Implementar a lógica de cálculo de horários disponíveis (incluindo a "REGRA CRÍTICA DO BUFFER" de 30 minutos) dentro da função `listar_eventos`.

Este código-fonte resolve o problema de conexão do n8n, fornecendo um servidor MCP que ele pode acessar. O próximo passo é a sua implementação da lógica de agendamento real.
