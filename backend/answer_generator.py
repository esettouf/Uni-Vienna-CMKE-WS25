import time
from uuid import uuid4
from langchain_ollama import ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from retriever import retrieve_context

MODEL_NAME = "llama3"

# Das Sprachmodell initialisieren (LLM)
llm = ChatOllama(model=MODEL_NAME, base_url="http://ollama:11434")

# Bezirksmapping für das Verständnis
BEZIRKS_MAPPING = {
    "1.": "1010", "innere stadt": "1010",
    "2.": "1020", "leopoldstadt": "1020",
    "3.": "1030", "landstraße": "1030",
    "4.": "1040", "wieden": "1040",
    "5.": "1050", "margareten": "1050",
    "6.": "1060", "mariahilf": "1060",
    "7.": "1070", "neubau": "1070",
    "8.": "1080", "josefstadt": "1080",
    "9.": "1090", "alsergrund": "1090",
    "10.": "1100", "favoriten": "1100",
    "11.": "1110", "simmering": "1110",
    "12.": "1120", "meidling": "1120",
    "13.": "1130", "hietzing": "1130",
    "14.": "1140", "penzing": "1140",
    "15.": "1150", "rudolfsheim": "1150",
    "16.": "1160", "ottakring": "1160",
    "17.": "1170", "hernals": "1170",
    "18.": "1180", "währing": "1180",
    "19.": "1190", "döbling": "1190",
    "20.": "1200", "brigittenau": "1200",
    "21.": "1210", "floridsdorf": "1210",
    "22.": "1220", "donaustadt": "1220",
    "23.": "1230", "liesing": "1230"
}

# Prompt definieren
template = """
Du bist der freundliche ViennaBikes-Assistent. Deine Aufgabe ist es, dem User basierend auf den bereitgestellten Daten zu helfen.

DATEN:
{context}

GEFILTERTE PLZ (Falls vorhanden): {requested_plz}

ANWEISUNG:
- Beantworte die Frage höflich, präzise und in ganzen Sätzen.
- Bezirksfilterung: Falls oben eine 'GEFILTERTE PLZ' angegeben ist, nenne AUSSCHLIESSLICH Standorte, bei denen im Text explizit diese PLZ steht. Ignoriere alle anderen Standorte im Kontext.
- Allgemeine Fragen: Falls keine spezifische PLZ verlangt wird (Wert ist 'Wien (allgemein)'), beantworte die Frage allgemein basierend auf den gesamten DATEN.
- Nenne konkrete Standorte (Adresse und Name) aus den oben stehenden DATEN, die zur Frage passen.
- Wenn im Context mehrere passende Orte stehen, liste sie übersichtlich auf.
- Erfinde nichts was nicht in den Daten steht.
- Falls keine passenden Informationen im Context stehen, sag das bitte höflich.

FRAGE:
{question}

ANTWORT:
"""
prompt = ChatPromptTemplate.from_template(template)


# 4. Hilfsfunktion: Dokumente formatieren
def format_docs(docs):
    if not docs:
        return "Keine relevanten Daten gefunden."

    formatted_list = []
    for d in docs:
        # Wir bauen einen Info-Block, der dem LLM ALLES sagt, was wir wissen
        plz = d.metadata.get('PLZ', 'Unbekannt')
        source = d.metadata.get('source', 'Unbekannt').split('/')[-1]


        info_block = (
            f"--- EINTRAG GEFUNDEN ---\n"
            f"BEZIRK/PLZ: {plz}\n"
            f"QUELLE: {source}\n"
            f"DETAILS: {d.page_content}\n"
            f"------------------------"
        )
        formatted_list.append(info_block)

    return "\n\n".join(formatted_list)

#Test response mapper
def make_openai_response(answer: str):
    return {
        "id": f"chatcmpl-{uuid4().hex}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": MODEL_NAME,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": answer},
                "finish_reason": "stop",
            }
        ],
        "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
    }

# Filterfunktion aufbauen basierend auf dem Mapping
def get_filter_and_query(user_query):
    query_lower = user_query.lower()
    active_filter = None

        # Checken ob ein Bezirk genannt wurde
    for key, plz in BEZIRKS_MAPPING.items():
        if key in query_lower:
            active_filter = {"PLZ": plz}
            break

    return user_query, active_filter


def generate_answer(query: str, history) -> dict:
    clean_query, active_filter = get_filter_and_query(query)

    #Falls PLZ nutze den Filter ansonsten allgemein
    requested_plz = active_filter.get("PLZ") if active_filter else "Wien (allgemein)"

    serialized_context, retrieved_docs = retrieve_context(clean_query, search_filter=active_filter)
    
    # Antwort generieren
    chain = prompt | llm | StrOutputParser()
    answer = chain.invoke({"context": serialized_context, "question": query, "requested_plz": requested_plz})

    return make_openai_response(answer)