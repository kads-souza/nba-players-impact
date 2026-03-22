import os
import subprocess
import logging
import time
import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, URL
from dotenv import load_dotenv

load_dotenv()

# Colunas cujos nomes precisaram ser alterados por conta de palavras reservadas no SQL Server.
RENAME_MAP = {
    'WEIGHT': 'PLAYER_WEIGHT',
    'minutes': 'mins',
    'MIN': 'MINS',
    'PERIOD': 'GAME_PERIOD',
    'state': 'state_name'
}



def manage_sql_service(
    action: str
) -> None:
    '''
    Inicia ou finaliza o serviço do SQL Server.

    Utiliza o comando do sistema operacional para iniciar ou finalizar o
    serviço do SQL Server dependendo da ação especificada. Erros são
    capturados e registrados no arquivo de log.

    Args:
        action:
            A ação a ser executada no serviço. Deve ser 'start' para
            iniciar ou 'stop' para finalizar.

    Retorna:
        None
    '''

    service_name = 'MSSQLSERVER'
    try:
        if action == 'start':
            subprocess.run(['net', 'start', service_name], capture_output=True)
            logging.info('>> SQL Server inicializado.')
            time.sleep(5)
        elif action == 'stop':
            subprocess.run(['net', 'stop', service_name], capture_output=True)
            logging.info('>> SQL Server finalizado.')
        else:
            logging.warning(f'>> Ação {action} não reconhecida para o serviço SQL.')
    except Exception as e:
        logging.error(f'>> Erro ao gerenciar serviço SQL: {e}')



def get_engine() -> Engine:
    '''
    Cria e configura o engine de conexão com a base de dados do SQL Server.

    Utiliza variáveis de ambiente para construir uma URL de conexão através
    do pyodbc. Nenhuma conexão é estabelecida até que uma operação como
    .connect() seja invocada no objeto retornado.

    Variáveis de ambiente:
        DB_SERVER: Endereço do servidor SQL Server.
        DB_NAME: Nome do banco de dados.
        DB_DRIVER: Nome do driver ODBC instalado.

    Retorna:
        Objeto de gerenciamento de conexão do pacote SQLAlchemy.
    '''

    try:
        url_object = URL.create(
            'mssql+pyodbc',
            host=os.getenv('DB_SERVER', ''),
            database=os.getenv('DB_NAME', ''),
            query={
                'driver': os.getenv('DB_DRIVER', ''),
                'trusted_connection': 'yes',
                'TrustServerCertificate': 'yes',
            }
        )
        engine = create_engine(url_object)
        logging.info('>> Gerenciador de conexões criado com sucesso.')
        return engine
    except Exception as e:
        logging.error(f'>> Falha ao criar o gerenciador de conexões: {e}')
        raise



def get_log_daily(
    engine: Engine,
    is_playoff: bool
) -> datetime.date|None:
    '''
    Consulta a data da última partida registrada nos logs diários.

    Executa uma query com MAX() sobre a coluna 'game_date' da tabela
    bronze.log_daily, filtrando pelo tipo de temporada, a fim de
    possibilitar a carga incremental.

    Args:
        engine:
            Objeto de gerenciamento de conexão do pacote SQLAlchemy.

        is_playoff:
            Indica se a consulta deve filtrar jogos de playoffs ou de
            temporada regular.

    Retorna:
        Data da última partida registrada, ou None se a tabela estiver vazia.
    '''

    query = text('SELECT MAX(game_date) FROM bronze.log_daily WHERE is_playoff = :is_playoff')
    try:
        with engine.connect() as connection:
            return connection.execute(query, {'is_playoff': is_playoff}).scalar()
    except Exception as e:
        logging.error(f'>> Erro ao consultar os logs diários: {e}')
        raise



def get_log_seasonal(
    engine: Engine
) -> str|None:
    '''
    Consulta a última temporada registrada nos logs sazonais.

    Executa uma query com MAX() sobre a coluna 'season' da tabela
    bronze.log_seasonal, a fim de possibilitar a carga incremental.

    Args:
        engine:
            Objeto de gerenciamento de conexão do pacote SQLAlchemy.

    Retorna:
        String no formato 'YYYY-YY' com a última temporada registrada,
        ou None se a tabela estiver vazia.
    '''

    query = text('SELECT MAX(season) FROM bronze.log_seasonal')
    try:
        with engine.connect() as connection:
            return connection.execute(query).scalar()
    except Exception as e:
        logging.error(f'>> Erro ao consultar os logs de temporada: {e}')
        raise
