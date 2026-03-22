import pandas as pd
import logging
import datetime
import time
from sqlalchemy import text
from sqlalchemy.engine import Engine
from request_nba_data import request_with_retry
from db_connection import RENAME_MAP, get_log_seasonal
from utils import progress_log, generate_seasons
from nba_api.stats.static import teams
from nba_api.stats.endpoints import commonallplayers, commonplayerinfo


def get_player_list(
    first_run: bool,
    season_str: str
) -> pd.DataFrame:
    '''
    Obtém a lista de jogadores filtrada por temporada de início ou atividade.

    Se first_run for True, retorna todos os jogadores ativos naquela temporada,
    cobrindo o caso dos veteranos. Do contrário, retorna apenas os jogadores
    que estão tendo a sua temporada de rookie.

    Args:
        first_run:
            Indica se é a primeira vez que run_seasonal_load() está sendo
            executada, ou seja, quando a tabela bronze.log_seasonal está vazia.

        season_str:
            Temporada no formato 'YYYY-YY'.

    Retorna:
        DataFrame com as informações dos jogadores da temporada especificada.
    '''

    players = request_with_retry(
        api_class=commonallplayers.CommonAllPlayers,
        is_only_current_season=0,
        league_id='00'
    )
    start_year = int(season_str[:4])

    if not players or len(players) == 0:
        logging.warning(f'>> Nenhum dado de jogadores disponível para {start_year}.')
        return pd.DataFrame()

    df_players = players[0]
    df_players['TO_YEAR'] = pd.to_numeric(df_players['TO_YEAR'],   errors='coerce')
    df_players['FROM_YEAR'] = pd.to_numeric(df_players['FROM_YEAR'], errors='coerce')

    if first_run:
        mask = (df_players['TO_YEAR'] >= start_year) & (df_players['FROM_YEAR'] <= start_year)
    else:
        mask = (df_players['FROM_YEAR'] == start_year)

    return df_players[mask].copy()



def run_seasonal_load(
    engine: Engine
) -> None:
    '''
    Executa o fluxo de carga incremental para os dados sazonais da liga.

    Extrai e carrega as informações básicas dos jogadores e times para o
    data warehouse. Verifica a última temporada processada na tabela
    log_seasonal para determinar se deve realizar uma carga histórica ou
    uma carga incremental.

    Fluxo de execução:
        - Consulta o log sazonal para definir o ponto de partida cronológico;
        - Gera a lista de temporadas faltantes até o ano atual;
        - Para cada temporada, extrai a lista de jogadores (veteranos ou rookies);
        - Itera sobre cada jogador para obter informações detalhadas via
          CommonPlayerInfo;
        - Carrega os dados na camada bronze do data warehouse;
        - Registra o sucesso e os detalhes do processo na tabela log_seasonal.

    Args:
        engine:
            Objeto de gerenciamento de conexão do pacote SQLAlchemy.

    Retorna:
        None
    '''

    last_season = get_log_seasonal(engine)
    dt_today = datetime.date.today()
    current_nba_year = dt_today.year if dt_today.month >= 10 else dt_today.year - 1
    first_run = False

    if not last_season:
        start_year = current_nba_year - 10
        list_seasons = generate_seasons(start_year, current_nba_year + 1)
        first_run = True
    else:
        last_recorded_year = int(last_season[:4])
        if last_recorded_year >= current_nba_year:
            logging.info('>> A base de dados sazonal já está atualizada.')
            return
        list_seasons = generate_seasons(last_recorded_year + 1, current_nba_year + 1)

    for season in list_seasons:
        start_time = time.time()
        player_frames = []
        df_players = get_player_list(first_run, season).drop_duplicates(subset=['PERSON_ID'])

        if not df_players.empty:
            log_message = (
                f'>> Extraindo dados dos jogadores ativos na temporada {season}...'
                if first_run else
                f'>> Extraindo dados dos rookies da temporada {season}...'
            )
            
            logging.info(log_message)

            for i, (_, row_player) in enumerate(df_players.iterrows(), start=1):
                df_player_info = request_with_retry(
                    commonplayerinfo.CommonPlayerInfo,
                    player_id=row_player['PERSON_ID']
                )
                if df_player_info:
                    player_frames.append(df_player_info[0])

                progress_log(i, len(df_players))

        if player_frames:
            df_players_final = pd.concat(player_frames, ignore_index=True)
            df_players_final.rename(columns=RENAME_MAP, inplace=True, errors='ignore')
            df_players_final.to_sql('players_info', engine, schema='bronze', if_exists='append', index=False)

            total_records = len(df_players_final)

            if first_run:
                df_teams = pd.DataFrame(teams.get_teams())
                df_teams.rename(columns=RENAME_MAP, inplace=True, errors='ignore')
                df_teams.to_sql('teams_info', engine, schema='bronze', if_exists='append', index=False)
                total_records += len(df_teams)
                first_run = False

            end_time = time.time()

            with engine.begin() as conn:
                conn.execute(
                    text('INSERT INTO bronze.log_seasonal(season, rows_loaded, execution_time) VALUES (:a, :b, :c)'),
                    {'a': season, 'b': total_records, 'c': round((end_time - start_time)/60, 2)}
                )

            logging.info(f'>> Temporada {season} processada com sucesso.')
            time.sleep(2)
