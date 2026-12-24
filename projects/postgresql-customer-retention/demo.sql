\set ON_ERROR_STOP on
BEGIN;
SET LOCAL TIME ZONE 'Europe/Moscow';
\ir schema.sql
\ir seed.sql
\ir cohort.sql
ROLLBACK;
