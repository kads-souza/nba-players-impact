/*

Propósito do script: 
	Esse script tem como propósito criar as tabelas contendo as informações dos times e jogadores, bem como suas estatísticas ofensivas e defensivas.
	Antes de criar as tabelas, verifica-se se elas já existem. Se este for o caso, elas são excluídas e criadas novamente. 
	Tem-se que os tipos dos dados foram mantidos de acordo com os originais.
	As colunas 'WEIGHT', 'minutes', 'MIN', 'PERIOD' e 'state' tiveram seus nomes alterados, pois essas palavras sãoo reservadas no SQL Server.
	Como resultado, elas passaram a ter os seguintes nomes: 'PLAYER_WEIGHT', 'mins', 'MINS', 'GAME_PERIOD' e 'state_name'.

AVISO:
	Ao executar esse script, os dados presentes nas tabelas abaixo serão permanentemente excluídos.
	Assim sendo, recomenda-se a criação de backups e cautela ao prosseguir.

*/

USE nba_data_warehouse;

IF OBJECT_ID('bronze.log_seasonal', 'U') IS NOT NULL
	DROP TABLE bronze.log_seasonal;

CREATE TABLE bronze.log_seasonal(
	log_key INT IDENTITY(1,1) PRIMARY KEY,
	season NVARCHAR(50) NOT NULL,
	rows_loaded INT,
	execution_time INT,
	dwh_load_date DATETIME DEFAULT GETDATE()
);

IF OBJECT_ID('bronze.log_daily', 'U') IS NOT NULL
	DROP TABLE bronze.log_daily;

CREATE TABLE bronze.log_daily(
	log_key INT IDENTITY(1,1) PRIMARY KEY,
	game_date DATE NOT NULL,
	rows_loaded INT,
	execution_time INT,
	is_playoff BIT,
	dwh_load_date DATETIME DEFAULT GETDATE()
);

IF OBJECT_ID('bronze.players_info', 'U') IS NOT NULL
	DROP TABLE bronze.players_info;

CREATE TABLE bronze.players_info(
	PERSON_ID                          INT NOT NULL,
	FIRST_NAME                         NVARCHAR(50),
	LAST_NAME                          NVARCHAR(50),
	DISPLAY_FIRST_LAST                 NVARCHAR(50),
	DISPLAY_LAST_COMMA_FIRST           NVARCHAR(50),
	DISPLAY_FI_LAST                    NVARCHAR(50),
	PLAYER_SLUG                        NVARCHAR(50),
	BIRTHDATE                          NVARCHAR(50),
	SCHOOL                             NVARCHAR(50),
	COUNTRY                            NVARCHAR(50),
	LAST_AFFILIATION                   NVARCHAR(50),
	HEIGHT                             NVARCHAR(50),
	PLAYER_WEIGHT                      NVARCHAR(50),
	SEASON_EXP                         INT,
	JERSEY                             NVARCHAR(50),
	POSITION                           NVARCHAR(50),
	ROSTERSTATUS                       NVARCHAR(50),
	GAMES_PLAYED_CURRENT_SEASON_FLAG   NVARCHAR(50),
	TEAM_ID                            INT,
	TEAM_NAME                          NVARCHAR(50),
	TEAM_ABBREVIATION                  NVARCHAR(50),
	TEAM_CODE                          NVARCHAR(50),
	TEAM_CITY                          NVARCHAR(50),
	PLAYERCODE                         NVARCHAR(50),
	FROM_YEAR                          INT,
	TO_YEAR                            INT,
	DLEAGUE_FLAG                       NVARCHAR(50),
	NBA_FLAG                           NVARCHAR(50),
	GAMES_PLAYED_FLAG                  NVARCHAR(50),
	DRAFT_YEAR                         NVARCHAR(50),
	DRAFT_ROUND                        NVARCHAR(50),
	DRAFT_NUMBER                       NVARCHAR(50),
	GREATEST_75_FLAG                   NVARCHAR(50)
);

IF OBJECT_ID('bronze.teams_info', 'U') IS NOT NULL
	DROP TABLE bronze.teams_info;

CREATE TABLE bronze.teams_info(
    id             INT,
    full_name      NVARCHAR(50),
    abbreviation   NVARCHAR(50),
    nickname       NVARCHAR(50),
    city           NVARCHAR(50),
    state_name     NVARCHAR(50),
    year_founded   INT
);

IF OBJECT_ID('bronze.games_info', 'U') IS NOT NULL
	DROP TABLE bronze.games_info;

CREATE TABLE bronze.games_info(
	SEASON_ID           NVARCHAR(50),
    TEAM_ID             NVARCHAR(50),
    TEAM_ABBREVIATION   NVARCHAR(50),
    TEAM_NAME           NVARCHAR(50),
    GAME_ID             NVARCHAR(50),
    GAME_DATE           NVARCHAR(50),
    MATCHUP             NVARCHAR(50),
    WL                  NVARCHAR(50),
    MINS                INT,
    PTS                 INT,
    FGM                 INT,
    FGA                 INT,
    FG_PCT              REAL,
    FG3M                INT,
    FG3A                INT,
    FG3_PCT             REAL,
    FTM                 INT,
    FTA                 INT,
    FT_PCT              REAL,
    OREB                INT,
    DREB                INT,
    REB                 INT,
    AST                 INT,
    STL                 INT,
    BLK                 INT,
    TOV                 INT,
    PF                  INT,
    PLUS_MINUS          INT,
	is_playoff          BIT
);

IF OBJECT_ID('bronze.players_traditional_stats', 'U') IS NOT NULL
	DROP TABLE bronze.players_traditional_stats;

CREATE TABLE bronze.players_traditional_stats(
	gameId                         NVARCHAR(50),
	teamId                         INT,
	teamCity                       NVARCHAR(50),
	teamName                       NVARCHAR(50),
	teamTricode                    NVARCHAR(50),
	teamSlug                       NVARCHAR(50),
	personId                       INT,
	firstName                      NVARCHAR(50),
	familyName                     NVARCHAR(50),
	nameI                          NVARCHAR(50),
	playerSlug                     NVARCHAR(50),
	position                       NVARCHAR(50),
	comment                        NVARCHAR(50),
	jerseyNum                      NVARCHAR(50),
	mins                           NVARCHAR(50),
	fieldGoalsMade                 INT,
	fieldGoalsAttempted            INT,
	fieldGoalsPercentage           REAL,
	threePointersMade              INT,
	threePointersAttempted         INT,
	threePointersPercentage        REAL,
	freeThrowsMade                 INT,
	freeThrowsAttempted            INT,
	freeThrowsPercentage           REAL,
	reboundsOffensive              INT,
	reboundsDefensive              INT,
	reboundsTotal                  INT,
	assists                        INT,
	steals                         INT,
	blocks                         INT,
	turnovers                      INT,
	foulsPersonal                  INT,
	points                         INT,
	plusMinusPoints                INT,
	season                         NVARCHAR(50),
	is_playoff                     BIT
);

IF OBJECT_ID('bronze.players_advanced_stats', 'U') IS NOT NULL
	DROP TABLE bronze.players_advanced_stats;

CREATE TABLE bronze.players_advanced_stats(
	gameId                         NVARCHAR(50),
	teamId                         INT,
	teamCity                       NVARCHAR(50),
	teamName                       NVARCHAR(50),
	teamTricode                    NVARCHAR(50),
	teamSlug                       NVARCHAR(50),
	personId                       INT,
	firstName                      NVARCHAR(50),
	familyName                     NVARCHAR(50),
	nameI                          NVARCHAR(50),
	playerSlug                     NVARCHAR(50),
	position                       NVARCHAR(50),
	comment                        NVARCHAR(50),
	jerseyNum                      NVARCHAR(50),
	mins                           NVARCHAR(50),
	estimatedOffensiveRating       REAL,
	offensiveRating                REAL,
	estimatedDefensiveRating       REAL,
	defensiveRating                REAL,
	estimatedNetRating             REAL,
	netRating                      REAL,
	assistPercentage               REAL,
	assistToTurnover               REAL,
	assistRatio                    REAL,
	offensiveReboundPercentage     REAL,
	defensiveReboundPercentage     REAL,
	reboundPercentage              REAL,
	turnoverRatio                  REAL,
	effectiveFieldGoalPercentage   REAL,
	trueShootingPercentage         REAL,
	usagePercentage                REAL,
	estimatedUsagePercentage       REAL,
	estimatedPace                  REAL,
	pace                           REAL,
	pacePer40                      REAL,
	possessions                    REAL,
	PIE                            REAL,
	season                         NVARCHAR(50),
	is_playoff                     BIT
);

IF OBJECT_ID('bronze.players_hustle_stats', 'U') IS NOT NULL
	DROP TABLE bronze.players_hustle_stats;

CREATE TABLE bronze.players_hustle_stats(
	gameId                         NVARCHAR(50),
	teamId                         INT,
	teamCity                       NVARCHAR(50),
	teamName                       NVARCHAR(50),
	teamTricode                    NVARCHAR(50),
	teamSlug                       NVARCHAR(50),
	personId                       INT,
	firstName                      NVARCHAR(50),
	familyName                     NVARCHAR(50),
	nameI                          NVARCHAR(50),
	playerSlug                     NVARCHAR(50),
	position                       NVARCHAR(50),
	comment                        NVARCHAR(50),
	jerseyNum                      NVARCHAR(50),
	mins                           NVARCHAR(50),
	points                         INT,
	contestedShots                 INT,
	contestedShots2pt              INT,
	contestedShots3pt              INT,
	deflections                    INT,
	chargesDrawn                   INT,
	screenAssists                  INT,
	screenAssistPoints             INT,
	looseBallsRecoveredOffensive   INT,
	looseBallsRecoveredDefensive   INT,
	looseBallsRecoveredTotal       INT,
	offensiveBoxOuts               INT,
	defensiveBoxOuts               INT,
	boxOutPlayerTeamRebounds       INT,
	boxOutPlayerRebounds           INT,
	boxOuts                        INT,
	season                         NVARCHAR(50),
	is_playoff                     BIT
);

IF OBJECT_ID('bronze.players_shots_details', 'U') IS NOT NULL
	DROP TABLE bronze.players_shots_details;

CREATE TABLE bronze.players_shots_details(
	GRID_TYPE             NVARCHAR(50),
	GAME_ID               NVARCHAR(50),
	GAME_EVENT_ID         INT,
	PLAYER_ID             INT,
	PLAYER_NAME           NVARCHAR(50),
	TEAM_ID               INT,
	TEAM_NAME             NVARCHAR(50),
	GAME_PERIOD           INT,
	MINUTES_REMAINING     INT,
	SECONDS_REMAINING     INT,
	EVENT_TYPE            NVARCHAR(50),
	ACTION_TYPE           NVARCHAR(50),
	SHOT_TYPE             NVARCHAR(50),
	SHOT_ZONE_BASIC       NVARCHAR(50),
	SHOT_ZONE_AREA        NVARCHAR(50),
	SHOT_ZONE_RANGE       NVARCHAR(50),
	SHOT_DISTANCE         INT,
	LOC_X                 INT,
	LOC_Y                 INT,
	SHOT_ATTEMPTED_FLAG   INT,
	SHOT_MADE_FLAG        INT,
	GAME_DATE             NVARCHAR(50),
	HTM                   NVARCHAR(50),
	VTM                   NVARCHAR(50),
	season                NVARCHAR(50),
	is_playoff            BIT
);