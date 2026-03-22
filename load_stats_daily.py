import logging
import time
import datetime
import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine
from utils import progress_log, generate_seasons
from request_nba_data import request_with_retry
from db_connection import RENAME_MAP, get_log_daily
from nba_api.stats.endpoints import (
    boxscoreadvancedv3, shotchartdetail, leaguegamefinder,
    boxscoretraditionalv3, boxscorehustlev2
)

# Mapeamento de nomes de tabelas para os endpoints da nba_api.
ENDPOINT_MAP = {
    'players_traditional_stats': boxscoretraditionalv3.BoxScoreTraditionalV3,
    'players_advanced_stats': boxscoreadvancedv3.BoxScoreAdvancedV3,
    'players_hustle_stats': boxscorehustlev2.BoxScoreHustleV2,
    'players_shots_details': shotchartdetail.ShotChartDetail,
}



def get_new_games_ids(
    last_date: datetime.date|None,
    season_type: str
) -> pd.DataFrame:
    '''
    Busca os IDs dos novos jogos no intervalo entre a última carga e a data atual.

    Se last_date for None, realiza a extração dos jogos da última década.
    Caso contrário, extrai apenas os jogos desde a última data registrada.
    O parâmetro season_type indica se a busca é por jogos de Playoffs ou
    de temporada regular.

    Args:
        last_date:
            Data da última carga registrada, ou None para carga histórica.

        season_type:
            Tipo de temporada ('Regular Season' ou 'Playoffs').

    Retorna:
        DataFrame com as informações dos jogos encontrados via LeagueGameFinder.
    '''

    dt_today = datetime.date.today()
    end_date = (dt_today - datetime.timedelta(days=3)).strftime('%Y-%m-%d')

    if last_date:
        start_date = (last_date + datetime.timedelta(days=1)).strftime('%Y-%m-%d')
        logging.info(f'>> Buscando jogos de {start_date} a {end_date} ({season_type}).')

        result = request_with_retry(
            api_class=leaguegamefinder.LeagueGameFinder,
            season_type_nullable=season_type,
            league_id_nullable='00',
            date_from_nullable=start_date,
            date_to_nullable=end_date
        )
        game_frames = [result[0]] if result else []

    else:
        current_nba_year = dt_today.year if dt_today.month >= 10 else dt_today.year - 1
        seasons = generate_seasons(current_nba_year - 10, current_nba_year + 1)
        logging.info(f'>> Buscando jogos das temporadas de {seasons[0]} a {seasons[-1]} ({season_type}).')

        game_frames = []
        for season in seasons:
            result = request_with_retry(
                api_class=leaguegamefinder.LeagueGameFinder,
                season_nullable=season,
                season_type_nullable=season_type,
                league_id_nullable='00'
            )
            if result:
                game_frames.append(result[0])

    return pd.concat(game_frames, ignore_index=True)



def run_daily_load(
    engine: Engine
) -> None:
    '''
    Executa o fluxo de carga incremental de estatísticas detalhadas por jogo.

    Percorre os jogos pendentes da última década e extrai as suas estatísticas
    detalhadas, carregando os dados na camada bronze. Verifica a data do último
    jogo processado na tabela log_daily para determinar se deve realizar uma
    carga histórica ou incremental.

    Fluxo de execução:
        - Consulta a última data processada no banco para evitar duplicatas;
        - Utiliza o LeagueGameFinder para encontrar jogos ocorridos entre a
          última carga e D-3 (delay para garantir que os dados estejam consolidados);
        - Ordena os jogos por data crescente para manter a integridade dos logs;
        - Itera sobre cada data para obter estatísticas detalhadas via endpoints
          listados em ENDPOINT_MAP;
        - Realiza a carga nas tabelas da camada bronze;
        - Registra o tempo de execução e os logs na tabela bronze.log_daily.

    Args:
        engine:
            Objeto de gerenciamento de conexão do pacote SQLAlchemy.

    Retorna:
        None
    '''

    for season_type in ['Playoffs', 'Regular Season']:
        is_playoff = 'playoff' in season_type.lower()

        last_date = get_log_daily(engine, is_playoff)
        df_new_games = get_new_games_ids(last_date, season_type)

        if df_new_games.empty:
            logging.info(f'>> Sem jogos novos para {season_type}.')
            continue

        df_unique_games = df_new_games.drop_duplicates(subset=['GAME_ID'])
        asc_dates = (
            pd.to_datetime(df_unique_games['GAME_DATE'])
            .drop_duplicates()
            .sort_values()
            .dt.strftime('%Y-%m-%d')
            .tolist()
        )

        for date in asc_dates:
            start_time = time.time()
            logging.info(f'>> Processando {date} ({season_type})...')

            endpoint_frames = {key: [] for key in ENDPOINT_MAP}
            df_day_games = df_unique_games[df_unique_games['GAME_DATE'] == date]

            for i, (_, row_game) in enumerate(df_day_games.iterrows(), start=1):
                game_id = row_game['GAME_ID']
                season_id = str(row_game['SEASON_ID'])
                game_year = int(season_id[-4:]) if len(season_id) > 4 else int(season_id)

                for table_name, api_class in ENDPOINT_MAP.items():
                    parameters = {'game_id': game_id}

                    if api_class == shotchartdetail.ShotChartDetail:
                        parameters = {
                            'team_id': 0,
                            'player_id': 0,
                            'game_id_nullable': game_id,
                            'context_measure_simple': 'FGA',
                            'season_type_all_star': season_type
                        }

                    try:
                        result = request_with_retry(api_class, **parameters)
                        if result:
                            df_step = result[0]
                            df_step['season'] = f'{game_year}-{str(game_year + 1)[-2:]}'
                            df_step['is_playoff'] = is_playoff
                            endpoint_frames[table_name].append(df_step)
                    except Exception as e:
                        logging.error(f'>> Erro no endpoint {api_class.__name__} (Jogo {game_id}): {e}')

                progress_log(i, len(df_day_games))

            for table_name, frames in endpoint_frames.items():
                if frames:
                    df_final = pd.concat(frames, ignore_index=True)
                    df_final.rename(columns=RENAME_MAP, inplace=True, errors='ignore')
                    df_final.to_sql(table_name, engine, schema='bronze', if_exists='append', index=False)

            df_day_games['is_playoff'] = is_playoff
            df_day_games.rename(columns=RENAME_MAP, errors='ignore').to_sql(
                'games_info', engine, schema='bronze', if_exists='append', index=False
            )
            end_time = time.time()

            with engine.begin() as conn:
                conn.execute(
                    text('INSERT INTO bronze.log_daily(game_date, rows_loaded, execution_time, is_playoff) VALUES (:a, :b, :c, :d)'),
                    {'a': date, 'b': f'{len(df_day_games)}', 'c': round((end_time - start_time) / 60, 2), 'd': is_playoff}
                )
            time.sleep(2)
