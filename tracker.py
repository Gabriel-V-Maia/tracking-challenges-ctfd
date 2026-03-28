import requests
import time
import logging

# CONFIGURAÇÕES
URL_API_CHALLENGES = "https://XXX.XXX.XXX/api/v1/challenges" #COLOQUE ISSO NA LINHA 25, Referer: ...
TOPICO_NTFY = ""
INTERVALO_MINUTOS = 6
COOKIE_SESSION = "placeholder"
CSRF_TOKEN = "PLACEHOLDER"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

def obter_challenges():
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Cookie": f"session={COOKIE_SESSION}",
        "CSRF-Token": CSRF_TOKEN,
        "Referer": ""
    }
    try:
        resp = requests.get(URL_API_CHALLENGES, headers=headers, timeout=10)
        resp.raise_for_status()
        json_data = resp.json()
        return json_data.get("data", [])
    except Exception as e:
        logging.error(f"Erro ao acessar API de desafios: {e}")
        return []

def enviar_notificacao_ntfy(msg):
    try:
        resp = requests.post(f"https://ntfy.sh/{TOPICO_NTFY}", headers={"Content-Type": "text/plain"}, data=msg)
        if resp.status_code in (200, 201):
            logging.info("Notificação enviada")
        else:
            logging.warning(f"Falha ao enviar notificação: {resp.status_code}")
    except Exception as e:
        logging.error(f"Erro no Ntfy: {e}")

def main():
    enviados = set()

    logging.info("Iniciando monitoramento de desafios...")

    desafios = obter_challenges()
    if desafios:
        logging.info(f"{len(desafios)} desafios encontrados na inicialização")
        for d in desafios:
            enviados.add(d["id"])
            msg = f"Desafio inicial:\n[{d['id']}] {d['name']}\nCategoria: {d['category']}\nValor: {d['value']}\nSolves: {d['solves']}"
            enviar_notificacao_ntfy(msg)
    else:
        logging.warning("Nenhum desafio encontrado na inicialização")

    while True:
        time.sleep(INTERVALO_MINUTOS * 60)
        desafios = obter_challenges()
        if not desafios:
            logging.warning("Não foi possível obter desafios")
            continue
        for d in desafios:
            if d["id"] not in enviados:
                msg = f"Novo desafio detectado!\n[{d['id']}] {d['name']}\nCategoria: {d['category']}\nValor: {d['value']}\nSolves: {d['solves']}"
                enviar_notificacao_ntfy(msg)
                enviados.add(d["id"])
                logging.info(f"Novo desafio enviado: {d['name']}")

if __name__ == "__main__":
    main()
