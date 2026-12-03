from bs4 import BeautifulSoup
from ddgs import DDGS
from json import JSONDecodeError
import json
import ollama
import os
import requests
from rika.config import MAX_RETRIES
from rika.config import OMNIROUTE_API_KEY
from rika.errors import NoResponseError
from rika.logs import log


# secondes : sans délai, une panne du routeur local bloquerait Rika indéfiniment
MODEL_TIMEOUT = 180


class Model:
    def askModel( conversation, verification ):
        # if WIFI:
        for i in range( MAX_RETRIES ):
            response = requests.post(
                "http://localhost:20128/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {OMNIROUTE_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "auto",
                    "messages": conversation,
                    "stream": False
                },
                timeout=MODEL_TIMEOUT
            )

            response.raise_for_status()

            log(
                "askModel response",
                json.dumps(
                    {
                        "response": response.json()
                    },
                    indent=4
                ),
                "info"
            )

            if verification( response.json()["choices"][0]["message"]["content"] ):
                break
        
        return response.json()["choices"][0]["message"]["content"]

    def askVisionModel(image: str, prompt: str, model: str = "qwen3.6") -> str:

        try:
            response = ollama.chat(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                        "images": [image]
                    }
                ]
            )

            return response["message"]["content"]
        except Exception as e:
            log(
                "askVisionModel error",
                json.dumps(
                    {
                        "error": str(e),
                        "prompt": prompt,
                        "model": model
                    },
                    indent=4
                ),
                "error"
            )
            return "Erreur lors de l'analyse de l'image."


    def askWebModel(query: str, max_pages: int = 5):
        """
        Boucle recherche (DuckDuckGo via ddgs, gratuit/illimité) -> visite de
        pages comme un navigateur -> évaluation par le modèle (via Omniroute)
        -> synthèse finale.
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0 Safari/537.36"
        }

        # --- Recherche ---
        try:
            raw_results = DDGS().text(query, max_results=max_pages)
        except Exception as e:
            raise NoResponseError(f"askWebModel: recherche échouée pour '{query}' ({e})")

        candidates = [
            {"title": r.get("title", ""), "url": r.get("href", "")}
            for r in raw_results if r.get("href")
        ]

        if not candidates:
            raise NoResponseError(f"askWebModel: aucun résultat pour '{query}'")

        # --- Boucle visite + évaluation ---
        visited = []

        for candidate in candidates:
            try:
                page_response = requests.get(candidate["url"], headers=headers, timeout=8)
                page_response.raise_for_status()
            except requests.RequestException:
                continue

            page_soup = BeautifulSoup(page_response.text, "html.parser")
            for tag in page_soup(["script", "style", "nav", "footer", "header", "noscript"]):
                tag.decompose()

            page_text = " ".join(page_soup.get_text(separator=" ").split())[:3000]
            if not page_text:
                continue

            visited.append({
                "title": candidate["title"],
                "url": candidate["url"],
                "text": page_text
            })

            judge_prompt = f"""
Demande de l'utilisateur : {query}

Pages visitées jusqu'ici :
{chr(10).join(f"- {p['title']} ({p['url']}): {p['text'][:500]}" for p in visited)}

Réponds UNIQUEMENT par "OUI" si ces informations suffisent pour répondre
correctement et complètement à la demande, sinon réponds UNIQUEMENT "NON".
"""
            verdict = Model.askModel(
                [{"role": "user", "content": judge_prompt}],
                lambda r: r.strip().upper() in ("OUI", "NON")
            )

            if "OUI" in verdict.strip().upper():
                break

        if not visited:
            raise NoResponseError(f"askWebModel: aucune page accessible pour '{query}'")

        # --- Synthèse finale ---
        final_prompt = f"""
Demande de l'utilisateur : {query}

Informations collectées en visitant plusieurs pages web :
{chr(10).join(f"- {p['title']} ({p['url']}): {p['text']}" for p in visited)}

Réponds à la demande de l'utilisateur en te basant uniquement sur ces
informations. Cite la source (URL) quand c'est pertinent.
"""
        return Model.askModel(
            [{"role": "user", "content": final_prompt}],
            Model.Verification.rawResponse
        )

    

    
    class Verification:
        def isJson( object ):
            try:
                json.loads( object )
                return True
            except JSONDecodeError:
                return False
        
        def isPath( path ):
            return os.path.exists( path )

        def isLink( link ):
            if link.find( "http" ) == 0:
                return True
            if link.find( "www" ) != -1:
                return True
        
        def rawResponse( a ):
            if len( a ) != 0:
                return True
            return False

