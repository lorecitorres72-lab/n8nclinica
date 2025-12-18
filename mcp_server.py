import json
import time
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Dict, Any

# --- 1. Definição das Ferramentas (Stubs) ---
# No servidor MCP real, estas funções fariam chamadas à API do Google Calendar.
# Aqui, elas são stubs que retornam o formato de saída esperado.

def listar_eventos(timeMin: str, timeMax: str) -> Dict[str, Any]:
    """
    Simula a consulta de eventos ocupados e o cálculo de horários disponíveis.
    O n8n espera uma lista de eventos ou horários disponíveis.
    """
    print(f"Chamada à ferramenta listar_eventos: timeMin={timeMin}, timeMax={timeMax}")
    # Retorno simulado de horários disponíveis (vazio para simplificar o stub)
    return {
        "status": "sucesso",
        "horarios_disponiveis": [
            {"start": "2025-12-20T08:00:00-03:00", "end": "2025-12-20T10:00:00-03:00"},
            {"start": "2025-12-20T14:00:00-03:00", "end": "2025-12-20T18:00:00-03:00"},
        ],
        "message": "Horários disponíveis simulados para o dia."
    }

def criar_evento(start: str, end: str, summary: str) -> Dict[str, Any]:
    """
    Simula a criação de um novo evento.
    """
    event_id = f"simulated_event_{int(time.time())}"
    print(f"Chamada à ferramenta criar_evento: start={start}, end={end}, summary={summary}")
    return {
        "status": "agendado",
        "eventId": event_id,
        "message": f"Evento criado com sucesso. ID: {event_id}"
    }

def reagendar(eventId: str, start: str, end: str) -> Dict[str, Any]:
    """
    Simula o reagendamento de um evento.
    """
    print(f"Chamada à ferramenta reagendar: eventId={eventId}, start={start}, end={end}")
    return {
        "status": "agendado",
        "eventId": eventId,
        "message": f"Evento {eventId} reagendado com sucesso."
    }

def deletar_evento(eventId: str) -> Dict[str, Any]:
    """
    Simula o cancelamento de um evento.
    """
    print(f"Chamada à ferramenta deletar_evento: eventId={eventId}")
    return {
        "status": "cancelado",
        "eventId": eventId,
        "message": f"Evento {eventId} cancelado com sucesso."
    }

# --- 2. Definição do Servidor MCP (FastAPI) ---

app = FastAPI(title="MCP Server Stub - Clínica Olimphia")

# O n8n espera um endpoint SSE (Server-Sent Events) que envia a definição das ferramentas.
# O path deve ser o mesmo configurado no nó "MCP Agendamento" do n8n.
@app.get("/mcp/clinica-x/sse")
async def mcp_sse_endpoint(request: Request):
    
    # Definições das ferramentas baseadas no seu workflow JSON
    tool_definitions = [
        {
            "name": "listar_eventos",
            "description": "# PAPEL\\nVocê executa **consulta de disponibilidade** da Clínica Olimphia identificando horários LIVRES para agendamento. [INSTRUÇÕES COMPLETAS OMITIDAS POR SEREM MUITO LONGAS, MAS DEVEM SER INCLUÍDAS NO SEU SERVIDOR REAL]",
            "parameters": {
                "type": "object",
                "properties": {
                    "timeMin": {"type": "string", "description": "Data/hora de início para a busca (ex: 2025-12-20T08:00:00-03:00)"},
                    "timeMax": {"type": "string", "description": "Data/hora de fim para a busca (ex: 2025-12-20T18:00:00-03:00)"}
                },
                "required": ["timeMin", "timeMax"]
            }
        },
        {
            "name": "criar_evento",
            "description": "Use essa tool para criação de novos agendamentos. # REGRAS\\n- Apenas crie o evento apos o a confirmação\\n- Use `listar_eventos` para verificar se o horário ainda está disponível\\n- Crie apenas se o horário estiver disponível\\n- Retorne o EvenId para confirmação\\n- Retorne \"status\": \"agendado\"",
            "parameters": {
                "type": "object",
                "properties": {
                    "start": {"type": "string", "description": "Data/hora de início do evento (ex: 2025-12-20T14:00:00-03:00)"},
                    "end": {"type": "string", "description": "Data/hora de fim do evento (ex: 2025-12-20T15:00:00-03:00)"},
                    "summary": {"type": "string", "description": "Título/resumo do evento (ex: Consulta Carlos)"}
                },
                "required": ["start", "end", "summary"]
            }
        },
        {
            "name": "reagendar",
            "description": "Use esta ferramenta para reagendar um evento. - Sempre use a ferramenta \"listar_eventos\" antes de usar esta ferramenta. - Quando atualizado com sucesso, retorne o 'id' como (aoqcj5f0b6qs5591brfm14g6gsc). - Retorne \"status\": \"agendado\"",
            "parameters": {
                "type": "object",
                "properties": {
                    "eventId": {"type": "string", "description": "ID do evento a ser reagendado"},
                    "start": {"type": "string", "description": "Nova data/hora de início do evento"},
                    "end": {"type": "string", "description": "Nova data/hora de fim do evento"}
                },
                "required": ["eventId", "start", "end"]
            }
        },
        {
            "name": "deletar_evento",
            "description": "Use essa ferramenta para cancelar um evento já criado com EventId. - Apenas cancele se o lead confirmar - Retorne \"status\": \"cancelado\"",
            "parameters": {
                "type": "object",
                "properties": {
                    "eventId": {"type": "string", "description": "ID do evento a ser cancelado"}
                },
                "required": ["eventId"]
            }
        }
    ]

    def event_generator():
        # O n8n espera um evento 'tools' com a definição das ferramentas
        yield f"event: tools\ndata: {json.dumps(tool_definitions)}\n\n"
        
        # O n8n espera um evento 'ready' para saber que pode começar a usar as ferramentas
        yield "event: ready\ndata: {}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

# --- 3. Endpoint para Execução das Ferramentas ---

@app.post("/mcp/clinica-x/tool/{tool_name}")
async def execute_tool(tool_name: str, request: Request):
    try:
        # O n8n envia os parâmetros da ferramenta no corpo da requisição POST
        data = await request.json()
        
        if tool_name == "listar_eventos":
            result = listar_eventos(data.get("timeMin"), data.get("timeMax"))
        elif tool_name == "criar_evento":
            result = criar_evento(data.get("start"), data.get("end"), data.get("summary"))
        elif tool_name == "reagendar":
            result = reagendar(data.get("eventId"), data.get("start"), data.get("end"))
        elif tool_name == "deletar_evento":
            result = deletar_evento(data.get("eventId"))
        else:
            return {"error": f"Ferramenta desconhecida: {tool_name}"}, 404

        # O servidor MCP retorna o resultado da execução da ferramenta
        return result

    except Exception as e:
        print(f"Erro ao executar a ferramenta {tool_name}: {e}")
        return {"error": f"Erro interno do servidor MCP: {str(e)}"}, 500

# --- 4. Configuração para Execução Local (Uvicorn) ---

if __name__ == "__main__":
    import uvicorn
    # O servidor deve rodar na porta 8000 (padrão) ou em outra porta que você exponha
    uvicorn.run(app, host="0.0.0.0", port=8000)
