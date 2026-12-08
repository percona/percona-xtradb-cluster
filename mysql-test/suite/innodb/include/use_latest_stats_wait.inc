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
# [--let $stats_updated_max_rounds = N]
# [--let $stats_updated_round_timeout = N]
# --source suite/innodb/include/use_latest_stats_wait.inc
# SET GLOBAL DEBUG='-d,syncpoint_completed_stats_update';
#
# ==== Parameters ====
#
# $stats_updated_condition
#   Query that returns 1 once the statistics of the table under test
#   are recalculated.
#
# $stats_updated_max_rounds
#   How many more recalculations of the background thread to wait
#   for. Default 30. The test fails when the limit is reached.
#
# $stats_updated_round_timeout
#   Seconds to wait for one recalculation. Default 30. Keep it well
#   above the 10 seconds between two runs of the background thread
#   (MIN_RECALC_INTERVAL): a wait that times out just as the thread
#   reaches the sync point leaves reached_completed_stats_update
#   signalled after the loop.
#
# Both limits are reset to their defaults after each use.

--let $_stats_updated_rounds = 30
if ($stats_updated_max_rounds)
{
  --let $_stats_updated_rounds = $stats_updated_max_rounds
}
--let $_stats_updated_timeout = 30
if ($stats_updated_round_timeout)
{
  --let $_stats_updated_timeout = $stats_updated_round_timeout
}

--disable_query_log
--let $_stats_updated = `$stats_updated_condition`
while (!$_stats_updated)
{
  if (!$_stats_updated_rounds)
  {
    --echo # Condition: $stats_updated_condition
    --die use_latest_stats_wait.inc: the statistics were not recalculated in time
  }
  # A timeout here is only a warning: the condition is checked again and
  # the round limit above ends the wait.
  --disable_warnings
  --eval SET DEBUG_SYNC='now WAIT_FOR reached_completed_stats_update TIMEOUT $_stats_updated_timeout'
  --enable_warnings
  SET DEBUG_SYNC='now SIGNAL continue_completed_stats_update';
  --dec $_stats_updated_rounds
  --let $_stats_updated = `$stats_updated_condition`
}

# A round whose WAIT_FOR timed out may leave 'continue' signalled with no
# consumer; the zero-timeout wait consumes it if present and is a no-op
# otherwise.
--disable_warnings
SET DEBUG_SYNC='now WAIT_FOR continue_completed_stats_update TIMEOUT 0';
--enable_warnings
--enable_query_log

--let $stats_updated_max_rounds =
--let $stats_updated_round_timeout =
