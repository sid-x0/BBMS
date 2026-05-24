-- ============================================================
-- Master install script - run all SQL files in correct order
-- Usage: mysql -u root -p < database/install_all.sql
-- Or run each file separately in MySQL Workbench
-- ============================================================

SOURCE schema.sql;
SOURCE sample_data.sql;
SOURCE sample_historical.sql;
SOURCE triggers.sql;
SOURCE views.sql;
SOURCE procedures.sql;

-- Optional: run demonstration queries
-- SOURCE queries.sql;
