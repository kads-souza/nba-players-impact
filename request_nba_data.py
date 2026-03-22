import time
import random
import logging
import pandas as pd
from typing import Any


def request_with_retry(
    api_class: Any,
    max_retries: int = 3,
    **kwargs: Any
) -> list[pd.DataFrame] | None:
    '''
    Realiza requisições à API da NBA com lógica de retry e emulação de navegador.

    Gerencia a comunicação com os endpoints de stats.nba.com incorporando
    cabeçalhos HTTP que simulam uma requisição legítima via browser, sendo
    essenciais para evitar bloqueios de segurança da liga. Em caso de timeout,
    são aplicados intervalos progressivos entre as tentativas.

    Args:
        api_class:
            Classe de endpoint da biblioteca nba_api.

        max_retries:
            Total de tentativas em caso de timeout.

        **kwargs:
            Parâmetros necessários para instanciar a classe da API.

    Retorna:
        Lista de DataFrames obtidos na requisição, ou None em caso de falha.
    '''

    HEADERS = {
        'Host': 'stats.nba.com',
        'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Origin': 'https://www.nba.com',
        'Referer': 'https://www.nba.com',
        'x-nba-stats-origin': 'stats',
        'x-nba-stats-token': 'true',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-site',
        'Sec-Ch-Ua': '"Chromium";v="121", "Not A(Brand";v="99"',
        'Sec-Ch-Ua-Mobile': '?0',
        'Sec-Ch-Ua-Platform': '"Windows"',
    }

    for i in range(max_retries):
        try:
            time.sleep(random.uniform(20, 30))

            api_instance = api_class(**kwargs, headers=HEADERS, timeout=60, proxy=None)
            return api_instance.get_data_frames()

        except Exception as e:
            if 'NoneType' in str(e):
                raise e

            if i < max_retries - 1:
                logging.warning(f'>> Tentativa {i + 1} falhou: {e}')
                wait = 600*i  # 0, 10 e 20 min

                if wait:
                    logging.info(f'>> Aguardando {wait//60} min antes da tentativa {i + 1}...')

                time.sleep(wait)
            else:
                logging.error(f'>> Todas as {max_retries} tentativas falharam: {e}')
    return None
