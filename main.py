import logging
import warnings
from db_connection import get_engine, manage_sql_service
from load_league_seasonal import run_seasonal_load
from load_stats_daily import run_daily_load
from send_email_alert import send_alert

warnings.filterwarnings('ignore')


def main() -> None:
    '''
    Ponto de entrada do pipeline de dados da NBA.

    Fluxo de execução:
        - Configura o sistema de logging (arquivo e console);
        - Inicia o serviço MSSQLSERVER;
        - Instancia o objeto Engine do SQLAlchemy;
        - Realiza o processamento incremental de temporadas e jogos;
        - Em caso de falha, envia um alerta por e-mail com o traceback do erro;
        - No bloco finally, garante o encerramento do serviço do SQL Server.

    Retorna:
        None
    '''

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('pipeline.log'),
            logging.StreamHandler()
        ]
    )

    try:
        manage_sql_service('start')
        engine = get_engine()

        run_seasonal_load(engine)
        run_daily_load(engine)

    except Exception as e:
        logging.exception(f'>> Erro no Pipeline: {e}')
        send_alert('>> Falha no Agendamento', str(e))

    finally:
        manage_sql_service('stop')


if __name__ == '__main__':
    main()
