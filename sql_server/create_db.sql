/*

Propósito do script:
	O propósito desse script é criar uma nova base de dados chamada 'nba_data_warehouse'. Caso haja uma base de dados com esse mesmo nome, ela será excluída e recriada na sequência. 
	Adicionalmente, por ter optado pela arquitetura Medallion, serão criados três esquemas: bronze, prata e ouro.

AVISO:
	Ao executar esse script, a base de dados 'nba_data_warehouse' será permanentemente excluída, bem como todos os dados presentes nela.
	Assim sendo, recomenda-se a criação de backups e cautela ao prosseguir.

*/

USE master;
GO

-- Verifica se a base de dados 'nba_data_warehouse' já existe.
IF EXISTS(SELECT 1 FROM sys.databases WHERE name = 'nba_data_warehouse')
BEGIN

	-- Força a desconexão de sessões ativas e, na sequência, realiza a exclusão do banco de dados.
	ALTER DATABASE nba_data_warehouse SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
	DROP DATABASE nba_data_warehouse;
END;
GO

-- Cria uma base de dados chamada 'nba_dwh'.
CREATE DATABASE nba_data_warehouse;
GO

USE nba_data_warehouse;
GO

-- Cria as camadas de bronze, prata e ouro na forma de esquemas.
CREATE SCHEMA bronze;
GO
CREATE SCHEMA silver;
GO
CREATE SCHEMA gold;
GO