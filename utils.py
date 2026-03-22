import logging


def generate_seasons(
    first_year: int,
    last_year: int
) -> list[str]:
    '''
    Gera uma lista de strings contendo as temporadas no formato 'YYYY-YY'.

    Transforma um intervalo de anos em uma sequência de temporadas formatadas,
    onde o segundo ano é representado apenas pelos seus dois últimos dígitos.

    Args:
        first_year:
            O ano em que a primeira temporada do intervalo começou.

        last_year:
            O ano em que a última temporada do intervalo terminou.

    Retorna:
        Lista de temporadas formatadas e ordenadas de forma cronológica.
    '''

    seasons = []
    for year in range(first_year, last_year):
        seasons.append(f'{str(year)}-{str(year + 1)[-2:]}')
    return seasons


def progress_log(
    current: int,
    total: int
) -> None:
    '''
    Exibe uma barra de progresso visual no log em intervalos de 10%.

    Calcula o progresso atual em relação ao total e exibe uma barra composta
    por caracteres simples. A mensagem é enviada ao logging apenas quando o
    progresso inicia, atinge múltiplos de 10% ou a conclusão total, evitando a 
    poluição visual nos registros. Além disso, o percentual é exibido ao lado 
    da barra.

    Args:
        current:
            O índice da iteração atual.

        total:
            O número total de iterações.

    Retorna:
        None
    '''

    length = 25
    filled = int(length * current / total)

    if current % max(1, int(total / 10)) == 0 or current == total or (current - 1) == 0:
        bar = '=' * filled
        spaces = ' ' * (length - filled)

        logging.info(f'>> [{bar}{spaces}] {current/total:.0%}')
