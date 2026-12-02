# ==== Purpose ====
#
# Wait until the background statistics thread has recalculated the
# statistics of the table under test.
#
# The debug sync point completed_stats_update is hit by the background
# thread for every table it recalculates. Right after server start the
# first hit can belong to another table, for example mysql.component,
# which Percona Telemetry modifies at every startup. So after the
# caller's first WAIT_FOR/SIGNAL round, keep releasing the background
# thread until $stats_updated_condition is true.
#
# ==== Usage ====
#
# SET GLOBAL DEBUG='+d,syncpoint_completed_stats_update';
# <statement that triggers background recalculation>
# SET DEBUG_SYNC='now WAIT_FOR reached_completed_stats_update';
# SET DEBUG_SYNC='now SIGNAL continue_completed_stats_update';
# --let $stats_updated_condition = <query returning 1 once done>
# --source suite/innodb/include/use_latest_stats_wait.inc
# SET GLOBAL DEBUG='-d,syncpoint_completed_stats_update';

--disable_query_log
--let $_stats_updated = `$stats_updated_condition`
while (!$_stats_updated)
{
  SET DEBUG_SYNC='now WAIT_FOR reached_completed_stats_update';
  SET DEBUG_SYNC='now SIGNAL continue_completed_stats_update';
  --let $_stats_updated = `$stats_updated_condition`
}
--enable_query_log
