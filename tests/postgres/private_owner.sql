-- The calling inventory script checks its evidence and commits this same snapshot.
BEGIN ISOLATION LEVEL SERIALIZABLE READ ONLY;
SET LOCAL search_path = pg_catalog;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '120s';
SET LOCAL idle_in_transaction_session_timeout = '30s';

SELECT 1 / (EXISTS (
    SELECT FROM pg_database
    WHERE datname = current_database() AND datname = 'qualification'
      AND pg_get_userbyid(datdba) = current_user AND current_user = session_user
      AND system_user = ('peer:' || current_user)
      AND current_setting('listen_addresses') = ''
      AND current_setting('port') = '57543'
      AND inet_server_addr() IS NULL AND inet_client_addr() IS NULL
      AND current_setting('row_security') = 'on'
      AND NOT row_security_active('work.records'::regclass)
      AND NOT row_security_active('work.members'::regclass)
      AND NOT row_security_active('work.source_snapshot'::regclass)
      AND NOT row_security_active('work.transfer_progress'::regclass)
      AND (SELECT attached AND isolated AND record_format = 'record-qualification/12' FROM work.record_layout)
      AND NOT EXISTS (SELECT FROM pg_stat_activity
                      WHERE datname = current_database() AND pid <> pg_backend_pid())
))::int AS private_owner;
